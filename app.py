import streamlit as st
import pandas as pd
import plotly.express as px
import streamlit.components.v1 as components
from datetime import datetime
import os
from io import BytesIO

# ═══════════════════════════════════════════════════════════════
# CONFIGURAZIONE PAGINA E TEMA DARK
# ═══════════════════════════════════════════════════════════════
st.set_page_config(page_title="📊 Statistiche Calcio", layout="wide", page_icon="⚽")

st.markdown("""
<style>
    /* TEMA DARK GLOBALE */
    .stApp { background-color: #0a0f0d; color: #e0e0e0; }
    
    /* HEADER PRINCIPALE */
    .main-header h1 { font-size: 3.5rem; font-weight: 900; color: #ffffff; margin: 0; line-height: 1.1; }
    .main-header .subtitle { font-size: 0.75rem; color: #8a8a8a; letter-spacing: 3px; text-transform: uppercase; margin-bottom: 5px; }
    .main-header .file-info { font-size: 0.8rem; color: #666; margin-top: 8px; }
    
    /* TAB PERSONALIZZATI */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; background-color: transparent; }
    .stTabs [data-baseweb="tab"] { background-color: #1a1f1d; color: #8a8a8a; border: 1px solid #2a302d; border-radius: 8px; padding: 10px 20px; font-weight: 600; transition: all 0.2s; }
    .stTabs [data-baseweb="tab"][aria-selected="true"] { background-color: #4ade80; color: #000; border-color: #4ade80; }
    
    /* CARD RIASSUNTIVE (KPI) */
    .kpi-card { background: linear-gradient(145deg, #111816 0%, #0d1210 100%); border: 1px solid #1e2a25; border-radius: 12px; padding: 20px 25px; margin-bottom: 10px; }
    .kpi-card .label { font-size: 0.7rem; color: #8a8a8a; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 8px; }
    .kpi-card .value { font-size: 2rem; font-weight: 800; color: #ffffff; margin: 0; }
    .kpi-card .sub { font-size: 0.9rem; color: #4ade80; margin-top: 5px; font-weight: 600; }
    
    /* TABELLA STILIZZATA */
    .custom-table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
    .custom-table thead th { background-color: #111816; color: #8a8a8a; font-size: 0.7rem; letter-spacing: 1.5px; text-transform: uppercase; padding: 12px 10px; text-align: left; border-bottom: 1px solid #1e2a25; font-weight: 600; }
    .custom-table tbody tr { border-bottom: 1px solid #1a201d; transition: background 0.15s; }
    .custom-table tbody tr:hover { background-color: #151d1a; }
    .custom-table td { padding: 14px 10px; vertical-align: middle; }
    .custom-table .row-num { color: #666; font-weight: 600; width: 30px; }
    .custom-table .campionato { font-weight: 700; color: #ffffff; }
    .custom-table .partite { color: #e0e0e0; font-weight: 600; }
    .custom-table .si-no { color: #a0a0a0; }
    .custom-table .roi-pos { color: #4ade80; font-weight: 700; font-family: monospace; font-size: 0.95rem; }
    .custom-table .roi-neg { color: #ef4444; font-weight: 700; font-family: monospace; font-size: 0.95rem; }
    .custom-table .quota { color: #e0e0e0; font-family: monospace; }
    
    /* BARRE DI PROGRESSO */
    .progress-bar-container { display: flex; align-items: center; gap: 10px; }
    .progress-bar-bg { flex: 1; height: 6px; background-color: #1e2a25; border-radius: 3px; overflow: hidden; min-width: 60px; }
    .progress-bar-fill { height: 100%; background: linear-gradient(90deg, #4ade80, #22d3ee); border-radius: 3px; transition: width 0.5s ease; }
    .progress-value { font-weight: 700; color: #ffffff; min-width: 50px; text-align: right; }
    
    /* BADGE VALUTAZIONE */
    .badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.7rem; font-weight: 70
