import streamlit as st
import plotly.express as px
from db import run_query
from styles import page_header, decision_box, kpi_card, plotly_layout, COLORWAY

SQL = """
SELECT
  t.anio,
  t.semestre,
  t.temporada,
  CASE WHEN t.es_fin_de_semana THEN 'Fin de semana' ELSE 'Entre semana' END AS tipo_dia,
  CASE WHEN v.modalidad_venta = 'lot' THEN 'Lote' ELSE 'Individual' END AS modalidad_venta,
  dp.tipo_nombre AS tipo_producto,
  COUNT(*) AS num_ventas,
  ROUND(AVG(v.monto), 2) AS monto_promedio,
  ROUND(AVG(v.precio_unitario), 2) AS precio_unitario_promedio
FROM bi.v_ventas v
JOIN public.dim_tiempo t ON t.fecha_id = v.fecha_id
JOIN public.dim_producto dp ON dp.producto_sk = v.producto_sk
WHERE (:anio IS NULL OR t.anio = :anio)
  AND (:temporada IS NULL OR t.temporada = :temporada)
GROUP BY t.anio, t.semestre, t.temporada, t.es_fin_de_semana, v.modalidad_venta, dp.tipo_nombre
ORDER BY monto_promedio DESC;
"""

SQL_MENSUAL = """
SELECT
  t.anio,
  t.mes,
  CASE WHEN t.es_fin_de_semana THEN 'Fin de semana' ELSE 'Entre semana' END AS tipo_dia,
  ROUND(AVG(v.monto), 2) AS ticket_promedio
FROM bi.v_ventas v
JOIN public.dim_tiempo t ON t.fecha_id = v.fecha_id
WHERE (:anio IS NULL OR t.anio = :anio)
  AND (:temporada IS NULL OR t.temporada = :temporada)
GROUP BY t.anio, t.mes, t.es_fin_de_semana
ORDER BY t.anio, t.mes;
"""


def _decision_text(ticket_fin: float, ticket_entre: float) -> str:
    if ticket_fin > ticket_entre:
        dif = (ticket_fin / max(ticket_entre, 1) - 1) * 100
        return f"El ticket de fin de semana es {dif:.1f}% más alto; concentrar promociones y atención comercial en esos días."
    dif = (ticket_entre / max(ticket_fin, 1) - 1) * 100
    return f"El ticket entre semana es {dif:.1f}% más alto; priorizar la atención comercial en días hábiles."


def render():
    page_header("R3 — ¿Cuándo y cómo se vende más caro?")

    anios_df = run_query("SELECT DISTINCT anio FROM public.dim_tiempo WHERE anio = 2026 ORDER BY anio;")
    temp_df = run_query("SELECT DISTINCT temporada FROM public.dim_tiempo WHERE temporada IS NOT NULL ORDER BY temporada;")

    f1, f2 = st.columns(2)
    anio_sel = f1.selectbox("Año", ["Todos"] + anios_df["anio"].dropna().astype(int).tolist())
    temp_sel = f2.selectbox("Temporada", ["Todas"] + temp_df["temporada"].dropna().tolist())

    params = {
        "anio": None if anio_sel == "Todos" else int(anio_sel),
        "temporada": None if temp_sel == "Todas" else temp_sel,
    }

    df = run_query(SQL, params)
    if df.empty:
        st.info("No hay ventas para los filtros seleccionados.")
        return

    ticket_fin = df[df["tipo_dia"] == "Fin de semana"]["monto_promedio"].mean() or 0
    ticket_entre = df[df["tipo_dia"] == "Entre semana"]["monto_promedio"].mean() or 0

    k1, k2 = st.columns([1, 2])
    with k1:
        kpi_card("TKT", "Ticket fin de semana", f"${ticket_fin:,.0f}")
    with k2:
        st.write("")
        decision_box(_decision_text(ticket_fin, ticket_entre))

    c3, c4 = st.columns(2)
    por_mod = df.groupby("modalidad_venta", as_index=False)["monto_promedio"].mean()
    fig1 = px.bar(por_mod, x="modalidad_venta", y="monto_promedio", color="modalidad_venta",
                  color_discrete_sequence=COLORWAY)
    fig1.update_layout(showlegend=False, xaxis_title="", yaxis_title="Ticket promedio")
    c3.plotly_chart(plotly_layout(fig1, "Ticket: Pieza vs Lote"), width='stretch')

    por_dia = df.groupby("tipo_dia", as_index=False)["monto_promedio"].mean()
    fig2 = px.bar(por_dia, x="tipo_dia", y="monto_promedio", color="tipo_dia",
                  color_discrete_sequence=COLORWAY)
    fig2.update_layout(showlegend=False, xaxis_title="", yaxis_title="Ticket promedio")
    c4.plotly_chart(plotly_layout(fig2, "Ticket: semana vs fin de semana"), width='stretch')

    df_mensual = run_query(SQL_MENSUAL, params)
    if not df_mensual.empty:
        df_mensual["periodo"] = df_mensual["anio"].astype(str) + "-" + df_mensual["mes"].astype(str).str.zfill(2)
        fig3 = px.line(df_mensual, x="periodo", y="ticket_promedio", color="tipo_dia", markers=True,
                       color_discrete_sequence=COLORWAY)
        fig3.update_layout(xaxis_title="Periodo", yaxis_title="Ticket promedio")
        st.plotly_chart(plotly_layout(fig3, "Ticket mensual: semana vs fin de semana"), width='stretch')

    por_mod_count = df.groupby("modalidad_venta", as_index=False)["num_ventas"].sum()
    fig4 = px.pie(por_mod_count, names="modalidad_venta", values="num_ventas", hole=0.55,
                  color_discrete_sequence=COLORWAY)
    st.plotly_chart(plotly_layout(fig4, "Ventas por modalidad"), width='stretch')
