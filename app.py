import streamlit as st
from styles import inject_css
from db import test_connection
from sections import inicio, r1_conversion, r2_vendedores, r3_modalidad, r4_propension, r5_embudo, decisiones

st.set_page_config(
    page_title="Agrolink Business Intelligence",
    page_icon="assets/logo.png",
    layout="wide",
)

inject_css()

PAGINAS = {
    "Inicio": inicio,
    "Conversión (R1)": r1_conversion,
    "Vendedores (R2)": r2_vendedores,
    "Modalidad (R3)": r3_modalidad,
    "Propensión (R4)": r4_propension,
    "Embudo (R5)": r5_embudo,
    "Toma de decisiones": decisiones,
}

if "pagina_activa" not in st.session_state:
    st.session_state.pagina_activa = "Inicio"

with st.sidebar:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.image("assets/logo.png", width=55)
    with c2:
        st.markdown(
            "<div style='font-weight:800;font-size:13px;line-height:1.25;margin-top:6px;'>"
            "AGROLINK<br/><span style='font-weight:400;opacity:0.75;font-size:11px;'>Business Intelligence</span></div>",
            unsafe_allow_html=True,
        )
    st.markdown("<hr style='margin:14px 0;opacity:0.15;'>", unsafe_allow_html=True)

    for nombre in PAGINAS:
        es_activa = st.session_state.pagina_activa == nombre
        if st.button(nombre, key=f"nav_{nombre}",
                     type="primary" if es_activa else "secondary",
                     width='stretch'):
            st.session_state.pagina_activa = nombre
            st.rerun()

    st.markdown("<div style='height:40px;'></div>", unsafe_allow_html=True)

    if st.button("🔄 Actualizar datos ahora", key="btn_actualizar_datos", width='stretch'):
        st.cache_data.clear()
        st.toast("Datos actualizados desde la base de datos.", icon="✅")
        st.rerun()
    st.caption("Los datos también se refrescan solos cada 5 minutos.")

    with st.expander("Estado de conexión"):
        ok, msg = test_connection()
        if ok:
            st.success("Conectado a PostgreSQL")
        else:
            st.error(f"Sin conexión: {msg}")

    st.markdown(
        "<div style='opacity:0.55;font-size:11px;margin-top:10px;'>Grupo E8 · 2026</div>",
        unsafe_allow_html=True,
    )

modulo = PAGINAS[st.session_state.pagina_activa]
modulo.render()
