import os
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(env_path)

@st.cache_resource
def get_engine(db_env_key: str):
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")
    db_name = os.getenv(db_env_key)

    if not db_name:
        raise ValueError(f"Variabel {db_env_key} belum diatur di dalam file .env")

    connection_url = f"mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}"
    return create_engine(connection_url)

@st.cache_data(ttl=600)
def run_query(db_env_key: str, query: str) -> pd.DataFrame:
    engine = get_engine(db_env_key)
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)