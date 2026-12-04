// =====================================================================================
// Plantillas Power Query (M) para la API de Siigo Contífico — conexión directa (sin base intermedia)
// Estado: NO probadas contra datos reales (sin API key al 2026-11-13). Validar con
// docs/plan-pruebas-api.md antes de confiar en las cifras.
//
// Cómo usar: en Power BI Desktop, Inicio > Transformar datos > Nueva fuente >
// Consulta en blanco > Editor avanzado. Crear cada bloque como una consulta con el
// NOMBRE indicado en su encabezado (las funciones se llaman entre sí por nombre).
//
// Parámetros (Inicio > Administrar parámetros > Nuevo):
//   ContificoApiKey  Texto  (la key de UNA empresa)
//   FechaDesde       Fecha  (inicio del histórico a cargar)
//   FechaHasta       Fecha  (fin; p. ej. hoy)
//
// SEGURIDAD: el valor de ContificoApiKey queda guardado dentro del PBIX/modelo. No enviar
// el PBIX con keys; en el servicio, acceso restringido a quien administra el modelo.
// Credencial del origen: "Anónima" + "Omitir prueba de conexión".
// =====================================================================================


// -------------------------------------------------------------------------------------
// Consulta: fnContificoGet
// URL base FIJA + RelativePath/Query => el servicio Power BI puede refrescarla.
// version: "v1" | "v2"   ruta: p. ej. "contabilidad/asiento/"   consulta: valores TEXTO
// -------------------------------------------------------------------------------------
(version as text, ruta as text, optional consulta as nullable record) as any =>
let
    RutaFinal = if Text.EndsWith(ruta, "/") then ruta else ruta & "/",   // v2 exige barra final
    Respuesta = Web.Contents(
        "https://api.contifico.com",
        [
            RelativePath = "sistema/api/" & version & "/" & RutaFinal,
            Query = if consulta = null then [] else consulta,
            Headers = [Authorization = ContificoApiKey, Accept = "application/json"],
            ManualStatusHandling = {400, 401, 403, 404, 429, 500, 502, 503, 504},
            Timeout = #duration(0, 0, 2, 0)
        ]
    ),
    Estado = Value.Metadata(Respuesta)[Response.Status],
    Texto = Text.Trim(Text.FromBinary(Respuesta, TextEncoding.Utf8)),
    // v1 usa Content-Type "text/json-comment-filtered": por defensa, quitar /* */ si viniera.
    TextoLimpio =
        if Text.StartsWith(Texto, "/*") and Text.EndsWith(Texto, "*/")
        then Text.Middle(Texto, 2, Text.Length(Texto) - 4)
        else Texto,
    Cuerpo = try Json.Document(TextoLimpio) otherwise TextoLimpio,
    EsAuth = Estado = 401 or Estado = 403 or (Estado = 404 and version = "v2"),
    Resultado =
        if Estado = 200 then Cuerpo
        else error Error.Record(
            "Contifico.HTTP" & Number.ToText(Estado),
            "Contífico respondió HTTP " & Number.ToText(Estado) & " en " & version & "/" & RutaFinal
                & (if EsAuth then " (revisar API key / empresa)" else ""),
            Cuerpo
        )
in
    Resultado


// -------------------------------------------------------------------------------------
// Consulta: fnFechaContifico   (fecha -> "dd/MM/yyyy")
// -------------------------------------------------------------------------------------
(d as date) as text => Date.ToText(d, [Format = "dd/MM/yyyy", Culture = "en-US"])


// -------------------------------------------------------------------------------------
// Consulta: fnVentanasMensuales   (lista de registros [ini, fin] mes a mes)
// -------------------------------------------------------------------------------------
(desde as date, hasta as date) as list =>
    List.Generate(
        () => Date.StartOfMonth(desde),
        each _ <= hasta,
        each Date.AddMonths(_, 1),
        each [
            ini = if _ < desde then desde else _,
            fin = List.Min({Date.EndOfMonth(_), hasta})
        ]
    )


// -------------------------------------------------------------------------------------
// Consulta: fnContificoPaginarResult
// Endpoints con result_page/result_size (documentos v1/v2, registro/transaccion).
// IMPORTANTE: sin estos parámetros la API devuelve todo y puede agotar el tiempo.
// -------------------------------------------------------------------------------------
(version as text, ruta as text, filtros as record, optional tamano as nullable number,
 optional maxPaginas as nullable number) as list =>
let
    Tam = if tamano = null then 100 else tamano,
    Max = if maxPaginas = null then 1000 else maxPaginas,
    Pagina = (n as number) as list =>
        let
            r = fnContificoGet(version, ruta,
                    Record.Combine({filtros, [result_size = Number.ToText(Tam), result_page = Number.ToText(n)]}))
        in
            if r is list then r else {},
    Paginas = List.Generate(
        () => [n = 1, datos = Pagina(1)],
        each [n] <= Max and List.Count([datos]) > 0,
        each [n = [n] + 1, datos = if List.Count([datos]) < Tam then {} else Pagina([n] + 1)],
        each [datos]
    )
in
    List.Combine(Paginas)


// -------------------------------------------------------------------------------------
// Consulta: fnContificoPaginarPage
// Endpoints v2 con page -> {results, next} (asientos; también personas/productos ❓).
// No se usa la URL de "next" directamente: se incrementa page (URL base fija).
// -------------------------------------------------------------------------------------
(ruta as text, filtros as record, optional maxPaginas as nullable number) as list =>
let
    Max = if maxPaginas = null then 2000 else maxPaginas,
    Pagina = (n as number) as record =>
        let
            r = fnContificoGet("v2", ruta, Record.Combine({filtros, [page = Number.ToText(n)]})),
            Salida =
                if r is record and Record.HasFields(r, "results") then
                    [datos = r[results], hayMas = Record.FieldOrDefault(r, "next", null) <> null]
                else if r is list then
                    [datos = r, hayMas = false]
                else
                    [datos = {}, hayMas = false]
        in
            Salida,
    Paginas = List.Generate(
        () => [n = 1, p = Pagina(1)],
        each [n] <= Max and List.Count([p][datos]) > 0,
        each [n = [n] + 1, p = if [p][hayMas] then Pagina([n] + 1) else [datos = {}, hayMas = false]],
        each [p][datos]
    )
in
    List.Combine(Paginas)


// -------------------------------------------------------------------------------------
// Consulta: PlanCuentas
// -------------------------------------------------------------------------------------
let
    Datos = fnContificoGet("v1", "contabilidad/cuenta-contable/"),
    Lista = if Datos is list then Datos else if Datos is record and Record.HasFields(Datos, "results") then Datos[results] else {},
    Tabla = Table.FromRecords(Lista, {"id", "codigo", "nombre", "tipo"}, MissingField.UseNull),
    Nivel = Table.AddColumn(Tabla, "nivel", each List.Count(Text.Split([codigo], ".")), Int64.Type),
    Padre = Table.AddColumn(Nivel, "codigo_padre", each
        let partes = Text.Split([codigo], ".")
        in if List.Count(partes) <= 1 then null else Text.Combine(List.RemoveLastN(partes, 1), "."), type nullable text),
    Grupo = Table.AddColumn(Padre, "grupo_eeff", each
        // Validar contra el plan de cuentas real de cada empresa (estructura tipo Supercias).
        let d = Text.Start([codigo], 1)
        in if d = "1" then "Activo" else if d = "2" then "Pasivo" else if d = "3" then "Patrimonio"
           else if d = "4" then "Ingresos" else if d = "5" then "Costos y gastos" else "Otros", type text),
    Naturaleza = Table.AddColumn(Grupo, "naturaleza", each
        if List.Contains({"Pasivo", "Patrimonio", "Ingresos"}, [grupo_eeff]) then "Acreedora" else "Deudora", type text),
    Final = Table.RenameColumns(Naturaleza, {{"id", "cuenta_id"}})
in
    Final


// -------------------------------------------------------------------------------------
// Consulta: AsientoLineas   (libro diario a nivel de línea; API v2, ventanas mensuales)
// -------------------------------------------------------------------------------------
let
    Ventanas = fnVentanasMensuales(FechaDesde, FechaHasta),
    PorVentana = List.Transform(Ventanas, (v) =>
        fnContificoPaginarPage(
            "contabilidad/asiento/",
            [fecha_inicial = fnFechaContifico(v[ini]), fecha_final = fnFechaContifico(v[fin])]
        )
    ),
    Registros = List.Buffer(List.Combine(PorVentana)),
    Tabla = Table.FromRecords(Registros, {"id", "fecha", "glosa", "detalles"}, MissingField.UseNull),
    SinDuplicados = Table.Distinct(Tabla, {"id"}),
    Lineas = Table.ExpandListColumn(SinDuplicados, "detalles"),
    Columnas = Table.ExpandRecordColumn(Lineas, "detalles", {"cuenta_id", "centro_costo_id", "tipo", "valor"}),
    Tipos = Table.TransformColumns(Columnas, {
        {"fecha", each Date.FromText(_, [Format = "dd/MM/yyyy", Culture = "en-US"]), type date},
        {"valor", each if _ = null then 0 else Number.FromText(Text.From(_), "en-US"), type number}
    }),
    Debe = Table.AddColumn(Tipos, "debe", each if [tipo] = "D" then [valor] else 0, type number),
    Haber = Table.AddColumn(Debe, "haber", each if [tipo] = "H" then [valor] else 0, type number),
    Firmado = Table.AddColumn(Haber, "valor_firmado", each [debe] - [haber], type number),
    Final = Table.RenameColumns(Firmado, {{"id", "asiento_id"}})
in
    Final


// -------------------------------------------------------------------------------------
// Consulta: Documentos   (cabecera de ventas y compras; v2, ventanas mensuales)
// -------------------------------------------------------------------------------------
let
    Ventanas = fnVentanasMensuales(FechaDesde, FechaHasta),
    PorTipo = List.Transform({"CLI", "PRO"}, (tr) =>
        List.Transform(Ventanas, (v) =>
            fnContificoPaginarResult("v2", "documento/",
                [tipo_registro = tr, fecha_inicial = fnFechaContifico(v[ini]), fecha_final = fnFechaContifico(v[fin])], 100)
        )
    ),
    Registros = List.Buffer(List.Combine(List.Combine(PorTipo))),
    Campos = {"id", "documento", "tipo_registro", "tipo_documento", "estado", "anulado", "electronico",
              "fecha_emision", "fecha_vencimiento", "fecha_modificacion", "persona_id",
              "subtotal_0", "subtotal_12", "iva", "ice", "servicio", "total", "saldo",
              "detalles", "cobros", "retenciones"},
    Tabla = Table.FromRecords(Registros, Campos, MissingField.UseNull),
    SinDuplicados = Table.Distinct(Tabla, {"id"}),
    AFecha = (t) => try Date.FromText(t, [Format = "dd/MM/yyyy", Culture = "en-US"]) otherwise null,  // ❓ formato de fecha_modificacion
    Fechas = Table.TransformColumns(SinDuplicados, {
        {"fecha_emision", AFecha, type nullable date},
        {"fecha_vencimiento", AFecha, type nullable date},
        {"fecha_modificacion", AFecha, type nullable date}
    }),
    Importes = Table.TransformColumns(Fechas,
        List.Transform({"subtotal_0", "subtotal_12", "iva", "ice", "servicio", "total", "saldo"},
            (c) => {c, each if _ = null then null else Number.FromText(Text.From(_), "en-US"), type nullable number})),
    Final = Table.RenameColumns(Importes, {{"id", "documento_id"}, {"documento", "numero"}})
in
    Final
// Para líneas, cobros y retenciones: referenciar "Documentos", conservar documento_id y
// expandir las columnas de lista "detalles", "cobros" y "retenciones" en consultas separadas.
