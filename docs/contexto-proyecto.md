# Contexto del proyecto

> Última actualización: 2026-11-13 (sesión 2) · Estado: **Fase 0 completada; preparando solicitud al proveedor y cotización**

## Resumen
Proyecto de **datastudio.es** (consultor: Sergio Achivare) para una **firma contable en Ecuador** que lleva la contabilidad de varias empresas (sus clientes) en **Siigo Contífico**. Se construirán tableros Power BI **conectados directamente a la API** de Contífico, complementados con **sistemas satélites** que reemplacen la información que hoy la firma maneja en Excel, y publicados con **PortalBI** (solución de datastudio.es).

## Actores
| Actor | Rol | Notas |
|---|---|---|
| datastudio.es (consultor) | Cotización, desarrollo de tableros, sistemas satélites y publicación en PortalBI | Cliente propio de datastudio.es |
| Firma contable (cliente) | Dueña del requerimiento; administra las empresas en Contífico | Probablemente con **Plan Contador** (por confirmar) |
| Empresas clientes de la firma | Dueñas de los datos; cada una es una empresa/RUC en Contífico | **Una API key por empresa** |
| Siigo Contífico (proveedor) | Dueño del sistema y de la API; emite y revoca keys | Qué pedirle: [solicitud-proveedor.md](solicitud-proveedor.md) |

## Enfoque acordado (2026-11-13)
- **Conexión directa Power BI → API de Contífico**, sin base de datos intermedia ni Microsoft Fabric.
- **Sistemas satélites**: fuentes fijas y estructuradas para sacar a la firma de Excel; se combinan con la API en el modelo.
- **Licenciamiento con PortalBI**: una licencia para empezar y escalar después (detalle en la cotización).

## Fases
| Fase | Objetivo | Estado |
|---|---|---|
| 0. Descubrimiento | Entender API, costos y límites; definir qué pedir al proveedor | ✅ 2026-11-13 |
| 0b. Cotización | Documento de cotización (alcance, entregables, licenciamiento PortalBI) | En curso: el consultor enviará el detalle |
| 1. Validación | API key de prueba o piloto → [plan-pruebas-api.md](plan-pruebas-api.md) | Pendiente del proveedor |
| 2. Piloto | Tableros de 1 empresa conectados a la API + primer sistema satélite | Pendiente |
| 3. Despliegue | Todas las empresas en PortalBI | Pendiente |

## Alcance
- **Dentro:** lectura de contabilidad (plan de cuentas, centros de costo, asientos), documentos de venta y compra (cobros, retenciones), bancos, personas e inventario según el plan de cada empresa; sistemas satélites para datos hoy en Excel.
- **Fuera:** escribir en Contífico; replicar Contífico en una base propia; Fabric; nómina detallada (salvo pedido expreso).
