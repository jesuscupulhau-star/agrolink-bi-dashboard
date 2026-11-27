import streamlit as st
import plotly.express as px
from db import run_query
from styles import page_header, decision_box, kpi_card, plotly_layout, COLORWAY

SQL = """
SELECT
  t.anio,
  t.mes,
  du.nombre_negocio,
  du.es_vendedor_verificado,
  COUNT(*) FILTER (WHERE o.es_del_comprador) AS ofertas_recibidas,
  COUNT(*) FILTER (WHERE o.es_del_comprador AND o.respondida) AS respondidas,
  COUNT(*) FILTER (WHERE o.aceptada) AS negociaciones_cerradas,
  COALESCE(SUM(op.monto) FILTER (WHERE op.es_exitosa), 0) AS ventas_totales
FROM public.hecho_ofertas o
JOIN public.dim_tiempo t ON t.fecha_id = o.fecha_id
JOIN public.dim_usuario du ON du.usuario_sk = o.vendedor_sk
LEFT JOIN public.hecho_operaciones op ON op.vendedor_sk = o.vendedor_sk
WHERE (:anio IS NULL OR t.anio = :anio)
GROUP BY t.anio, t.mes, du.nombre_negocio, du.es_vendedor_verificado;
"""


def _decision_text(indice_resp_prom: float) -> str:
    if indice_resp_prom < 80:
        return f"Índice de respuesta promedio {indice_resp_prom:.1f}% — alertar a vendedores con baja respuesta para dar seguimiento."
    return f"Índice de respuesta promedio {indice_resp_prom:.1f}% — buen nivel; enfocar esfuerzo en subir el índice de cierre."


def render():
    page_header("R2 — ¿Qué vendedores responden y cierran más ofertas?")

    anios_df = run_query("SELECT DISTINCT anio FROM public.dim_tiempo WHERE anio = 2026 ORDER BY anio;")
    anio_sel = st.selectbox("Año", ["Todos"] + anios_df["anio"].dropna().astype(int).tolist())
    params = {"anio": None if anio_sel == "Todos" else int(anio_sel)}

    df = run_query(SQL, params)
    if df.empty:
        st.info("No hay datos de ofertas registrados todavía.")
        return

    agg = (
        df.groupby(["nombre_negocio", "es_vendedor_verificado"], as_index=False)
        .agg(
            ofertas_recibidas=("ofertas_recibidas", "sum"),
            respondidas=("respondidas", "sum"),
            negociaciones_cerradas=("negociaciones_cerradas", "sum"),
            ventas_totales=("ventas_totales", "sum"),
        )
    )
    agg["indice_respuesta_pct"] = (agg["respondidas"] / agg["ofertas_recibidas"].replace(0, 1) * 100).round(2)
    agg["indice_cierre_pct"] = (agg["negociaciones_cerradas"] / agg["ofertas_recibidas"].replace(0, 1) * 100).round(2)

    indice_resp_prom = agg["indice_respuesta_pct"].mean()

    k1, k2 = st.columns([1, 2])
    with k1:
        kpi_card("IDX", "Índice de respuesta promedio", f"{indice_resp_prom:.1f}%")
    with k2:
        st.write("")
        decision_box(_decision_text(indice_resp_prom))

    top10 = agg.sort_values("ventas_totales", ascending=False).head(10)
    fig1 = px.bar(top10.sort_values("ventas_totales"), x="ventas_totales", y="nombre_negocio",
                  orientation="h", color_discrete_sequence=COLORWAY)
    fig1.update_layout(xaxis_title="Ventas totales", yaxis_title="")
    st.plotly_chart(plotly_layout(fig1, "Top 10 vendedores por ventas"), width='stretch')

    ver = agg.groupby("es_vendedor_verificado", as_index=False)["ventas_totales"].sum()
    ver["etiqueta"] = ver["es_vendedor_verificado"].map({True: "Verificado", False: "No verificado"})
    fig2 = px.bar(ver, x="etiqueta", y="ventas_totales", color="etiqueta", color_discrete_sequence=COLORWAY)
    fig2.update_layout(xaxis_title="", yaxis_title="Ventas", showlegend=False)
    st.plotly_chart(plotly_layout(fig2, "Ventas por verificación"), width='stretch')

    st.markdown("#### Desempeño por vendedor")
    tabla = agg.sort_values("indice_cierre_pct", ascending=False)[
        ["nombre_negocio", "ofertas_recibidas", "indice_respuesta_pct", "indice_cierre_pct",
         "negociaciones_cerradas", "ventas_totales"]
    ].rename(columns={
        "nombre_negocio": "Negocio",
        "ofertas_recibidas": "Ofertas recibidas",
        "indice_respuesta_pct": "Índice respuesta %",
        "indice_cierre_pct": "Índice cierre %",
        "negociaciones_cerradas": "Operaciones exitosas",
        "ventas_totales": "Ventas totales",
    })
    st.dataframe(tabla, width='stretch', hide_index=True)
