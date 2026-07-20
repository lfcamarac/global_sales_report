# -*- coding: utf-8 -*-
from odoo import fields, models, tools


class GlobalSalesReport(models.Model):
    """Reporte diario de ventas, en VES y USD.

    Es un modelo de solo lectura basado en una vista SQL (``_auto = False``):
    no almacena datos propios, sino que agrega en tiempo real la información
    que ya vive en el Punto de Venta y en Contabilidad.

    Cada registro representa UN día de caja: las ventas se agrupan por la
    fecha de CIERRE de la sesión del Punto de Venta a la que pertenecen (no
    por la hora de cada venta), de modo que las ventas registradas después de
    la medianoche cuentan en el día en que se cerró la caja. Las ventas y
    costos salen de las órdenes del POS (cada venta emite factura fiscal, por
    lo que no hay doble conteo).
    """

    _name = 'global.sales.report'
    _description = 'Relación de Ventas'
    _auto = False
    _order = 'date desc'
    _rec_name = 'date'

    date = fields.Date(string='Fecha', readonly=True)
    order_count = fields.Integer(string='Facturas', readonly=True, aggregator='sum')
    refund_count = fields.Integer(string='Devoluciones', readonly=True, aggregator='sum')

    # Bloque Bolívares (VES)
    sales_ves = fields.Float(string='Ventas (VES)', readonly=True, aggregator='sum', digits=(16, 2))
    cost_ves = fields.Float(string='Costos (VES)', readonly=True, aggregator='sum', digits=(16, 2))
    profit_ves = fields.Float(string='Utilidad (VES)', readonly=True, aggregator='sum', digits=(16, 2))
    margin_percent = fields.Float(string='Utilidad (%)', readonly=True, aggregator='avg', digits=(16, 2))

    # Bloque Divisas (USD) — convertido a la tasa BCV del día
    sales_usd = fields.Float(string='Ventas (USD)', readonly=True, aggregator='sum', digits=(16, 2))
    cost_usd = fields.Float(string='Costos (USD)', readonly=True, aggregator='sum', digits=(16, 2))
    profit_usd = fields.Float(string='Utilidad (USD)', readonly=True, aggregator='sum', digits=(16, 2))

    rate = fields.Float(string='Tasa', readonly=True, aggregator='avg', digits=(16, 4))

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE VIEW %s AS (
                WITH pos_lines AS (
                    SELECT
                        -- Día de caja: fecha de CIERRE de la sesión POS,
                        -- convertida de UTC a hora de Venezuela para que un
                        -- cierre nocturno no ruede al día siguiente. Si la
                        -- sesión sigue abierta (stop_at NULL) se usa la hora
                        -- de la venta como respaldo, hasta que se cierre.
                        (COALESCE(ps.stop_at, po.date_order)
                            AT TIME ZONE 'UTC'
                            AT TIME ZONE 'America/Caracas')::date AS d,
                        po.id                                AS order_id,
                        po.amount_total                      AS amount_total,
                        pol.price_subtotal_incl              AS sale_gross,
                        pol.price_subtotal                   AS sale_net,
                        pol.total_cost                       AS cost
                    FROM pos_order po
                    JOIN pos_order_line pol ON pol.order_id = po.id
                    LEFT JOIN pos_session ps ON ps.id = po.session_id
                    WHERE po.state IN ('paid', 'done', 'invoiced')
                ),
                sales AS (
                    SELECT
                        d,
                        count(DISTINCT order_id) FILTER (WHERE amount_total >= 0) AS order_count,
                        count(DISTINCT order_id) FILTER (WHERE amount_total <  0) AS refund_count,
                        -- Ventas mostradas CON IVA (precio de venta al público)
                        COALESCE(sum(sale_gross), 0)                              AS sales_ves,
                        -- Ventas netas SIN IVA: base para la utilidad (el IVA no es ganancia)
                        COALESCE(sum(sale_net), 0)                                AS net_sales,
                        COALESCE(sum(cost), 0)                                    AS cost_ves
                    FROM pos_lines
                    GROUP BY d
                ),
                days AS (
                    SELECT d FROM sales
                )
                SELECT
                    row_number() OVER (ORDER BY days.d)               AS id,
                    days.d                                            AS date,
                    COALESCE(s.order_count, 0)                        AS order_count,
                    COALESCE(s.refund_count, 0)                       AS refund_count,
                    COALESCE(s.sales_ves, 0)                          AS sales_ves,
                    COALESCE(s.cost_ves, 0)                           AS cost_ves,
                    -- Utilidad y margen sobre el neto SIN IVA (el impuesto no es ganancia)
                    (COALESCE(s.net_sales, 0) - COALESCE(s.cost_ves, 0)) AS profit_ves,
                    CASE
                        WHEN COALESCE(s.net_sales, 0) <> 0
                        THEN ((COALESCE(s.net_sales, 0) - COALESCE(s.cost_ves, 0))
                              / COALESCE(s.net_sales, 0)) * 100
                        ELSE 0
                    END                                               AS margin_percent,
                    COALESCE(s.sales_ves, 0)   * COALESCE(r.rate, 0)  AS sales_usd,
                    COALESCE(s.cost_ves, 0)    * COALESCE(r.rate, 0)  AS cost_usd,
                    (COALESCE(s.net_sales, 0) - COALESCE(s.cost_ves, 0))
                        * COALESCE(r.rate, 0)                         AS profit_usd,
                    CASE WHEN COALESCE(r.rate, 0) <> 0
                         THEN 1.0 / r.rate ELSE 0 END                 AS rate
                FROM days
                LEFT JOIN sales s  ON s.d = days.d
                LEFT JOIN LATERAL (
                    SELECT rr.rate
                    FROM res_currency_rate rr
                    WHERE rr.currency_id = (
                            SELECT id FROM res_currency WHERE name = 'USD' ORDER BY id LIMIT 1)
                      AND rr.name <= days.d
                    ORDER BY rr.name DESC
                    LIMIT 1
                ) r ON TRUE
            )
        """ % (self._table,))
