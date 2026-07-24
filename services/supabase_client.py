import os
import streamlit as st
from supabase import create_client, Client

def _get_secret(name):
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name)

def get_client() -> Client:
    url = _get_secret("SUPABASE_URL")
    key = _get_secret("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL and SUPABASE_KEY are not configured.")
    return create_client(url, key)

def is_configured() -> bool:
    return bool(_get_secret("SUPABASE_URL") and _get_secret("SUPABASE_KEY"))
