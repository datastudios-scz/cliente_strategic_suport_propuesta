# Costos y licenciamiento

> Última actualización: 2026-11-13 (sesión 2). Precios **referenciales** tomados de páginas públicas en esa fecha: confirmar siempre con el proveedor. Los precios de Contífico son **sin IVA (15%)**.

## 1. ¿La API de Contífico cobra por llamada?
- **No encontramos evidencia de cobro por llamada** ni de cuotas publicadas: la documentación (v1 y v2) no menciona tarifas y la API no devuelve cabeceras de consumo. ❓ Confirmar por escrito (solicitud B2).
- El acceso a la API es una **característica del plan** de cada empresa ("API Key"). El blog oficial de Siigo lo dice: para integrar "necesitas un plan que incluya acceso a API"; al pedir credenciales se definen permisos por módulo.
- Pendiente: qué significa "API Key (1)" frente a "API Key (Ilimitado)".

## 2. Planes de Siigo Contífico y acceso a API
Fuente: https://www.siigo.com/ec/planes/ (2026-11-13), leído del JSON embebido en la página (campo `active` de cada característica).

| Plan | Anual (lista) | Anual cliente nuevo | Mensual (lista) | Contabilidad | Bancos | Inventario | **API Key** |
|---|---|---|---|---|---|---|---|
| Facturación Electrónica (24 docs/año) | 0 | — | — | No | No | No | **No** |
| Facturación Electrónica 48 / 120 / 240 / 600 / Ilimitado | 20,50 / 40,90 / 51,90 / 75,50 / 121,90 | 14,35 / 32,72 / 41,52 / 56,63 / 91,43 | — | No* | No | No | **No** |
| Facturación electrónica con punto de venta | 292,80 | — | 24,40 | No | No | — | **No** |
| **Plan contador ilimitado** (multiempresa) | 63,00 | — | — | Sí | No listado | No listado | **No** |
| Gestión Plus | 390,00 | 312,00 (−20%) | 32,50 | **No** | No | Productos (sin bodegas) | **Sí** (sin cantidad) |
| Sistema Contable Esencial | 441,00 | 352,80 (−20%) | 36,75 | Sí | Sí | No | **No** |
| **Sistema Contable Plus** | 591,00 | 443,25 (−25%) | 49,25 | Sí | Sí | Sí (1 bodega) | **Sí — "API Key (1)"** |
| **Sistema Contable Premium** | 810,00 | 567,00 (−30%) | 67,50 | Sí | Sí | Sí | **Sí — "API Key (Ilimitado)"** |
| Punto de venta + Sistema contable Plus | 741,60 | — | 61,80 | Sí | Sí | Sí | Sí (1) |
| Punto de venta + Sistema contable Premium | 810,00 | — | 67,50 | Sí | Sí | Sí | Sí (Ilimitado) |

\* En el modelo de la firma contable, la contabilidad de estas empresas la lleva el **Plan Contador** al que se vinculan sus planes de Facturación Electrónica.

**Lectura para el proyecto**
- El plan más barato con **contabilidad + API** es **Sistema Contable Plus** (≈ USD 443–591/año por empresa + IVA).
- Si las empresas están en **Plan Contador + Facturación Electrónica**, según la página **no tienen API**: hay que negociar un complemento o un cambio de plan. **Es la pregunta comercial #1** y su respuesta entra en la cotización.
- **Gestión Plus** incluye API pero **no** contabilidad → no sirve para estados financieros.

### Escenarios ilustrativos (peor caso: todas suben a Contable Plus)
| Empresas con API | Precio cliente nuevo (443,25 c/u) | Precio de lista (591 c/u) |
|---|---|---|
| 1 (piloto) | USD 443/año | USD 591/año |
| 10 | USD 4.433/año | USD 5.910/año |
| 30 | USD 13.298/año | USD 17.730/año |

Más IVA 15%. Un complemento de API, si existe, podría costar mucho menos. Este costo lo paga la firma al proveedor, aparte de la cotización de datastudio.es.

## 3. Licenciamiento de los tableros: PortalBI
- Se usará **PortalBI** (solución de datastudio.es): **una licencia** para empezar y escalar después. Detalle y condiciones: en la cotización.
- Referencia de licencias Microsoft (si aplican según la modalidad de PortalBI): Power BI Pro USD 14/usuario/mes (desde 1-abr-2025), Premium Per User USD 24/usuario/mes. Límites de actualización: ver [performance.md](performance.md) §4.
- **Fabric: no aplica** (descartado; ver [decisiones.md](decisiones.md) D-011).
- **"Publicar en la web" prohibido** para estos datos (queda público).

## 4. Infraestructura
- Sin base de datos intermedia ni capacidad Fabric (conexión directa a la API).
- Posibles costos: alojamiento de los **sistemas satélites** (según la tecnología que se elija) y, solo si el proveedor restringiera por IP, un **gateway** en un equipo con IP fija.

## 5. Costos ocultos a considerar en la cotización
- Mapeo de planes de cuentas heterogéneos a una estructura estándar (si se comparan empresas).
- Primera carga histórica por empresa y conciliación contra reportes de Contífico.
- Monitoreo de actualizaciones y adaptación a cambios de la API.
- Gestión de N API keys (altas, rotación, bajas) y acuerdo de tratamiento de datos.
- Mantenimiento de los sistemas satélites.

## Fuentes
- Planes: https://www.siigo.com/ec/planes/ · Plan contador: https://www.siigo.com/ec/contabilidad-multiempresa/
- Blog "funcionalidades de Contífico" (API requiere plan con acceso): https://www.siigo.com/ec/blog/tecnologia-e-innovacion/funcionalidades-de-contifico/
- Precios Power BI (terceros, 2026): https://www.alphabold.com/power-bi-pricing-model/ · https://www.cloudnuro.ai/blog/power-bi-license-cost-2026-pro-ppu-premium-fabric
