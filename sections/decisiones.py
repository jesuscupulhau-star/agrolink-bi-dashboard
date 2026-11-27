import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from db import run_query
from styles import (
    page_header, decision_box, kpi_card, plotly_layout, pill, plan_card,
    VERDE_ACENTO, DORADO, TEXTO_MUTED,
)

SQL_MINERIA = """
SELECT
  m.usuario_sk,
  du.nombre_completo,
  du.nombre_negocio,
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

SQL_TICKET = """
SELECT COALESCE(AVG(monto), 0) AS ticket_promedio
FROM public.hecho_operaciones
WHERE es_exitosa;
"""

PLAN_ACCION = [
    ("Alta", VERDE_ACENTO,
     "Contacto directo e inmediato por el equipo comercial.",
     "Canal: llamada o mensaje directo del vendedor, dentro de las 24 horas."),
    ("Media", DORADO,
     "Campaña de nutrición con ofertas personalizadas y seguimiento.",
     "Canal: correo o notificaciones in-app, seguimiento semanal."),
    ("Baja", "#D98888",
     "Mantener en campañas generales de re-activación, sin prioridad comercial.",
     "Canal: boletín general, baja frecuencia."),
]


def render():
    page_header("Toma de decisiones — Minería de propensión")
    st.caption(
        "Fase de evaluación y despliegue del CRISP-DM: convierte el resultado del modelo Random Forest "
        "(entrenado en Orange Data Mining y cargado a PostgreSQL mediante el segundo proceso ETL en Pentaho, "
        "tabla mineria_propension) en acciones comerciales concretas y medibles."
    )

    df = run_query(SQL_MINERIA)
    if df.empty:
        st.info(
            "Todavía no hay resultados en mineria_propension. Corre el flujo de Orange (Random Forest) "
            "y el ETL 2 de Pentaho para generar la predicción antes de tomar decisiones sobre ella."
        )
        return

    ticket_promedio = float(run_query(SQL_TICKET).iloc[0]["ticket_promedio"])

    st.markdown("#### Simulador de umbral de contacto")
    st.caption(
        "Ajusta el umbral mínimo de probabilidad de compra (prob_alta) para decidir a cuántos "
        "compradores se les da seguimiento comercial prioritario."
    )
    umbral = st.slider("Umbral mínimo de probabilidad de compra (%)", min_value=0, max_value=100, value=60, step=5)

    df["prob_alta_pct"] = df["prob_alta"] * 100
    prioritarios = df[df["prob_alta_pct"] >= umbral].copy()
    n_prioritarios = len(prioritarios)
    n_total = len(df)
    cobertura = (n_prioritarios / n_total * 100) if n_total else 0.0
    ingreso_potencial = n_prioritarios * ticket_promedio

    k1, k2, k3 = st.columns(3)
    with k1:
        kpi_card("PRI", "Compradores prioritarios", f"{n_prioritarios}")
    with k2:
        kpi_card("COB", "Cobertura sobre el total", f"{cobertura:.1f}%")
    with k3:
        kpi_card("ING", "Ingreso potencial estimado", f"${ingreso_potencial:,.0f}")

    if n_prioritarios == 0:
        texto = f"Ningún comprador supera el {umbral}% de probabilidad; baja el umbral o revisa la última corrida del modelo."
    else:
        texto = (
            f"Dar seguimiento comercial inmediato a los {n_prioritarios} compradores con probabilidad de compra "
            f"igual o mayor a {umbral}% — representan un ingreso potencial estimado de ${ingreso_potencial:,.0f}, "
            f"usando el ticket promedio histórico de ${ticket_promedio:,.0f}."
        )
    decision_box(texto)

    st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
    st.markdown("#### Plan de acción por segmento")
    c1, c2, c3 = st.columns(3)
    for col, (nivel, color, accion, canal) in zip([c1, c2, c3], PLAN_ACCION):
        with col:
            plan_card(nivel, color, accion, canal)

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)
    st.markdown("#### Sensibilidad del umbral")
    st.caption("Cuántos compradores quedarían priorizados según el umbral elegido, de 0% a 100%.")
    umbrales = np.arange(0, 101, 10)
    conteos = [int((df["prob_alta_pct"] >= u).sum()) for u in umbrales]
    sens_df = pd.DataFrame({"umbral": umbrales, "compradores": conteos})
    fig = px.area(sens_df, x="umbral", y="compradores")
    fig.update_traces(line_color=DORADO, fillcolor="rgba(201,166,107,0.18)")
    fig.add_vline(x=umbral, line_dash="dash", line_color=VERDE_ACENTO)
    fig.update_layout(xaxis_title="Umbral de probabilidad (%)", yaxis_title="Compradores priorizados")
    st.plotly_chart(plotly_layout(fig), width='stretch')

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    st.markdown(f"#### Compradores a contactar primero ({n_prioritarios})")
    if n_prioritarios == 0:
        st.caption("Ningún comprador cumple el umbral actual.")
    else:
        tabla = prioritarios[
            ["nombre_completo", "nombre_negocio", "nivel_pred", "prob_alta", "prob_media", "prob_baja"]
        ].rename(columns={
            "nombre_completo": "Comprador",
            "nombre_negocio": "Negocio",
            "nivel_pred": "Nivel",
            "prob_alta": "Prob. Alta",
            "prob_media": "Prob. Media",
            "prob_baja": "Prob. Baja",
        })
        tabla["Nivel"] = tabla["Nivel"].apply(pill)
        st.markdown(
            tabla.to_html(escape=False, index=False, classes="tabla-decisiones"),
            unsafe_allow_html=True,
        )

    st.caption(
        f"Modelo: {df['algoritmo'].iloc[0]} · Última corrida: {df['fecha_ejecucion'].iloc[0]} · "
        f"Ticket promedio histórico: ${ticket_promedio:,.0f}"
    )
