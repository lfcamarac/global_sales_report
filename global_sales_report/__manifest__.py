# -*- coding: utf-8 -*-
{
    'name': 'Relación de Ventas (Global)',
    'version': '18.0.1.0.0',
    'summary': 'Reporte consolidado diario de ventas, costos y utilidad en VES y USD.',
    'description': """
Relación de Ventas
==================
Reporte financiero consolidado, agrupado por día de caja, que muestra para
cada fecha:

* Cantidad de facturas y devoluciones.
* Ventas totales del día (precio al público, con IVA).
* Costos y utilidad, con su porcentaje de margen (calculado sobre el neto
  SIN IVA, ya que el IVA no es ganancia).
* Todos los montos en Bolívares (VES) y su equivalente en Dólares (USD)
  a la tasa BCV vigente del día.

El día se define por la fecha de CIERRE de la sesión de caja del Punto de
Venta, en hora de Venezuela (America/Caracas): las ventas registradas
después de la medianoche cuentan en el día en que se cerró la caja.

La fuente de datos son las órdenes del Punto de Venta (cada venta emite su
factura fiscal, por lo que no hay doble conteo).
""",
    'category': 'Sales/Reporting',
    'author': 'Tecnosoft',
    'website': 'https://tecnosoft.dev',
    'license': 'LGPL-3',
    'depends': ['point_of_sale', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'views/global_sales_report_views.xml',
        'report/global_sales_report_report.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
