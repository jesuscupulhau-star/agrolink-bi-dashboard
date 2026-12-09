import unicodedata

import pandas as pd
import streamlit as st
import plotly.express as px
from db import run_query
from styles import page_header, decision_box, kpi_card, plotly_layout, COLORWAY

# Cada base entrega las mismas columnas: fecha_id, modalidad_venta, producto_sk,
# monto y precio_unitario, para que el resto de la pagina sea igual con cualquiera.
FUENTES = {
    "Todas las ofertas": {
        "cte": """
            SELECT o.fecha_id, COALESCE(o.modalidad_venta, 'individual') AS modalidad_venta,
                   o.producto_sk, o.monto, o.precio_unitario
            FROM public.hecho_ofertas o
        """,
        "unidad": "ofertas",
        "nota": "Monto ofertado en todas las ofertas (aceptadas o no). Es la base con más registros y variedad de días.",
    },
    "Ventas cerradas": {
        "cte": """
            SELECT v.fecha_id, v.modalidad_venta, v.producto_sk, v.monto, v.precio_unitario
            FROM bi.v_ventas v
        """,
        "unidad": "ventas",
        "nota": "Solo operaciones concretadas (y ofertas aceptadas sin operación). Es el ticket real, pero hay pocos registros.",
    },
    "Precio publicado": {
        "cte": """
            SELECT p.fecha_publicacion_id AS fecha_id, COALESCE(p.modalidad_venta, 'individual') AS modalidad_venta,
                   p.producto_sk, p.precio AS monto, p.precio_unitario
            FROM public.hecho_publicaciones p
            WHERE COALESCE(p.eliminada, false) = false
        """,
        "unidad": "publicaciones",
        "nota": "Precio al que se publica el producto, según el día en que se publicó.",
    },
}

FILTROS_WHERE = """
WHERE (:anio IS NULL OR t.anio = :anio)
  AND (:temporada IS NULL OR t.temporada = :temporada)
"""

SQL_FILTROS = """
WITH base AS ({cte})
SELECT DISTINCT t.anio, t.temporada
FROM base b
JOIN public.dim_tiempo t ON t.fecha_id = b.fecha_id;
"""

SQL = """
WITH base AS ({cte})
SELECT
  t.anio,
  t.semestre,
  t.temporada,
  t.nombre_dia,
  CASE WHEN t.es_fin_de_semana THEN 'Fin de semana' ELSE 'Entre semana' END AS tipo_dia,
  CASE WHEN b.modalidad_venta = 'lot' THEN 'Lote' ELSE 'Individual' END AS modalidad_venta,
  COALESCE(dp.tipo_nombre, 'Sin clasificar') AS tipo_producto,
  COUNT(*) AS num_ventas,
  ROUND(AVG(b.monto), 2) AS monto_promedio,
  ROUND(AVG(b.precio_unitario), 2) AS precio_unitario_promedio
FROM base b
JOIN public.dim_tiempo t ON t.fecha_id = b.fecha_id
LEFT JOIN public.dim_producto dp ON dp.producto_sk = b.producto_sk
""" + FILTROS_WHERE + """
GROUP BY t.anio, t.semestre, t.temporada, t.nombre_dia, t.es_fin_de_semana,
         b.modalidad_venta, dp.tipo_nombre
ORDER BY monto_promedio DESC;
"""

SQL_SERIE = """
WITH base AS ({cte})
SELECT
  t.fecha,
  CASE WHEN t.es_fin_de_semana THEN 'Fin de semana' ELSE 'Entre semana' END AS tipo_dia,
  COUNT(*) AS num_ventas,
  ROUND(AVG(b.monto), 2) AS ticket_promedio
FROM base b
JOIN public.dim_tiempo t ON t.fecha_id = b.fecha_id
""" + FILTROS_WHERE + """
GROUP BY t.fecha, t.es_fin_de_semana
ORDER BY t.fecha;
"""

ORDEN_DIAS = {"lunes": 1, "martes": 2, "miercoles": 3, "jueves": 4,
              "viernes": 5, "sabado": 6, "domingo": 7}


def _orden_dia(nombre) -> int:
    n = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode().lower().strip()
    return ORDEN_DIAS.get(n, 99)


def _ticket(df: pd.DataFrame, tipo_dia: str):
    """Ticket promedio ponderado por numero de registros. None si no hay datos."""
    sub = df[(df["tipo_dia"] == tipo_dia) & df["monto_promedio"].notna()]
    total = sub["num_ventas"].sum()
    if sub.empty or total == 0:
        return None
    return float((sub["monto_promedio"] * sub["num_ventas"]).sum() / total)


def _ponderado(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Ticket promedio ponderado por numero de registros, agrupado por `by`."""
    d = df.dropna(subset=["monto_promedio"]).copy()
    d["_total"] = d["monto_promedio"] * d["num_ventas"]
    g = d.groupby(by, as_index=False).agg(_total=("_total", "sum"), num_ventas=("num_ventas", "sum"))
    g["monto_promedio"] = g["_total"] / g["num_ventas"]
    return g[[by, "monto_promedio", "num_ventas"]]


def _fmt(valor) -> str:
    return "Sin registros" if valor is None else f"${valor:,.0f}"


def _decision_text(ticket_fin, ticket_entre) -> str:
    if ticket_fin is None or ticket_entre is None:
        return ("Todavía no hay registros en ambos tipos de día con estos filtros; "
                "cambia la base de análisis, el año o la temporada para compararlos.")
    if ticket_fin > ticket_entre:
        dif = (ticket_fin / max(ticket_entre, 1) - 1) * 100
        return f"El ticket de fin de semana es {dif:.1f}% más alto; concentrar promociones y atención comercial en esos días."
    dif = (ticket_entre / max(ticket_fin, 1) - 1) * 100
    return f"El ticket entre semana es {dif:.1f}% más alto; priorizar la atención comercial en días hábiles."


def _a_numero(df: pd.DataFrame, columnas) -> None:
    # PostgreSQL devuelve ROUND(AVG(..)) como Decimal; se convierte para evitar NaN.
    for col in columnas:
        df[col] = pd.to_numeric(df[col], errors="coerce")


def render():
    page_header("R3 — ¿Cuándo y cómo se vende más caro?")

    fuente_sel = st.radio("Base de análisis", list(FUENTES), horizontal=True)
    fuente = FUENTES[fuente_sel]
    cte = fuente["cte"]
    unidad = fuente["unidad"]
    st.caption(fuente["nota"])

    filtros = run_query(SQL_FILTROS.format(cte=cte))
    anios = sorted(filtros["anio"].dropna().astype(int).unique().tolist())
    temporadas = sorted(filtros["temporada"].dropna().unique().tolist())

    f1, f2 = st.columns(2)
    anio_sel = f1.selectbox("Año", ["Todos"] + anios)
    temp_sel = f2.selectbox("Temporada", ["Todas"] + temporadas)

    params = {
        "anio": None if anio_sel == "Todos" else int(anio_sel),
        "temporada": None if temp_sel == "Todas" else temp_sel,
    }

    df = run_query(SQL.format(cte=cte), params)
    if df.empty:
        st.info("No hay registros para los filtros seleccionados.")
        return
    _a_numero(df, ("monto_promedio", "precio_unitario_promedio", "num_ventas"))

    ticket_fin = _ticket(df, "Fin de semana")
    ticket_entre = _ticket(df, "Entre semana")
    total_reg = int(df["num_ventas"].sum())

    k1, k2, k3, k4 = st.columns([1, 1, 1, 2])
    with k1:
        kpi_card("TKT", "Ticket entre semana", _fmt(ticket_entre))
    with k2:
        kpi_card("TKT", "Ticket fin de semana", _fmt(ticket_fin))
    with k3:
        kpi_card("N", f"Registros ({unidad})", f"{total_reg:,}")
    with k4:
        st.write("")
        decision_box(_decision_text(ticket_fin, ticket_entre))

    if ticket_fin is None or ticket_entre is None:
        faltante = "fin de semana" if ticket_fin is None else "entre semana"
        st.info(f"Con esta base no hay {unidad} en {faltante}. Prueba con otra base de análisis.")

    c1, c2 = st.columns(2)
    por_mod = _ponderado(df, "modalidad_venta")
    fig1 = px.bar(por_mod, x="modalidad_venta", y="monto_promedio", color="modalidad_venta",
                  text_auto=",.0f", color_discrete_sequence=COLORWAY)
    fig1.update_layout(showlegend=False, xaxis_title="", yaxis_title="Ticket promedio")
    c1.plotly_chart(plotly_layout(fig1, "Ticket: Individual vs Lote"), width='stretch')

    por_tipo = _ponderado(df, "tipo_dia")
    fig2 = px.bar(por_tipo, x="tipo_dia", y="monto_promedio", color="tipo_dia",
                  text_auto=",.0f", color_discrete_sequence=COLORWAY)
    fig2.update_layout(showlegend=False, xaxis_title="", yaxis_title="Ticket promedio")
    c2.plotly_chart(plotly_layout(fig2, "Ticket: semana vs fin de semana"), width='stretch')

    por_dia = _ponderado(df, "nombre_dia")
    por_dia = por_dia.sort_values("nombre_dia", key=lambda s: s.map(_orden_dia))
    fig_dia = px.bar(por_dia, x="nombre_dia", y="monto_promedio", color="nombre_dia",
                     text_auto=",.0f", color_discrete_sequence=COLORWAY)
    fig_dia.update_layout(showlegend=False, xaxis_title="", yaxis_title="Ticket promedio")
    st.plotly_chart(plotly_layout(fig_dia, "Ticket por día de la semana"), width='stretch')

    serie = run_query(SQL_SERIE.format(cte=cte), params)
    if not serie.empty:
        _a_numero(serie, ("ticket_promedio", "num_ventas"))
        serie["fecha"] = pd.to_datetime(serie["fecha"])
        if serie["fecha"].nunique() > 90:
            granularidad = "mensual"
            serie["periodo"] = serie["fecha"].dt.strftime("%Y-%m")
            serie["_total"] = serie["ticket_promedio"] * serie["num_ventas"]
            serie = serie.groupby(["periodo", "tipo_dia"], as_index=False).agg(
                _total=("_total", "sum"), num_ventas=("num_ventas", "sum"))
            serie["ticket_promedio"] = serie["_total"] / serie["num_ventas"]
        else:
            granularidad = "diario"
            serie["periodo"] = serie["fecha"].dt.strftime("%Y-%m-%d")
        fig3 = px.line(serie, x="periodo", y="ticket_promedio", color="tipo_dia", markers=True,
                       color_discrete_sequence=COLORWAY)
        fig3.update_traces(connectgaps=True)
        fig3.update_layout(xaxis_title="Periodo", yaxis_title="Ticket promedio")
        st.plotly_chart(plotly_layout(fig3, f"Ticket {granularidad}: semana vs fin de semana"), width='stretch')

    por_mod_count = df.groupby("modalidad_venta", as_index=False)["num_ventas"].sum()
    fig4 = px.pie(por_mod_count, names="modalidad_venta", values="num_ventas", hole=0.55,
                  color_discrete_sequence=COLORWAY)
    st.plotly_chart(plotly_layout(fig4, f"{unidad.capitalize()} por modalidad"), width='stretch')
