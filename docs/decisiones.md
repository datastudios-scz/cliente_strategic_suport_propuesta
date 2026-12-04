# Registro de decisiones

> Formato breve tipo ADR. Estados: **Propuesta** → **Aceptada** / **Rechazada** / **Reemplazada por D-xxx**. Lo más reciente abajo.

| ID | Fecha | Decisión | Motivo | Estado |
|---|---|---|---|---|
| D-001 | 2026-11-13 | La memoria del proyecto vive en `/docs` (un archivo por tema) y `CLAUDE.md` en la raíz apunta a ella | El proyecto escalará y habrá varias sesiones; evita perder contexto | Aceptada |
| D-002 | 2026-11-13 | **Solo lectura**: no usaremos endpoints de escritura; pediremos keys sin permisos de escritura ni token POS | Minimiza riesgo sobre la contabilidad de las empresas | Aceptada |
| D-003 | 2026-11-13 | Las API keys nunca en archivos del proyecto, PBIX compartidos, chats ni memoria; variables de entorno en desarrollo; en producción, parámetros del modelo con acceso restringido (D-014) | Cada key da acceso a toda la información de una empresa | Aceptada |
| D-004 | 2026-11-13 | Los asientos se extraen con la **API v2** (`/api/v2/contabilidad/asiento/`) | Es el único listado de asientos disponible; v1 solo consulta por ID | Propuesta (validar pruebas T05–T09) |
| D-005 | 2026-11-13 | Documentos desde **v2** (`/api/v2/documento/`); v1 como respaldo | v2 trae `fecha_modificacion` y `retenciones[]` | Propuesta (validar T10–T13) |
| D-006 | 2026-11-13 | Arquitectura por fases: POC con Power Query directo (1 empresa) → producción con capa ETL (Python + SQL o Fabric) | Validar rápido sin infraestructura; producción segura y escalable | Reemplazada por D-011 |
| D-007 | 2026-11-13 | Modelo multiempresa con clave (`empresa_id`, `id`) y RLS por empresa | Una key por empresa; datos de terceros | Propuesta |
| D-008 | 2026-11-13 | El código público de terceros (ETL, MCP, clientes) solo se usa como referencia; el servidor MCP comunitario se descarta | No auditado; el MCP incluye herramientas de escritura | Aceptada |
| D-009 | 2026-11-13 | Habilitar el plugin `powerbi-authoring@fabric-collection` **solo a nivel de proyecto** (`.claude/settings.json`) | Skills de reportes Power BI sin tocar la configuración global | Hecha |
| D-010 | 2026-11-13 | No actualizar el clon local de skills-for-fabric (0.3.7 → 0.3.22) sin confirmación del usuario | El clon es compartido con otros proyectos y la versión nueva renombra skills | Pendiente del usuario (Fabric no se usa en este proyecto) |
| D-011 | 2026-11-13 | **Conexión directa Power BI → API** (Import + actualización incremental), sin base intermedia ni Fabric | Decisión de datastudio.es: no almacenar datos fuera del modelo ni pagar capacidad | Aceptada |
| D-012 | 2026-11-13 | Publicación y licenciamiento con **PortalBI** (datastudio.es): una licencia inicial, escalar después | Solución propia del consultor; detalle en la cotización | Aceptada |
| D-013 | 2026-11-13 | **Sistemas satélites** para la información que hoy está en Excel, combinados con la API en el modelo | Sacar a la firma de Excel con fuentes fijas y estructuradas | Aceptada (alcance por definir) |
| D-014 | 2026-11-13 | Keys de producción como **parámetros del modelo** (una por empresa) con acceso restringido; si se requiere más seguridad, conector personalizado con autenticación *Key* + gateway | No hay bóveda externa en esta arquitectura | Propuesta |
| D-015 | 2026-11-13 | Cartera en tabla aparte, no incremental (documentos recientes con saldo) | La actualización incremental no recoge cobros sobre documentos antiguos | Propuesta (validar volumen y filtros B13–B14) |
| D-016 | 2026-11-15 | **Propiedad:** tablero, documentación y sistema satélite (código y base de datos) pasan al Cliente al pagar cada etapa; el **Portal BI + IA queda con dataStudio** (derecho de uso mientras pague USD 60/mes) | Definido por el consultor | Aceptada |
| D-017 | 2026-11-15 | Formalizar con una **aceptación de propuesta** de 2 páginas firmada por ambas partes, en vez de un contrato largo | Monto chico; cubre alcance, pago neto por etapa, confidencialidad y propiedad | Aceptada (`entregables/Aceptacion_Propuesta_Strategic_Support.docx`) |
