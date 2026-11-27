import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from db import run_query
from styles import page_header, decision_box, kpi_card, plotly_layout, COLORWAY, VERDE_ACENTO, DORADO

SQL_EMBUDO = """
SELECT
  dp.categoria_nombre AS categoria,
  COALESCE(r.region, 'Sin region') AS region,
  COUNT(*) AS publicaciones,
  COUNT(*) FILTER (WHERE h.num_favoritos > 0) AS con_favoritos,
  COUNT(*) FILTER (WHERE h.num_conversaciones > 0) AS con_conversaciones,
  COUNT(*) FILTER (WHERE h.num_ofertas > 0) AS con_ofertas,
  COUNT(v.publicacion_id) AS vendidas
FROM public.hecho_publicaciones h
JOIN public.dim_producto dp ON dp.producto_sk = h.producto_sk
JOIN public.dim_ubicacion u ON u.ubicacion_sk = h.ubicacion_sk
LEFT JOIN public.dim_region r ON r.region_sk = u.region_sk
LEFT JOIN bi.v_ventas v ON v.publicacion_id = h.publicacion_id
WHERE COALESCE(h.eliminada, false) = false
  AND (:categoria IS NULL OR dp.categoria_nombre = :categoria)
GROUP BY dp.categoria_nombre, r.region;
"""

SQL_FOTOS = """
SELECT
  CASE WHEN h.num_fotos > 0 THEN 'Con fotos' ELSE 'Sin fotos' END AS con_fotos,
  AVG(h.num_ofertas)::numeric(10,2) AS ofertas_por_publicacion
FROM public.hecho_publicaciones h
WHERE COALESCE(h.eliminada, false) = false
GROUP BY 1;
"""

SQL_NEGOCIACION = """
SELECT
  CASE WHEN h.negociable THEN 'Negociable' ELSE 'Precio fijo' END AS negociacion,
  AVG(h.num_ofertas)::numeric(10,2) AS ofertas_por_publicacion
FROM public.hecho_publicaciones h
WHERE COALESCE(h.eliminada, false) = false
GROUP BY 1;
"""


def _decision_text(conv_pct: float) -> str:
    if conv_pct < 40:
        return f"Conversión final de {conv_pct:.1f}% — alerta de embudo: mejorar fotos, precio y tiempos de seguimiento."
    return f"Conversión final de {conv_pct:.1f}% — embudo sano; mantener las prácticas actuales de publicación."


def render():
    page_header("R5 — ¿Cuántas publicaciones llegan a venderse?")

    cat_df = run_query("SELECT DISTINCT categoria_nombre FROM public.dim_producto WHERE categoria_nombre IS NOT NULL ORDER BY categoria_nombre;")
    cat_sel = st.selectbox("Categoría", ["Todas"] + cat_df["categoria_nombre"].dropna().tolist())
    params = {"categoria": None if cat_sel == "Todas" else cat_sel}

    df = run_query(SQL_EMBUDO, params)
    if df.empty:
        st.info("No hay publicaciones registradas.")
        return

    totales = df[["publicaciones", "con_favoritos", "con_conversaciones", "con_ofertas", "vendidas"]].sum()
    conv_pct = totales["vendidas"] / max(totales["publicaciones"], 1) * 100

    k1, k2 = st.columns([1, 2])
    with k1:
        kpi_card("CNV", "Conversión final", f"{conv_pct:.1f}%")
    with k2:
        st.write("")
        decision_box(_decision_text(conv_pct))

    etapas = ["Publicaciones", "Con favoritos", "Con conversaciones", "Con ofertas", "Vendidas"]
    valores = [totales["publicaciones"], totales["con_favoritos"], totales["con_conversaciones"],
               totales["con_ofertas"], totales["vendidas"]]

    fig_embudo = go.Figure(go.Funnel(
        y=etapas, x=valores,
        marker={"color": [VERDE_ACENTO, VERDE_ACENTO, VERDE_ACENTO, VERDE_ACENTO, DORADO]},
    ))
    st.plotly_chart(plotly_layout(fig_embudo, "Embudo de publicaciones"), width='stretch')

    c1, c2 = st.columns(2)
    fotos_df = run_query(SQL_FOTOS)
    fig1 = px.bar(fotos_df, x="con_fotos", y="ofertas_por_publicacion", color="con_fotos",
                  color_discrete_sequence=COLORWAY)
    fig1.update_layout(showlegend=False, xaxis_title="", yaxis_title="Ofertas / publicación")
    c1.plotly_chart(plotly_layout(fig1, "Ofertas por publicación: con vs sin fotos"), width='stretch')

    neg_df = run_query(SQL_NEGOCIACION)
    fig2 = px.bar(neg_df, x="negociacion", y="ofertas_por_publicacion", color="negociacion",
                  color_discrete_sequence=COLORWAY)
    fig2.update_layout(showlegend=False, xaxis_title="", yaxis_title="Ofertas / publicación")
    c2.plotly_chart(plotly_layout(fig2, "Ofertas por publicación: negociable vs fijo"), width='stretch')
