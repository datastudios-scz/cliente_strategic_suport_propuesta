# Glosario

## Contífico y su API
| Término | Significado |
|---|---|
| Siigo Contífico | Sistema contable/ERP en la nube de Ecuador (Grupo Siigo desde 2020) |
| API key | Clave que identifica a **una empresa** ante la API; va en el header `Authorization` |
| Token POS | UUID del punto de venta; solo para operaciones de escritura |
| Id de integración | Identificador alfanumérico de 16 caracteres de cada objeto (asiento, documento, persona…) |
| v1 / v2 | Versiones de la API; v2 = Django REST Framework, necesaria para listar asientos |
| `OPTIONS` | Método HTTP que, en esta API, devuelve métodos permitidos (y en v2 el esquema) sin credenciales |
| DRF | Django REST Framework (tecnología de la v2) |
| Plan Contador | Plan de Contífico para contadores que gestionan varias empresas vinculando sus planes de facturación |

## Tributario y documentos (Ecuador)
| Término | Significado |
|---|---|
| RUC | Registro Único de Contribuyentes (13 dígitos) |
| Cédula | Documento de identidad de personas naturales (10 dígitos) |
| SRI | Servicio de Rentas Internas (autoridad tributaria) |
| IVA | Impuesto al Valor Agregado: tarifa general **15% desde el 1-abr-2024** (antes 12%) |
| ICE | Impuesto a los Consumos Especiales |
| IRBPNR | Impuesto Redimible a las Botellas Plásticas No Retornables |
| Retención | Porción de renta o IVA que retiene el comprador al proveedor; se identifica con un código SRI |
| ATS | Anexo Transaccional Simplificado (reporte al SRI) |
| Formularios 103 / 104 | Declaraciones de retenciones en la fuente de renta (103) e IVA (104) |
| RIDE | Representación impresa (PDF) de un documento electrónico |
| Autorización SRI | Número/estado que valida un comprobante electrónico |
| FAC | Factura |
| NCT | Nota de crédito |
| NVE | Nota de venta (régimen simplificado) |
| LQC | Liquidación de compra (compras a personas sin RUC o extranjeros) |
| PRE / COT / OCV | Prefactura / cotización / orden de compra-venta (no contables) |
| DNA | Documento no autorizado |
| CLI / PRO | Tipo de registro: cliente (ventas) / proveedor (compras) |

## Contabilidad
| Término | Significado |
|---|---|
| Asiento | Registro contable con líneas al Debe (D) y al Haber (H) que deben cuadrar |
| Glosa | Descripción del asiento |
| Plan de cuentas | Catálogo de cuentas; tipo G (grupo) o C (cuenta de movimiento) |
| Centro de costo | Unidad para asignar ingresos y gastos (área, proyecto, sucursal) |
| Libro diario / mayor | Asientos en orden cronológico / movimientos agrupados por cuenta |
| Balance de comprobación | Saldos de todas las cuentas a una fecha (Σ deudores = Σ acreedores) |
| EEFF | Estados financieros: Estado de Resultados, Balance General (Situación Financiera), Flujo de Efectivo |
| Cartera / CxC / CxP | Cuentas por cobrar / por pagar |
| Aging | Antigüedad de saldos por tramos de vencimiento |
| DSO | Días promedio de cobro |
| Supercias | Superintendencia de Compañías, Valores y Seguros (publica un catálogo de cuentas NIIF) |

## Datos, seguridad y Power BI
| Término | Significado |
|---|---|
| LOPDP | Ley Orgánica de Protección de Datos Personales (Ecuador, 2021) |
| PII | Datos personales identificables |
| RLS | Seguridad a nivel de fila (cada usuario ve solo su empresa) |
| Import / DirectQuery / Direct Lake | Modos de almacenamiento de un modelo semántico |
| Refresh incremental | Recarga solo de particiones recientes |
| Fabric / Lakehouse / Medallion | Plataforma de datos de Microsoft / almacén de archivos+tablas / capas bronze-silver-gold |
| Gateway | Software que permite al servicio Power BI leer fuentes locales |
