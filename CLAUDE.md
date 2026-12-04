# Proyecto: Tableros Power BI sobre Siigo Contífico (Ecuador)

Proyecto de datastudio.es para una firma contable ecuatoriana que lleva la contabilidad de varias empresas en Siigo Contífico. Tableros Power BI (estados financieros, cartera, ventas, bancos, impuestos) **conectados directamente a la API** (una API key por empresa), **sin base intermedia ni Fabric**, más **sistemas satélites** que reemplazan los Excel del cliente; publicación con **PortalBI** (solución de datastudio.es).

## Al empezar cada sesión
1. Leer `docs/README.md` (estado actual, próximos pasos e índice).
2. Para cualquier tema de la API: skill `contifico-api` y `docs/api-contifico.md`.
3. Para Power Query/DAX: skill `powerbi-contifico`; para reportes PBIR: plugin `powerbi-authoring`.

## Al terminar cada sesión
- Añadir entrada en `docs/bitacora.md`; hallazgos en `docs/aprendizajes.md` (con fuente y confianza ✅📄🔎❓); decisiones en `docs/decisiones.md`; actualizar "Estado actual" en `docs/README.md`.
- Si se confirma o refuta algo de la API, actualizar `docs/api-contifico.md` / `docs/api-v2-esquemas.md`.

## Reglas
- Idioma: español. Fechas absolutas (AAAA-MM-DD).
- **Solo lectura** sobre la API (GET/OPTIONS). Nunca POST/PUT/PATCH/DELETE.
- **API keys**: nunca en archivos, comandos, PBIX compartidos, logs ni memoria. Se leen de la variable de entorno `CONTIFICO_API_KEY` (o `CONTIFICO_API_KEY_<ALIAS>`).
- No mostrar datos personales de las empresas sin enmascarar.
- Red de este equipo: `curl --ssl-no-revoke`; `git -c http.sslBackend=openssl`. Nunca desactivar la validación de certificados.
- Descargas de terceros: en un directorio aislado del scratchpad, solo lectura, nunca ejecutar su código con keys reales.
