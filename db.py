"""
Conexión a PostgreSQL (agroabi) para el dashboard Agrolink BI.

Las credenciales NUNCA se escriben en este archivo. Se leen de:
  1) st.secrets["postgres"]  -> cuando corres en Streamlit Cloud o tienes
     un archivo .streamlit/secrets.toml local.
  2) Variables de entorno (PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD)
     -> como alternativa si no usas secrets.toml.
"""

import os

# Evita un bug conocido de psycopg2 en Windows con configuracion regional en
# espanol: PostgreSQL manda sus mensajes de error con acentos (ej. "contrasena",
# "autenticacion") y la libreria no los puede decodificar, tapando el error real
# con un UnicodeDecodeError. Forzamos mensajes en ingles (solo ASCII) antes de
# que psycopg2/libpq se carguen.
os.environ.setdefault("LC_ALL", "C")
os.environ.setdefault("LANG", "C")

import streamlit as st
from sqlalchemy import create_engine, text
import pandas as pd


def _get_conn_params():
    if "postgres" in st.secrets:
        s = st.secrets["postgres"]
        return {
            "host": s.get("host", "localhost"),
            "port": s.get("port", 5432),
            "dbname": s.get("dbname", "agroabi"),
            "user": s.get("user", "postgres"),
            "password": s.get("password", ""),
        }
    return {
        "host": os.environ.get("PGHOST", "localhost"),
        "port": os.environ.get("PGPORT", 5432),
        "dbname": os.environ.get("PGDATABASE", "agroabi"),
        "user": os.environ.get("PGUSER", "postgres"),
        "password": os.environ.get("PGPASSWORD", ""),
    }


@st.cache_resource(show_spinner=False)
def get_engine():
    p = _get_conn_params()
    url = f"postgresql+psycopg2://{p['user']}:{p['password']}@{p['host']}:{p['port']}/{p['dbname']}"
    # "-c lc_messages=C" le pide al SERVIDOR de PostgreSQL que mande los
    # mensajes de error en ingles (sin acentos) para esta conexion, evitando
    # el mismo problema de codificacion del lado del servidor.
    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args={"client_encoding": "utf8", "options": "-c lc_messages=C"},
    )


@st.cache_data(ttl=300, show_spinner="Consultando base de datos...")
def run_query(sql: str, params: dict | None = None) -> pd.DataFrame:
    """Ejecuta una consulta SQL parametrizada y regresa un DataFrame.
    Usa SIEMPRE parametros (params) en vez de concatenar texto, para
    evitar inyeccion SQL en los filtros que vienen de los widgets."""
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


def test_connection() -> tuple[bool, str]:
    try:
        df = run_query("SELECT 1 AS ok;")
        return True, "Conexion exitosa"
    except Exception as e:
        return False, str(e)
