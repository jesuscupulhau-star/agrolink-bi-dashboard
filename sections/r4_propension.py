import streamlit as st
import plotly.express as px
from db import run_query
from styles import page_header, decision_box, kpi_card, plotly_layout, COLORWAY, DORADO, VERDE_ACENTO

SQL = """
SELECT
  m.usuario_sk,
  du.nombre_completo,
  m.nivel_pred,
  m.prob_alta,
  m.prob_media,
  m.prob_baja,
  m.algoritmo,
  m.fecha_ejecucion
FROM public.mineria_propension m
JOIN public.dim_usuario du ON du.usuario_sk = m.usuario_sk
WHERE m.fecha_ejecucion = (SELECT MAX(fecha_ejecucion) FROM public.mineria_propension)
ORDER BY m.prob_alta DESC;
"""


def _decision_text(n_alta: int) -> str:
    if n_alta == 0:
        return "No hay compradores de propensión Alta en la última corrida del modelo."
    return f"Contactar primero a los {n_alta} compradores de propensión Alta — son el segmento con mayor probabilidad de compra inmediata."


def render():
    page_header("R4 — ¿Qué compradores tienen más probabilidad de comprar?")
    st.caption("Resultado del modelo de minería de datos (CRISP-DM): clasificación con Random Forest entrenado en "
               "Orange Data Mining e integrado a PostgreSQL mediante un segundo proceso ETL en Pentaho.")

    df = run_query(SQL)
    if df.empty:
        st.info(
            "Todavía no hay resultados en `mineria_propension`. Corre el flujo de "
            "Orange (Random Forest) y el ETL 2 de Pentaho para generar la predicción."
        )
        return

    nivel_sel = st.selectbox("Filtrar por nivel de propensión", ["Todos", "Alta", "Media", "Baja"])
    df_vista = df if nivel_sel == "Todos" else df[df["nivel_pred"] == nivel_sel]

    conteo = df["nivel_pred"].value_counts().reindex(["Alta", "Media", "Baja"]).fillna(0).astype(int)
    n_alta, n_media, n_baja = int(conteo.get("Alta", 0)), int(conteo.get("Media", 0)), int(conteo.get("Baja", 0))

    k1, k2, k3 = st.columns(3)
    with k1:
        kpi_card("ALT", "Propensión Alta", f"{n_alta}")
    with k2:
        kpi_card("MED", "Propensión Media", f"{n_media}")
    with k3:
        kpi_card("BAJ", "Propensión Baja", f"{n_baja}")

    decision_box(_decision_text(n_alta))

    c1, c2 = st.columns([1, 1])
    conteo_df = conteo.reset_index()
    conteo_df.columns = ["nivel", "compradores"]
    fig1 = px.pie(conteo_df, names="nivel", values="compradores", hole=0.55,
                  category_orders={"nivel": ["Alta", "Media", "Baja"]},
                  color="nivel",
                  color_discrete_map={"Alta": VERDE_ACENTO, "Media": DORADO, "Baja": "#45584C"})
    c1.plotly_chart(plotly_layout(fig1, "Distribución de compradores por nivel"), width='stretch')

    fig2 = px.bar(conteo_df, x="compradores", y="nivel", orientation="h",
                  category_orders={"nivel": ["Alta", "Media", "Baja"]},
                  color="nivel",
                  color_discrete_map={"Alta": VERDE_ACENTO, "Media": DORADO, "Baja": "#45584C"})
    fig2.update_layout(showlegend=False, xaxis_title="Número de compradores", yaxis_title="")
    c2.plotly_chart(plotly_layout(fig2, "Comprador por nivel de propensión"), width='stretch')

    st.markdown(f"#### Detalle de compradores — {nivel_sel}")
    tabla = df_vista[
        ["nombre_completo", "nivel_pred", "prob_alta", "prob_media", "prob_baja", "fecha_ejecucion"]
    ].rename(columns={
        "nombre_completo": "Comprador",
        "nivel_pred": "Nivel",
        "prob_alta": "Prob. Alta",
        "prob_media": "Prob. Media",
        "prob_baja": "Prob. Baja",
        "fecha_ejecucion": "Fecha de corrida",
    })
    st.dataframe(tabla, width='stretch', hide_index=True)

    st.caption(
        f"Modelo: {df['algoritmo'].iloc[0]} · Última corrida: {df['fecha_ejecucion'].iloc[0]}"
    )
