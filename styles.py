"""Identidad visual Agrolink BI - tema oscuro."""

BG_MAIN = "#0E1512"
BG_CARD = "#162019"
BG_CARD_SOFT = "#1B2820"
BG_SIDEBAR = "#0A0F0C"
BORDE = "#243229"

VERDE_ACENTO = "#5F9470"      # verde principal (barras, iconos)
VERDE_CLARO = "#A9D2B3"       # lineas / highlights claros
DORADO = "#C9A66B"            # acento dorado (activo, decision)
DORADO_SUAVE = "#E3C98E"

TEXTO_CLARO = "#F2F0EB"
TEXTO_MUTED = "#8FA293"

# paleta para graficas Plotly
COLORWAY = [VERDE_ACENTO, DORADO, VERDE_CLARO, DORADO_SUAVE, "#7FB08A"]


def plotly_layout(fig, title=None):
    """Aplica el tema oscuro de Agrolink a cualquier figura de Plotly."""
    fig.update_layout(
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        font=dict(color=TEXTO_CLARO, family="Arial, sans-serif", size=12),
        title=dict(text=title, font=dict(color=TEXTO_CLARO, size=14)) if title else None,
        margin=dict(l=10, r=10, t=40 if title else 10, b=10),
        legend=dict(font=dict(color=TEXTO_CLARO)),
    )
    fig.update_xaxes(showgrid=True, gridcolor=BORDE, zerolinecolor=BORDE, color=TEXTO_MUTED)
    fig.update_yaxes(showgrid=True, gridcolor=BORDE, zerolinecolor=BORDE, color=TEXTO_MUTED)
    return fig


def inject_css():
    import streamlit as st
    st.markdown(
        f"""
        <style>
        .stApp {{ background-color: {BG_MAIN}; }}

        section[data-testid="stSidebar"] {{
            background-color: {BG_SIDEBAR};
            border-right: 1px solid {BORDE};
        }}
        section[data-testid="stSidebar"] .stButton button {{
            border: none;
            border-radius: 10px;
            width: 100%;
            text-align: left;
            justify-content: flex-start;
            padding: 0.6rem 1rem;
            margin-bottom: 4px;
            font-weight: 600;
            font-size: 14px;
        }}
        section[data-testid="stSidebar"] button[kind="secondary"] {{
            background-color: transparent;
            color: {TEXTO_MUTED};
        }}
        section[data-testid="stSidebar"] button[kind="secondary"]:hover {{
            background-color: {BG_CARD_SOFT};
            color: {TEXTO_CLARO};
            border: none;
        }}
        section[data-testid="stSidebar"] button[kind="primary"] {{
            background-color: {DORADO};
            color: #1A1A1A;
        }}
        section[data-testid="stSidebar"] button[kind="primary"]:hover {{
            background-color: {DORADO_SUAVE};
            color: #1A1A1A;
        }}

        .hero {{
            background: linear-gradient(135deg, {BG_CARD} 0%, {BG_MAIN} 100%);
            border: 1px solid {BORDE};
            border-radius: 14px;
            padding: 26px 30px;
            margin-bottom: 22px;
        }}
        .hero h1 {{
            color: {TEXTO_CLARO};
            font-size: 28px;
            margin: 0;
        }}
        .hero p {{
            color: {VERDE_CLARO};
            font-size: 15px;
            margin-top: 6px;
        }}

        .page-header {{
            color: {TEXTO_CLARO};
            font-size: 21px;
            font-weight: 700;
            padding-bottom: 10px;
            margin-bottom: 18px;
            border-bottom: 1px solid {BORDE};
        }}

        .kpi-card {{
            background-color: {BG_CARD};
            border: 1px solid {BORDE};
            border-radius: 14px;
            padding: 16px 18px;
            height: 100%;
        }}
        .kpi-icon {{
            display:inline-flex; align-items:center; justify-content:center;
            width: 38px; height: 38px; border-radius: 50%;
            background-color: {BG_CARD_SOFT};
            color: {DORADO};
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 0.4px;
            margin-bottom: 10px;
        }}
        .kpi-label {{ color: {TEXTO_MUTED}; font-size: 13px; font-weight: 600; }}
        .kpi-value {{ color: {TEXTO_CLARO}; font-size: 26px; font-weight: 800; margin-top: 2px;}}
        .kpi-delta {{ font-size: 12.5px; font-weight: 700; margin-top: 4px; }}
        .kpi-delta.up {{ color: {VERDE_CLARO}; }}
        .kpi-delta.down {{ color: #D98888; }}

        .decision-box {{
            background-color: {BG_CARD_SOFT};
            border-left: 5px solid {DORADO};
            color: {DORADO_SUAVE};
            font-weight: 700;
            font-size: 14.5px;
            padding: 14px 18px;
            border-radius: 8px;
            margin: 14px 0 22px 0;
        }}

        .req-card {{
            background-color: {BG_CARD};
            border: 1px solid {BORDE};
            border-radius: 14px;
            padding: 18px;
            min-height: 215px;
        }}
        .req-card .tag {{ color: {DORADO}; font-weight: 800; font-size: 14px; margin-bottom: 8px;}}
        .req-card .q {{ color: {TEXTO_CLARO}; font-weight: 700; font-size: 13px; margin-bottom: 8px;}}
        .req-card .d {{ color: {TEXTO_MUTED}; font-size: 12.5px; }}

        .plan-card {{
            background-color: {BG_CARD};
            border: 1px solid {BORDE};
            border-top: 4px solid var(--plan-color, {DORADO});
            border-radius: 12px;
            padding: 16px 18px;
            height: 100%;
        }}
        .plan-card .nivel {{ font-weight: 800; font-size: 14px; margin-bottom: 6px; }}
        .plan-card .accion {{ color: {TEXTO_CLARO}; font-weight: 700; font-size: 13px; margin-bottom: 6px; }}
        .plan-card .canal {{ color: {TEXTO_MUTED}; font-size: 12px; }}

        .pill {{
            display:inline-block; padding: 2px 10px; border-radius: 999px;
            font-size: 11.5px; font-weight: 800; letter-spacing: 0.3px;
        }}
        .pill-alta {{ background-color: rgba(95,148,112,0.22); color: {VERDE_CLARO}; }}
        .pill-media {{ background-color: rgba(201,166,107,0.22); color: {DORADO_SUAVE}; }}
        .pill-baja {{ background-color: rgba(217,136,136,0.18); color: #D98888; }}

        div[data-testid="stMetric"] {{ background-color: {BG_CARD}; border-radius:12px; padding:12px 16px;}}

        table.tabla-decisiones {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            color: {TEXTO_CLARO};
            margin-bottom: 10px;
        }}
        table.tabla-decisiones th {{
            text-align: left;
            color: {TEXTO_MUTED};
            font-size: 12px;
            font-weight: 700;
            border-bottom: 1px solid {BORDE};
            padding: 8px 10px;
        }}
        table.tabla-decisiones td {{
            padding: 8px 10px;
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
