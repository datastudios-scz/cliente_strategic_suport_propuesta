# Aprendizajes

> Registro acumulativo. Formato: fecha · aprendizaje · fuente/confianza (✅ verificado · 📄 documentado · 🔎 terceros · ❓ hipótesis). Lo más reciente arriba.

## 2026-11-13 — Sesión 2: implicaciones de la conexión directa
31. Con actualización incremental particionada por fecha de emisión, los **cobros sobre documentos antiguos no se recogen** (esas particiones no se vuelven a leer) → la cartera necesita una tabla aparte no incremental, o un filtro por saldo pendiente del proveedor (no documentado). Diseño ❓
32. El tipo de credencial **"Web API"** de Power BI solo envía la key como parámetro de URL (`ApiKeyName`); Contífico la exige en el header `Authorization` → en conexión directa la key va como parámetro del modelo o en un conector personalizado (Power Query SDK, autenticación *Key*) que requiere gateway. 📄
33. Power BI actualiza desde la nube de Microsoft (IPs variables): una eventual restricción por IP del proveedor obligaría a usar gateway con IP fija → pregunta incluida en la solicitud. 📄

## 2026-11-13 — Sesión 1: descubrimiento

### Proveedor y documentación
1. **Contífico es "Siigo Contífico"**: parte del Grupo Siigo desde la fusión anunciada el 25-ago-2020; `contifico.com` redirige a `siigo.com/ec`. ✅
2. La documentación pública (`contifico.github.io`, repo `contifico/contifico.github.io`) cubre **solo la v1**; su contenido se editó por última vez en jun-2022 (último commit jun-2023, hecho por personal de Siigo). Está desactualizada: IVA 12%, rutas inconsistentes, textos copiados entre páginas. ✅
3. **Existe una API v2** (Django REST Framework) que no aparece en el sitio oficial. Hay una especificación OpenAPI "Documentacion API V2" (mismo texto de autenticación que la doc oficial) en el repo MIT `mcphub-ec/mcp-contifico`. 🔎✅
4. El blog oficial de Siigo confirma que para integrar "necesitas un plan que incluya acceso a API", y que al pedir credenciales "se definen los permisos según los módulos a integrar". ✅

### Comportamiento real de la API (pruebas sin credenciales)
5. La API está viva (2026-11-13): `https://api.contifico.com/sistema/api/v1/` y `/v2/`; `/v3/` no existe. ✅
6. Header `Authorization: <API_KEY>` crudo, **sin** "Bearer". ✅📄
7. **1 API key = 1 empresa**: con key inválida v1 responde `401` "Error al validar credenciales Empresa matching query does not exist." ✅
8. **v2 responde 404 (no 401) en errores de autenticación**: `"AUTHORIZATION NO ENVIADO"` o `"EMPRESA NO ENCONTRADA"`. ✅
9. `OPTIONS` funciona **sin credenciales**: en v1 da los métodos permitidos y en v2 además el **esquema de campos** de cada recurso. Herramienta útil de descubrimiento. ✅
10. v1 usa `Content-Type: text/json-comment-filtered` (atípico); v2 `application/json`. ✅
11. Sin cabeceras de rate limit en las respuestas observadas; límites no documentados. ✅ (ausencia)
12. En v2 las rutas necesitan **barra final**: sin ella → 301. ✅
13. CORS `*` y HSTS activos. ✅

### Datos y endpoints
14. **Asientos**: v1 solo permite consultar por ID; **v2 lista** con `page`, `fecha_inicial`, `fecha_final`, `centro_costo`. Campos: `id`, `fecha`, `glosa`, `detalles[cuenta_id, centro_costo_id, tipo D/H, valor]`. Sin número de asiento, origen ni fecha de modificación. ✅📄
15. **No hay endpoint de saldos/balance**: los EEFF se calculan desde asientos; el Balance General exige histórico completo o apertura. 📄
16. El plan de cuentas no trae `padre_id` ni saldos → jerarquía por código. 📄❓
17. **Documentos v2** traen `fecha_modificacion` (filtrable), `retenciones[]`, `cobros_read_only[]`, `cuenta_id` y `centro_costo_id` por línea. ✅📄
18. El campo `subtotal_12` sigue existiendo en v2 aunque el IVA general es **15% desde el 1-abr-2024** → tratar como "subtotal gravado". ✅❓
19. **Movimientos de inventario v2** traen `costo_promedio` por línea (permite margen); en v1 no hay filtro de fecha. ✅📄
20. **Persona v2** trae `sueldo`, `dias_credito`, `cupo_credito`, `vendedor_asignado`; sus filtros de fecha usan **AAAA-MM-DD** (el resto dd/mm/aaaa). ✅📄
21. Nómina (`rrhh/rol-pago/`) exige cédula + período + año + mes: una llamada por empleado y período; datos sensibles. 📄
22. Los cruces de documentos solo admiten `POST` (no se leen) → el `saldo` del documento es la verdad del pendiente. 📄

### Evidencia de producción (repos públicos)
23. Documentos v1: si no se usa `result_size`/`result_page`, la API ignora la paginación y devuelve cargas masivas que agotan el tiempo de espera (`IlPicasso/InventarioContifico`). 🔎
24. Plan de cuentas lento con páginas grandes (mismo repo limita a 100). 🔎
25. Hay un ETL público Contífico → PostgreSQL → Power BI (`ElianaEras/contifico_etl`) que extrae asientos con la v2 siguiendo `next`. 🔎
26. Los clientes públicos usan timeouts de 30–60 s y reintentos exponenciales ante 429/5xx. 🔎

### Costos
27. API Key incluida solo en **Gestión Plus** (sin contabilidad), **Sistema Contable Plus** ("API Key (1)") y **Premium** ("Ilimitado"), y sus variantes con punto de venta. **No** en Plan Contador, Esencial ni Facturación Electrónica (JSON de la página de planes, 2026-11-13). ✅
28. Sin evidencia de cobro por llamada. ✅ (ausencia) ❓

### Entorno de trabajo
29. En esta red, `curl` de Windows (schannel) falla con `CRYPT_E_NO_REVOCATION_CHECK`: usar `curl --ssl-no-revoke` y `git -c http.sslBackend=openssl`. Python (`urllib`) funciona sin ajustes. ✅
30. El plugin `fabric-skills` local estaba en 0.3.7 (última: 0.3.22, 2026-11-12). La 0.3.17 corrige la conexión del MCP FabricIQ en Claude Code, que al iniciar la sesión fallaba con "Incompatible auth server". ✅
