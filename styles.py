"""Identidad visual Agrolink BI - adaptada al diseno de la app AgroLink.

Paleta, tipografia (Cinzel / Cormorant SC para titulos, Plus Jakarta Sans para texto),
tarjetas redondeadas y boton activo crema, igual que la aplicacion.
Los nombres de constantes y funciones se mantienen igual para no tocar las secciones.
"""

# --- paleta AgroLink ---------------------------------------------------------
BG_MAIN = "#131A17"          # fondo de la app
BG_CARD = "#1F2823"          # tarjetas
BG_CARD_SOFT = "#2A3A32"     # tarjetas secundarias / hover
BG_SIDEBAR = "#0F1512"
BORDE = "#34443B"

VERDE_ACENTO = "#5E8C6A"     # salvia (barras, iconos)
VERDE_CLARO = "#A9D2B3"      # lineas / highlights claros
DORADO = "#B5A05A"           # ocre claro (acento, antes dorado)
DORADO_SUAVE = "#D9C98A"

CREMA = "#E8E4D6"            # texto principal y boton activo
BANNER = "#DCE3CD"           # banner claro (como "Conviertete en vendedor")
TEXTO_CLARO = CREMA
TEXTO_MUTED = "#9FA89F"
ROJO = "#C97B6A"

# paleta para graficas Plotly
COLORWAY = [VERDE_ACENTO, DORADO, CREMA, VERDE_CLARO, ROJO]

FUENTE_TITULO = "'Cinzel', 'Cormorant SC', Cambria, Georgia, serif"
FUENTE_SC = "'Cormorant SC', 'Cinzel', Cambria, Georgia, serif"
FUENTE_TEXTO = "'Plus Jakarta Sans', 'Segoe UI', Calibri, Arial, sans-serif"


def plotly_layout(fig, title=None):
    """Aplica el tema AgroLink a cualquier figura de Plotly."""
    fig.update_layout(
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        font=dict(color=TEXTO_CLARO, family="Plus Jakarta Sans, Segoe UI, Arial, sans-serif", size=12),
        title=dict(text=title, font=dict(color=TEXTO_CLARO, size=15, family="Cinzel, Cambria, serif")) if title else None,
        margin=dict(l=14, r=14, t=44 if title else 14, b=14),
        legend=dict(font=dict(color=TEXTO_CLARO)),
        colorway=COLORWAY,
    )
    fig.update_xaxes(showgrid=True, gridcolor=BORDE, zerolinecolor=BORDE, color=TEXTO_MUTED)
    fig.update_yaxes(showgrid=True, gridcolor=BORDE, zerolinecolor=BORDE, color=TEXTO_MUTED)
    return fig


def inject_css():
    import streamlit as st
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Cormorant+SC:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        /* tipografia solo en texto, nunca en elementos de iconos */
        .stApp {{ font-family: {FUENTE_TEXTO}; }}
        .stApp [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stMarkdownContainer"] li,
        .stApp label p, .stApp button p,
        .stApp input, .stApp textarea,
        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricLabel"] p {{
            font-family: {FUENTE_TEXTO};
        }}
        /* los iconos de Streamlit usan su propia fuente: se la devolvemos */
        .stApp [data-testid="stIconMaterial"],
        .stApp [data-testid="stSidebarCollapseButton"] span,
        .stApp [data-testid="stSidebarCollapsedControl"] span,
        .stApp [data-testid="collapsedControl"] span,
        .stApp [data-testid="stExpanderToggleIcon"],
        .stApp .material-icons, .stApp [class*="material-symbols"] {{
            font-family: "Material Symbols Rounded", "Material Icons" !important;
            font-weight: normal !important;
            font-style: normal !important;
            text-transform: none !important;
            letter-spacing: normal !important;
            font-feature-settings: "liga" !important;
        }}
        /* sin boton de pantalla completa sobre el logo */
        section[data-testid="stSidebar"] button[title="View fullscreen"],
        section[data-testid="stSidebar"] [data-testid="StyledFullScreenButton"] {{ display: none !important; }}
        .stApp {{ background-color: {BG_MAIN}; color: {CREMA}; }}
        header[data-testid="stHeader"] {{ background: transparent; }}
        .block-container {{ padding-top: 2.2rem; }}

        h1, h2, h3, h4,
        .stApp h1, .stApp h2, .stApp h3 {{
            font-family: {FUENTE_TITULO} !important;
            font-weight: 700 !important;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: {CREMA};
        }}
        h3 {{ font-size: 1.15rem !important; }}

        /* ---------- sidebar ---------- */
        section[data-testid="stSidebar"] {{
            background-color: {BG_SIDEBAR};
            border-right: 1px solid {BORDE};
        }}
        section[data-testid="stSidebar"] .stButton button {{
            border: 1px solid transparent;
            border-radius: 14px;
            width: 100%;
            text-align: left;
            justify-content: flex-start;
            padding: 0.62rem 1rem;
            margin-bottom: 4px;
            font-weight: 600;
            font-size: 14px;
            transition: background-color .15s ease, color .15s ease;
        }}
        section[data-testid="stSidebar"] button[kind="secondary"] {{
            background-color: transparent;
            color: {TEXTO_MUTED};
        }}
        section[data-testid="stSidebar"] button[kind="secondary"]:hover {{
            background-color: {BG_CARD_SOFT};
            color: {CREMA};
            border: 1px solid {BORDE};
        }}
        section[data-testid="stSidebar"] button[kind="primary"] {{
            background-color: {CREMA};
            color: {BG_MAIN};
            box-shadow: 0 6px 18px rgba(0,0,0,.35);
        }}
        section[data-testid="stSidebar"] button[kind="primary"]:hover {{
            background-color: #F3F0E4;
            color: {BG_MAIN};
            border: 1px solid {CREMA};
        }}
        section[data-testid="stSidebar"] .stButton button > div {{ justify-content: flex-start; text-align: left; width: 100%; }}
        section[data-testid="stSidebar"] .stButton button p {{ text-align: left; }}
        .brand-title {{
            font-family: {FUENTE_TITULO};
            font-weight: 700;
            letter-spacing: 0.14em;
            color: {CREMA};
            font-size: 15px;
            line-height: 1.2;
        }}
        .brand-sub {{
            font-family: {FUENTE_SC};
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: {TEXTO_MUTED};
            font-size: 11px;
            font-weight: 500;
        }}

        /* ---------- encabezados ---------- */
        .hero {{
            background: radial-gradient(circle at 12% 0%, {BG_CARD_SOFT} 0%, {BG_CARD} 55%, {BG_MAIN} 120%);
            border: 1px solid {BORDE};
            border-radius: 22px;
            padding: 30px 34px;
            margin-bottom: 24px;
            box-shadow: 0 18px 40px rgba(0,0,0,.28);
        }}
        .hero h1 {{
            color: {CREMA};
            font-size: 30px;
            margin: 0;
        }}
        .hero h1::after {{
            content: "";
            display: block;
            width: 120px;
            height: 1px;
            background: linear-gradient(90deg, {VERDE_ACENTO}, transparent);
            margin-top: 12px;
        }}
        .hero p {{
            color: {VERDE_CLARO};
            font-size: 15px;
            margin-top: 10px;
        }}

        .page-header {{
            font-family: {FUENTE_TITULO};
            color: {CREMA};
            font-size: 22px;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            padding-bottom: 12px;
            margin-bottom: 20px;
            border-bottom: 1px solid {BORDE};
            position: relative;
        }}
        .page-header::after {{
            content: "";
            position: absolute;
            left: 0; bottom: -2px;
            width: 70px; height: 3px;
            border-radius: 2px;
            background: {VERDE_ACENTO};
        }}

        /* ---------- tarjetas ---------- */
        .kpi-card {{
            background-color: {BG_CARD};
            border: 1px solid {BORDE};
            border-radius: 20px;
            padding: 18px 20px;
            height: 100%;
            box-shadow: 0 10px 26px rgba(0,0,0,.22);
            transition: transform .15s ease, border-color .15s ease;
        }}
        .kpi-card:hover {{ transform: translateY(-2px); border-color: {VERDE_ACENTO}; }}
        .kpi-icon {{
            display:inline-flex; align-items:center; justify-content:center;
            width: 40px; height: 40px; border-radius: 50%;
            background-color: {BG_CARD_SOFT};
            border: 1px solid {BORDE};
            color: {VERDE_CLARO};
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 0.4px;
            margin-bottom: 12px;
        }}
        .kpi-label {{
            font-family: {FUENTE_SC};
            color: {TEXTO_MUTED};
            font-size: 14px;
            font-weight: 600;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }}
        .kpi-value {{ color: {CREMA}; font-size: 28px; font-weight: 800; margin-top: 2px; }}
        .kpi-delta {{ font-size: 12.5px; font-weight: 700; margin-top: 4px; }}
        .kpi-delta.up {{ color: {VERDE_CLARO}; }}
        .kpi-delta.down {{ color: {ROJO}; }}

        .decision-box {{
            background-color: {BANNER};
            color: {BG_CARD};
            font-weight: 700;
            font-size: 14.5px;
            padding: 16px 20px;
            border-radius: 18px;
            border-left: 6px solid {VERDE_ACENTO};
            margin: 14px 0 22px 0;
        }}

        .req-card {{
            background-color: {BG_CARD};
            border: 1px solid {BORDE};
            border-radius: 20px;
            padding: 20px;
            min-height: 215px;
        }}
        .req-card .tag {{ font-family: {FUENTE_TITULO}; color: {DORADO}; font-weight: 700; font-size: 14px; letter-spacing: .12em; margin-bottom: 8px;}}
        .req-card .q {{ color: {CREMA}; font-weight: 700; font-size: 13px; margin-bottom: 8px;}}
        .req-card .d {{ color: {TEXTO_MUTED}; font-size: 12.5px; }}

        .plan-card {{
            background-color: {BG_CARD};
            border: 1px solid {BORDE};
            border-top: 4px solid var(--plan-color, {DORADO});
            border-radius: 18px;
            padding: 18px 20px;
            height: 100%;
        }}
        .plan-card .nivel {{ font-family: {FUENTE_SC}; font-weight: 700; font-size: 16px; letter-spacing: .1em; text-transform: uppercase; margin-bottom: 6px; }}
        .plan-card .accion {{ color: {CREMA}; font-weight: 700; font-size: 13px; margin-bottom: 6px; }}
        .plan-card .canal {{ color: {TEXTO_MUTED}; font-size: 12px; }}

        .pill {{
            display:inline-block; padding: 3px 12px; border-radius: 999px;
            font-size: 11.5px; font-weight: 800; letter-spacing: 0.3px;
        }}
        .pill-alta {{ background-color: rgba(94,140,106,0.25); color: {VERDE_CLARO}; }}
        .pill-media {{ background-color: rgba(181,160,90,0.22); color: {DORADO_SUAVE}; }}
        .pill-baja {{ background-color: rgba(201,123,106,0.20); color: {ROJO}; }}

        div[data-testid="stMetric"] {{
            background-color: {BG_CARD};
            border: 1px solid {BORDE};
            border-radius: 18px;
            padding: 14px 18px;
        }}

        /* ---------- widgets de Streamlit ---------- */
        div[data-baseweb="select"] > div, div[data-baseweb="input"] > div,
        .stTextInput input, .stNumberInput input, .stDateInput input {{
            background-color: {BG_CARD} !important;
            border: 1px solid {BORDE} !important;
            border-radius: 14px !important;
            color: {CREMA} !important;
        }}
        .stTabs [data-baseweb="tab-list"] {{ gap: 6px; border-bottom: 1px solid {BORDE}; }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 12px 12px 0 0;
            color: {TEXTO_MUTED};
            font-weight: 600;
        }}
        .stTabs [aria-selected="true"] {{ color: {CREMA}; }}
        .stTabs [data-baseweb="tab-highlight"] {{ background-color: {VERDE_ACENTO}; }}
        div[data-testid="stExpander"] {{
            background-color: {BG_CARD};
            border: 1px solid {BORDE};
            border-radius: 16px;
        }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid {BORDE};
            border-radius: 16px;
            overflow: hidden;
        }}
        div[data-testid="stPlotlyChart"] {{
            border: 1px solid {BORDE};
            border-radius: 20px;
            overflow: hidden;
            box-shadow: 0 10px 26px rgba(0,0,0,.22);
        }}
        .stButton button {{ border-radius: 14px; font-weight: 600; }}
        hr {{ border-color: {BORDE}; }}

        table.tabla-decisiones {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            color: {CREMA};
            margin-bottom: 10px;
        }}
        table.tabla-decisiones th {{
            text-align: left;
            font-family: {FUENTE_SC};
            color: {TEXTO_MUTED};
            font-size: 13px;
            font-weight: 600;
            letter-spacing: .12em;
            text-transform: uppercase;
            border-bottom: 1px solid {BORDE};
            padding: 8px 10px;
        }}
        table.tabla-decisiones td {{
            padding: 9px 10px;
            border-bottom: 1px solid {BORDE};
        }}
        table.tabla-decisiones tr:hover td {{ background-color: {BG_CARD_SOFT}; }}

        ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
        ::-webkit-scrollbar-thumb {{ background: {BORDE}; border-radius: 8px; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(titulo: str):
    import streamlit as st
    st.markdown(f'<div class="page-header">{titulo}</div>', unsafe_allow_html=True)


def decision_box(texto: str):
    import streamlit as st
    st.markdown(f'<div class="decision-box">Decisión recomendada: {texto}</div>', unsafe_allow_html=True)


def kpi_card(icon: str, label: str, value: str, delta: str | None = None, delta_up: bool = True):
    import streamlit as st
    delta_html = ""
    if delta is not None:
        cls = "up" if delta_up else "down"
        arrow = "+" if delta_up else "-"
        delta_html = f'<div class="kpi-delta {cls}">{arrow} {delta}</div>'
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-icon">{icon}</div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def pill(nivel: str) -> str:
    """Devuelve un span HTML con la etiqueta de nivel (Alta/Media/Baja) coloreada."""
    clase = {"Alta": "pill-alta", "Media": "pill-media", "Baja": "pill-baja"}.get(nivel, "pill-media")
    return f'<span class="pill {clase}">{nivel}</span>'


def plan_card(nivel: str, color: str, accion: str, canal: str):
    import streamlit as st
    st.markdown(
        f"""
        <div class="plan-card" style="--plan-color:{color};">
            <div class="nivel" style="color:{color};">Propensión {nivel}</div>
            <div class="accion">{accion}</div>
            <div class="canal">{canal}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
