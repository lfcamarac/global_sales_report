# Relación de Ventas (Global)

[![Odoo Version](https://img.shields.io/badge/Odoo-18.0-7C4DFF)](https://www.odoo.com/)
[![License](https://img.shields.io/badge/License-LGPL--3-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production-brightgreen)](#)

Reporte financiero diario consolidado que muestra las ventas del Punto de Venta en Bolívares (VES) y Dólares (USD), agrupado por día de cierre de caja.

---

## ¿Qué resuelve?

Las tiendas necesitan ver de un vistazo cuánto vendieron hoy, cuánto les costó y qué margen ganaron — en su moneda local y en dólares, sin armar tablas a mano. Los reportes nativos de Odoo POS separan Ventas y Costos en vistas distintas y no manejan la conversión a la tasa BCV del día.

Este módulo expone un único reporte que muestra, por día de caja:

- Cantidad de facturas y devoluciones.
- Ventas totales con IVA (precio al público).
- Costos y utilidad, con margen calculado sobre el neto sin IVA (el IVA no es ganancia).
- Equivalentes en USD a la tasa BCV vigente de cada día.

El "día" se define por la **fecha de cierre de la sesión POS** (en hora de Venezuela), no por la hora de cada venta: si el cierre ocurre pasada la medianoche, esa venta cuenta en el día en que se cerró la caja.

## Características

- Modelo `global.sales.report` (vista SQL, solo lectura) que agrega ventas y costos desde `pos_order` / `pos_order_line`.
- Vista de lista con totales (`sum`) y promedio de margen / tasa.
- Vista pivot por día.
- Reporte PDF en formato A4 horizontal (`paperformat_global_sales_landscape`).
- Conversión automática a USD a la tasa BCV del día (`res.currency.rate` con `name = 'USD'`).
- Menú en **Punto de Venta → Reportes → Relación de Ventas**.
- Lectura habilitada para todos los usuarios (`base.group_user`); no se permite escribir ni borrar.

## Arquitectura

```
global_sales_report/
├── __manifest__.py
├── __init__.py
├── models/
│   ├── __init__.py
│   └── global_sales_report.py
├── views/
│   └── global_sales_report_views.xml
├── report/
│   └── global_sales_report_report.xml
└── security/
    └── ir.model.access.csv
```

### Modelo añadido

`global.sales.report` (`_auto = False`, vista SQL sobre `pos_order` + `pos_order_line` + `pos_session`).

| Campo | Tipo | Notas |
|---|---|---|
| `date` | Date | Día de cierre de la sesión POS (zona `America/Caracas`). |
| `order_count` | Integer | Facturas del día (ordenes con `amount_total >= 0`). |
| `refund_count` | Integer | Devoluciones del día. |
| `sales_ves` | Float | Ventas con IVA (precio de venta al público). |
| `cost_ves` | Float | Costos (`pos_order_line.total_cost`). |
| `profit_ves` | Float | Utilidad: neto sin IVA − costo. |
| `margin_percent` | Float | Margen sobre el neto sin IVA. |
| `sales_usd`, `cost_usd`, `profit_usd` | Float | Equivalentes en USD a la tasa BCV del día. |
| `rate` | Float | Tasa BCV (`1 / res_currency_rate.rate`). |

### Dependencias

| Módulo | Razón |
|---|---|
| `point_of_sale` | Fuente de datos: `pos_order`, `pos_order_line`, `pos_session`. |
| `account` | Modelo `res.currency.rate` (tasa BCV del día). |

## Instalación

1. Copiar la carpeta `global_sales_report/` al `addons_path` de Odoo.
2. Actualizar la lista de aplicaciones: `odoo-bin -u base -d <db>`.
3. Instalar **Relación de Ventas (Global)** desde el menú de Aplicaciones.
4. Verificar que la moneda `USD` tenga tasas cargadas en `Contabilidad → Configuración → Monedas → Tasas`.

## Uso

1. Ir a **Punto de Venta → Reportes → Relación de Ventas**.
2. La lista muestra una fila por día de caja, ordenada descendente.
3. Se puede agrupar por **Día** o **Mes** desde la barra de búsqueda.
4. Para imprimir: seleccionar las filas deseadas y usar el botón **Imprimir → Relación de Ventas** (genera un PDF A4 horizontal con totales).

## Tests

El módulo no incluye tests propios. Validar manualmente:

- Abrir y cerrar sesiones POS durante varios días.
- Confirmar que cada fila aparece agrupada por la fecha de cierre (no por fecha de venta).
- Confirmar que los montos en USD cambian cuando se modifica la tasa BCV del día.
- Confirmar que una venta realizada pasada la medianoche y cuya sesión se cierra después aparece en el día del cierre.

## Glosario

- **BCV**: Banco Central de Venezuela. Fuente de la tasa de cambio oficial usada.
- **Día de caja**: Fecha de cierre de la sesión POS, no la fecha/hora de cada venta.
- **Margen sobre neto sin IVA**: La utilidad se calcula sobre el subtotal sin impuestos, ya que el IVA no representa ganancia para el negocio.

## Autor y licencia

- **Autor:** Tecnosoft — [tecnosoft.dev](https://tecnosoft.dev)
- **Licencia:** LGPL-3
- **Versión Odoo:** 18.0