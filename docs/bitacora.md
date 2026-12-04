# Bitácora de sesiones

> Una entrada por sesión de trabajo: qué se hizo, qué quedó pendiente. Lo más reciente arriba.

## 2026-11-14 — Sesión 3: ajustes a la solicitud
- `Solicitud_API_Contifico.docx`: eliminado el pedido de ambiente de pruebas (se consumirá la API directamente); agregado pedido de que el proveedor corrija, oriente y comparta documentación actualizada si algo no aplica (en la carta y en el anexo).
- Pedido del consultor: trabajar con el mínimo de pasos y sin agentes (cuida el consumo de tokens).
- **Propuesta comercial web publicada**: https://datastudios-scz.github.io/cliente_strategic_suport/ (14 diapositivas animadas, cotización 148 h = USD 2220 sin etapa 3 + Portal BI USD 60/mes). Detalle en [propuesta-comercial.md](propuesta-comercial.md). Repo cambiado a público para poder usar Pages.
- Ajustes del consultor a la cotización: etapa 1 reducida a 14 h (solo conexión, exploración y parametrización); eliminada la etapa "KPIs y tablero v1" (no tiene sentido una v1 con la mitad de los datos) y fusionada en un único tablero unificado de 64 h. Quedan 5 etapas: **96 h = USD 1440** + sistemas satélite por definir + Portal USD 60/mes.
- 2026-11-15: más ajustes del consultor. Etapa 3 a 37 h (KPIs 3, modelado 8, DAX 16, páginas 10; sin acceso por cliente ni validación/publicación; entregable sin KPIs supuestos). Etapa 4 a 16 h (sin capacitación). **Total: 67 h = USD 1005**. Criterio del consultor: no prometer KPIs ni funciones que aún no se definieron; los accesos por cliente son del portal, no del tablero.
- 2026-11-15: nueva diapositiva "Forma de pago" (pago por etapa finalizada, enlace a billetera móvil, montos netos sin retenciones, sin factura, recibo por etapa con diseño de ejemplo animado). La presentación queda en 15 diapositivas.
- 2026-11-15: generado `entregables/Aceptacion_Propuesta_Strategic_Support.docx` (2 páginas, 11 cláusulas: objeto, alcance y montos, cambios, entrega/aceptación, pago neto por etapa con recibo, responsabilidades del cliente, confidencialidad, propiedad —satélite del cliente, portal de dataStudio—, portal con cancelación a 30 días, terminación, comunicaciones; firmas). Plazos de 5 días hábiles y 30 días son propuestas editables.
- 2026-11-15: etapa 2 aclarada en aceptación y web: el levantamiento y la definición del alcance de los satélites son trabajo cobrable por horas (2a), y el desarrollo se cotiza y aprueba después (2b).

## 2026-11-13 — Sesión 2: aclaraciones de alcance
**Aclarado por el consultor**
- Cliente propio de **datastudio.es**.
- **Sin Fabric ni base intermedia**: conexión directa Power BI → API de Contífico.
- **Sistemas satélites** para sacar a la firma de Excel (fuentes fijas y estructuradas) combinados con la API.
- Licenciamiento con **PortalBI** (una licencia, escalar después).

**Hecho**
- Reescritos `arquitectura.md`, `performance.md`, `contexto-proyecto.md`, `costos-licenciamiento.md`, `riesgos.md` y `solicitud-proveedor.md` (preguntas nuevas: restricción por IP, filtro por saldo pendiente, endpoint de saldos, efecto de los cobros en `fecha_modificacion`).
- Decisiones D-011 a D-015.

- Generado el entregable `entregables/Solicitud_API_Contifico.docx`: carta de la firma a Siigo Contífico, verificada abriéndola en Word (3 páginas). Corregido a pedido del consultor: eliminadas las referencias a "empresa piloto" y a la implementación (Power BI, actualizaciones), que son internas.

**Pendiente**
- Detalle del consultor para el documento de cotización y otro requerimiento que enviará.
- Envío de la solicitud al proveedor por parte de la firma.

## 2026-11-13 — Sesión 1: descubrimiento de la API y estructura del proyecto
**Hecho**
- Se clonó y leyó completa la documentación pública v1 (`contifico/contifico.github.io`, 29 páginas).
- Pruebas sin credenciales contra `api.contifico.com`: métodos (`OPTIONS`) de todos los endpoints v1 y v2, errores de autenticación, cabeceras; descubrimiento de la **API v2** y extracción de sus esquemas.
- Revisión de 12 repositorios públicos que consumen la API (incluye un ETL a Power BI y una especificación OpenAPI v2).
- Investigación de planes y precios de Siigo Contífico (qué planes incluyen API Key) y de licenciamiento Power BI/Fabric.
- Creada la carpeta `/docs` con la memoria del proyecto, `CLAUDE.md`, y dos skills de proyecto: `contifico-api` (con script de sondeo de solo lectura) y `powerbi-contifico` (Power Query y DAX).
- Habilitado el plugin `powerbi-authoring` a nivel de proyecto; verificado que hay actualización de skills-for-fabric (0.3.7 → 0.3.22).

**Pendiente**
- Reunión con la firma: preguntas de la parte A de [solicitud-proveedor.md](solicitud-proveedor.md).
- Que la firma envíe a Siigo Contífico la solicitud (partes B y C).
- Con la key de prueba: ejecutar [plan-pruebas-api.md](plan-pruebas-api.md).
- Decidir si se actualiza skills-for-fabric (D-010).
