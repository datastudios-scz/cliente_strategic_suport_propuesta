# Memoria del proyecto — Tableros Power BI sobre Siigo Contífico

> Proyecto de **datastudio.es** · Última actualización: 2026-11-13 (sesión 2) · Fase: **solicitud al proveedor y cotización**

Esta carpeta es la memoria viva del proyecto: cada archivo cubre un tema y se actualiza al final de cada sesión. Empieza por **Estado actual** y **Próximos pasos**.

## Estado actual (2026-11-13)
- Enfoque acordado: **conexión directa Power BI → API de Contífico** (sin base intermedia ni Fabric), **sistemas satélites** para sacar a la firma de Excel y publicación con **PortalBI** (una licencia, escalar después).
- API estudiada a fondo: el **libro diario solo se lista con la v2**; no hay endpoint de saldos → los estados financieros se calculan en el modelo desde los asientos.
- Comercial: la **API Key solo viene en ciertos planes** (Sistema Contable Plus/Premium, Gestión Plus); **no** en Plan Contador ni Facturación Electrónica. Sin evidencia de cobro por llamada.
- Solicitud al proveedor lista (correo + anexo técnico): [solicitud-proveedor.md](solicitud-proveedor.md).

## Próximos pasos
1. La firma nos pasa los datos de la parte A y envía a Siigo Contífico el correo (parte C) con el anexo técnico (parte D).
2. Documento de cotización de datastudio.es (el consultor enviará el detalle del formato).
3. Con la key de prueba: ejecutar [plan-pruebas-api.md](plan-pruebas-api.md) y actualizar los ❓.
4. Piloto con 1 empresa + primer sistema satélite.

## Índice
| Archivo | Para qué |
|---|---|
| [contexto-proyecto.md](contexto-proyecto.md) | Cliente, actores, enfoque, fases, alcance |
| [solicitud-proveedor.md](solicitud-proveedor.md) | Qué pedir a la firma y al proveedor; correo y anexo técnico |
| [propuesta-comercial.md](propuesta-comercial.md) | Propuesta web publicada: estructura, cotización por etapas, cómo actualizarla |
| [api-contifico.md](api-contifico.md) | **Referencia técnica de la API**: auth, endpoints, paginación, gotchas |
| [api-v2-esquemas.md](api-v2-esquemas.md) | Campos y parámetros de cada endpoint v2 |
| [costos-licenciamiento.md](costos-licenciamiento.md) | Planes de Contífico con/sin API, escenarios, PortalBI |
| [arquitectura.md](arquitectura.md) | Conexión directa + sistemas satélites + PortalBI |
| [modelo-datos.md](modelo-datos.md) | Modelo estrella, reglas de negocio, DAX y tableros propuestos |
| [seguridad.md](seguridad.md) | Custodia de API keys, LOPDP, checklist |
| [performance.md](performance.md) | Paginación, ventanas, actualización incremental, dimensionamiento |
| [plan-pruebas-api.md](plan-pruebas-api.md) | Pruebas a ejecutar cuando llegue la key |
| [aprendizajes.md](aprendizajes.md) | Hallazgos con fuente y nivel de confianza |
| [riesgos.md](riesgos.md) | Registro de riesgos y mitigaciones |
| [decisiones.md](decisiones.md) | Decisiones tomadas y pendientes |
| [glosario.md](glosario.md) | Términos tributarios, contables y técnicos |
| [bitacora.md](bitacora.md) | Qué se hizo en cada sesión |

## Herramientas del proyecto
- Skill `contifico-api` (`.claude/skills/contifico-api/`): referencia rápida + `contifico_probe.py` (sondeo de solo lectura).
- Skill `powerbi-contifico` (`.claude/skills/powerbi-contifico/`): plantillas Power Query y DAX.
- Plugin `powerbi-authoring` (habilitado solo en este proyecto): planificación, diseño y autoría de reportes PBIR + modelo semántico.
- Plugin `fabric-skills`: instalado globalmente, **no se usa** en este proyecto.

## Convenciones
- Confianza: ✅ verificado · 📄 documentado · 🔎 evidencia de terceros · ❓ por verificar.
- Fechas absolutas (AAAA-MM-DD). Montos en USD.
- **Nunca** escribir API keys ni datos de las empresas en estos archivos.
