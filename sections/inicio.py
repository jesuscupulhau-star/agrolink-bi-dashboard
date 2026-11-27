import streamlit as st
from db import run_query
from styles import kpi_card

SQL_KPIS = """
SELECT
  (SELECT COUNT(*) FROM public.dim_usuario) AS total_usuarios,
  (SELECT COUNT(*) FROM public.hecho_publicaciones WHERE COALESCE(eliminada,false)=false) AS total_publicaciones,
  (SELECT COALESCE(SUM(monto),0) FROM public.hecho_operaciones WHERE es_exitosa) AS ventas_totales,
  (SELECT COALESCE(AVG(monto),0) FROM public.hecho_operaciones WHERE es_exitosa) AS ticket_promedio;
"""


def render():
    st.markdown(
        """
        <div class="hero">
            <h1>Bienvenido a AGROLINK</h1>
            <p>Analiza. Decide. Crece. — Tablero de inteligencia de negocio del mercado digital agropecuario.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        kpis = run_query(SQL_KPIS).iloc[0]
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            kpi_card("USR", "Usuarios registrados", f"{int(kpis['total_usuarios']):,}")
        with c2:
            kpi_card("PUB", "Publicaciones activas", f"{int(kpis['total_publicaciones']):,}")
        with c3:
            kpi_card("VTA", "Ventas totales", f"${kpis['ventas_totales']:,.0f}")
        with c4:
            kpi_card("TKT", "Ticket promedio", f"${kpis['ticket_promedio']:,.0f}")
    except Exception:
        st.info("Conecta tu base de datos (ver 'Estado de conexión' en el menú) para ver los indicadores en vivo.")

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    st.markdown("#### Requerimientos del tablero")

    cards = [
        ("R1 · Conversión", "¿Qué tanto convierten nuestras publicaciones en ventas?",
         "Tasa de conversión por trimestre, categoría y región."),
        ("R2 · Vendedores", "¿Qué vendedores responden y cierran más ofertas?",
         "Top 10 vendedores, índice de respuesta, cierre y ventas totales."),
        ("R3 · Modalidad", "¿Cuándo y cómo se vende más caro?",
         "Ticket por modalidad (Pieza vs Lote), semana vs fin de semana y temporada."),
        ("R4 · Propensión (Minería de datos)", "¿Qué compradores tienen más probabilidad de comprar?",
         "Segmentación de compradores por nivel de propensión (Alta, Media, Baja), calculada con un modelo "
         "Random Forest entrenado en Orange Data Mining e integrado a PostgreSQL mediante un segundo proceso ETL."),
        ("R5 · Embudo", "¿Cuántas publicaciones llegan a venderse?",
         "Embudo de conversión: publicaciones → favoritos → conversaciones → ofertas → ventas."),
    ]

    cols = st.columns(len(cards))
    for col, (titulo, pregunta, desc) in zip(cols, cards):
        with col:
            st.markdown(
                f"""
                <div class="req-card">
                    <div class="tag">{titulo}</div>
                    <div class="q">{pregunta}</div>
                    <div class="d">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)
    st.caption(
        "Fuente de datos: PostgreSQL (agroabi) · Modelo dimensional en copo de nieve · "
        "ETL en Pentaho PDI 9.4 · Modelo de propensión en Orange Data Mining (Random Forest) · "
        "Grupo E8 - 2026"
    )
