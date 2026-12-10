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
  m.prob_baja
FROM public.mineria_propension m
JOIN public.dim_usuario du ON du.usuario_sk = m.usuario_sk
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

# --- Comparativo de los 3 modelos (tablas mineria_modelos y mineria_comparativo) ---
SQL_MODELOS = """
SELECT
  m.usuario_sk,
  du.nombre_completo,
  du.nombre_negocio,
  m.rf_nivel, m.tree_nivel, m.lr_nivel,
  m.rf_prob_alta, m.tree_prob_alta, m.lr_prob_alta
FROM public.mineria_modelos m
JOIN public.dim_usuario du ON du.usuario_sk = m.usuario_sk;
"""

SQL_COMPARATIVO = """
SELECT modelo, exactitud, f1, precision_, recall, auc, n_entrenamiento, n_prueba, fuente
FROM public.v_mineria_comparativo;
"""

NOMBRE_MODELO = {
    "Random Forest": "Random Forest",
    "Tree": "Árbol de decisión",
    "Logistic Regression": "Regresión logística",
}
MODELOS = [("rf", "Random Forest"), ("tree", "Árbol de decisión"), ("lr", "Regresión logística")]
NIVELES_ORDEN = ["Alta", "Media", "Baja", "Sin ofertas"]


def _bloque_modelos():
    """Comparativo de Random Forest, Árbol de decisión y Regresión logística, y consenso entre ellos.
    Si las tablas aún no existen o están vacías muestra un aviso y no interrumpe el resto de la sección."""
    st.markdown("<div style='height:24px;'></div>", unsafe_allow_html=True)
    st.markdown("#### Comparativo de 3 modelos y consenso")
    try:
        mod = run_query(SQL_MODELOS)
        comp = run_query(SQL_COMPARATIVO)
    except Exception:
        st.info(
            "Todavía no existen la tabla mineria_modelos ni la vista v_mineria_comparativo. "
            "Corre 01_crear_tablas_modelos.sql en agroabi y carga propension_modelos.csv con el ETL 2."
        )
        return
    if mod.empty:
        st.info(
            "Las tablas del comparativo existen pero están vacías. Exporta propension_modelos.csv desde Orange "
            "(Save Data de 3 modelos) y corre el ETL 2."
        )
        return

    for c in ["rf_prob_alta", "tree_prob_alta", "lr_prob_alta"]:
        mod[c] = pd.to_numeric(mod[c], errors="coerce")
    niveles = mod[["rf_nivel", "tree_nivel", "lr_nivel"]]
    mod["votos_alta"] = (niveles == "Alta").sum(axis=1)
    mod["prob_alta_media"] = mod[["rf_prob_alta", "tree_prob_alta", "lr_prob_alta"]].mean(axis=1)
    coinciden = int((niveles.nunique(axis=1) == 1).sum())
    n_total = len(mod)
    n3 = int((mod["votos_alta"] == 3).sum())
    n2 = int((mod["votos_alta"] == 2).sum())
    n1 = int((mod["votos_alta"] == 1).sum())
    ticket = float(run_query(SQL_TICKET).iloc[0]["ticket_promedio"])

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("3/3", "Alta en los 3 modelos", f"{n3}")
    with k2:
        kpi_card("2/3", "Alta en 2 de 3 modelos", f"{n2}")
    with k3:
        kpi_card("ACU", "Coinciden los 3 modelos", f"{coinciden / n_total * 100:.1f}%" if n_total else "0%")
    with k4:
        mejor = "—"
        if not comp.empty:
            comp["f1"] = pd.to_numeric(comp["f1"], errors="coerce")
            fila = comp.sort_values("f1", ascending=False).iloc[0]
            mejor = NOMBRE_MODELO.get(fila["modelo"], fila["modelo"])
        kpi_card("F1", "Mejor modelo por F1", mejor)

    if n3 == 0 and n2 == 0:
        decision_box("Ningún comprador sale como Alta en 2 o más modelos; no hay prioridad comercial respaldada por consenso.")
    else:
        partes = []
        if n2:
            partes.append(f"revisar caso por caso a los {n2} con mayoría 2 de 3")
        if n1:
            partes.append(f"no priorizar a los {n1} que solo un modelo marca como Alta")
        resto = (" Además, " + " y ".join(partes) + ".") if partes else ""
        if n3:
            base = (f"Contactar primero a los {n3} compradores que los 3 modelos clasifican como Alta "
                    f"(ingreso potencial estimado ${n3 * ticket:,.0f} con ticket promedio de ${ticket:,.0f}).")
        else:
            base = "Ningún comprador es Alta en los 3 modelos a la vez."
        decision_box(base + resto)

    st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("##### Métricas por modelo")
        if comp.empty:
            st.caption("Aún no se cargan métricas (mineria_comparativo vacía).")
        else:
            met = comp.copy()
            met["Modelo"] = met["modelo"].map(lambda m: NOMBRE_MODELO.get(m, m))
            metricas = ["exactitud", "f1", "precision_", "recall"]
            if pd.to_numeric(met["auc"], errors="coerce").notna().any():
                metricas.append("auc")
            largo = met.melt(id_vars="Modelo", value_vars=metricas, var_name="Métrica", value_name="Valor")
            largo["Valor"] = pd.to_numeric(largo["Valor"], errors="coerce")
            largo["Métrica"] = largo["Métrica"].replace(
                {"exactitud": "Exactitud", "f1": "F1", "precision_": "Precisión", "recall": "Recall", "auc": "AUC"})
            fig = px.bar(largo, x="Modelo", y="Valor", color="Métrica", barmode="group", range_y=[0, 1])
            fig.update_layout(yaxis_title="Valor (0 a 1)", xaxis_title=None)
            st.plotly_chart(plotly_layout(fig), width='stretch')
    with g2:
        st.markdown("##### Nivel predicho por modelo")
        filas = []
        for pref, nombre in MODELOS:
            cuenta = mod[f"{pref}_nivel"].value_counts()
            for nivel in NIVELES_ORDEN:
                filas.append({"Modelo": nombre, "Nivel": nivel, "Compradores": int(cuenta.get(nivel, 0))})
        fig2 = px.bar(pd.DataFrame(filas), x="Modelo", y="Compradores", color="Nivel", barmode="stack",
                      category_orders={"Nivel": NIVELES_ORDEN})
        fig2.update_layout(xaxis_title=None)
        st.plotly_chart(plotly_layout(fig2), width='stretch')

    candidatos = mod[mod["votos_alta"] >= 2].sort_values(["votos_alta", "prob_alta_media"], ascending=False)
    st.markdown(f"##### Compradores con Alta en 2 o más modelos ({len(candidatos)})")
    if candidatos.empty:
        st.caption("Ningún comprador cumple.")
    else:
        tabla = candidatos[["nombre_completo", "nombre_negocio", "rf_nivel", "tree_nivel", "lr_nivel", "votos_alta", "prob_alta_media"]].copy()
        for c in ["rf_nivel", "tree_nivel", "lr_nivel"]:
            tabla[c] = tabla[c].apply(pill)
        tabla["votos_alta"] = tabla["votos_alta"].astype(int).astype(str) + " de 3"
        tabla["prob_alta_media"] = (tabla["prob_alta_media"] * 100).round(1).astype(str) + "%"
        tabla = tabla.rename(columns={
            "nombre_completo": "Comprador", "nombre_negocio": "Negocio", "rf_nivel": "Random Forest",
            "tree_nivel": "Árbol", "lr_nivel": "Reg. logística", "votos_alta": "Votos Alta", "prob_alta_media": "Prob. Alta media",
        })
        st.markdown(tabla.to_html(escape=False, index=False, classes="tabla-decisiones"), unsafe_allow_html=True)

    fuente = ""
    if not comp.empty and "fuente" in comp.columns and comp["fuente"].notna().any():
        fuente = f" Métricas: {comp['fuente'].dropna().iloc[0]}."
    n_ev = ""
    if not comp.empty and comp["n_prueba"].notna().any():
        n_pr = int(pd.to_numeric(comp["n_prueba"]).iloc[0])
        n_en = pd.to_numeric(comp["n_entrenamiento"], errors="coerce").iloc[0] if "n_entrenamiento" in comp.columns else float("nan")
        if pd.notna(n_en):
            n_ev = (f" Modelos entrenados con {int(n_en)} compradores y evaluados con {n_pr} de prueba que no vieron al entrenar; "
                    "con una prueba tan pequeña las diferencias entre modelos son orientativas.")
        else:
            n_ev = (f" Se evalúan sobre {n_pr} compradores sin separar datos de prueba, "
                    "así que sirven para comparar modelos entre sí, no como estimación del desempeño futuro.")
    igual = ""
    if n_total and coinciden == n_total:
        igual = (" Los 3 modelos predicen lo mismo para todos los compradores: las variables disponibles no permiten "
                 "que un algoritmo supere a otro con estos datos.")
    st.caption("El consenso reduce el riesgo de decidir con un solo modelo." + igual + fuente + n_ev)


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
        _bloque_modelos()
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
        f"Modelo: Random Forest (Orange Data Mining) · "
        f"Ticket promedio histórico: ${ticket_promedio:,.0f}"
    )

    _bloque_modelos()
