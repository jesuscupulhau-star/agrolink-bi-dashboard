import streamlit as st
import plotly.express as px
from db import run_query
from styles import page_header, decision_box, kpi_card, plotly_layout, COLORWAY

SQL_BASE = """
SELECT
  t.anio,
  dp.categoria_nombre AS categoria,
  COALESCE(r.region, 'Sin region') AS region,
  COUNT(*) AS publicaciones_creadas,
  COUNT(v.publicacion_id) AS publicaciones_convertidas,
  ROUND(
    COUNT(v.publicacion_id)::numeric / NULLIF(COUNT(*), 0) * 100, 2
  ) AS tasa_conversion_pct
FROM public.hecho_publicaciones h
JOIN public.dim_tiempo t ON t.fecha_id = h.fecha_creacion_id
JOIN public.dim_producto dp ON dp.producto_sk = h.producto_sk
JOIN public.dim_ubicacion u ON u.ubicacion_sk = h.ubicacion_sk
LEFT JOIN public.dim_region r ON r.region_sk = u.region_sk
LEFT JOIN bi.v_ventas v ON v.publicacion_id = h.publicacion_id
WHERE COALESCE(h.eliminada, false) = false
  AND (:anio IS NULL OR t.anio = :anio)
  AND (:region IS NULL OR COALESCE(r.region, 'Sin region') = :region)
GROUP BY t.anio, dp.categoria_nombre, r.region
ORDER BY t.anio;
"""


def _decision_text(tasa_global: float) -> str:
    if tasa_global >= 45:
        return f"Buen nivel de conversión global ({tasa_global:.1f}%). Mantener la estrategia actual de publicación."
    if tasa_global >= 30:
        return f"Conversión aceptable ({tasa_global:.1f}%): reforzar fotos y precio en las categorías más débiles."
    return f"Conversión baja ({tasa_global:.1f}%): revisar precios y categorías antes de invertir más en publicidad."


def render():
    page_header("R1 — ¿Qué tanto convierten nuestras publicaciones en ventas?")

    anios_df = run_query("SELECT DISTINCT anio FROM public.dim_tiempo WHERE anio = 2026 ORDER BY anio;")
    regiones_df = run_query("SELECT DISTINCT region FROM public.dim_region ORDER BY region;")

    f1, f2 = st.columns(2)
    anio_sel = f1.selectbox("Año", ["Todos"] + anios_df["anio"].dropna().astype(int).tolist())
    region_sel = f2.selectbox("Región", ["Todas"] + regiones_df["region"].dropna().tolist())

    params = {
        "anio": None if anio_sel == "Todos" else int(anio_sel),
        "region": None if region_sel == "Todas" else region_sel,
    }

    df = run_query(SQL_BASE, params)
    if df.empty:
        st.info("No hay datos para los filtros seleccionados.")
        return

    tasa_global = df["publicaciones_convertidas"].sum() / max(df["publicaciones_creadas"].sum(), 1) * 100

    k1, k2 = st.columns([1, 2])
    with k1:
        kpi_card("CNV", "Conversión total", f"{tasa_global:.1f}%")
    with k2:
        st.write("")
        decision_box(_decision_text(tasa_global))

    c3, c4 = st.columns(2)
    por_cat = (
        df.groupby("categoria")
        .apply(lambda g: g["publicaciones_convertidas"].sum() / max(g["publicaciones_creadas"].sum(), 1) * 100)
        .reset_index(name="tasa_conversion_pct")
        .sort_values("tasa_conversion_pct")
    )
    fig2 = px.bar(por_cat, x="tasa_conversion_pct", y="categoria", orientation="h",
                  color_discrete_sequence=COLORWAY)
    fig2.update_layout(xaxis_title="% conversión", yaxis_title="")
    c3.plotly_chart(plotly_layout(fig2, "Conversión por categoría"), width='stretch')

    por_reg = (
        df.groupby("region")
        .apply(lambda g: g["publicaciones_convertidas"].sum() / max(g["publicaciones_creadas"].sum(), 1) * 100)
        .reset_index(name="tasa_conversion_pct")
        .sort_values("tasa_conversion_pct")
    )
    fig3 = px.bar(por_reg, x="tasa_conversion_pct", y="region", orientation="h",
                  color_discrete_sequence=COLORWAY)
    fig3.update_layout(xaxis_title="% conversión", yaxis_title="")
    c4.plotly_chart(plotly_layout(fig3, "Conversión por región"), width='stretch')

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    disp_df = (
        df.groupby(["categoria", "region"], as_index=False)
        .agg(
            publicaciones_creadas=("publicaciones_creadas", "sum"),
            publicaciones_convertidas=("publicaciones_convertidas", "sum"),
        )
    )
    disp_df["tasa_conversion_pct"] = (
        disp_df["publicaciones_convertidas"] / disp_df["publicaciones_creadas"].replace(0, 1) * 100
    ).round(2)
    fig4 = px.scatter(
        disp_df, x="publicaciones_creadas", y="tasa_conversion_pct",
        color="categoria", size="publicaciones_creadas", hover_name="region",
        color_discrete_sequence=COLORWAY,
    )
    fig4.update_layout(xaxis_title="Publicaciones creadas", yaxis_title="% conversión")
    st.plotly_chart(
        plotly_layout(fig4, "Dispersión: volumen de publicaciones vs. tasa de conversión (por categoría y región)"),
        width='stretch',
    )
