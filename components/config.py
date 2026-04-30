from __future__ import annotations
import os


def get_secret(key: str, default: str = "") -> str:
    """환경변수(로컬 .env) → Streamlit Secrets(클라우드) 순서로 값 조회."""
    val = os.environ.get(key)
    if val:
        return val
    try:
        import streamlit as st
        return st.secrets.get(key, default)
    except Exception:
        return default
