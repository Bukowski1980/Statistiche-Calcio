import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
from datetime import datetime
import os
import base64
from io import BytesIO

# ═══════════════════════════════════════════════════════════════
# CONFIGURAZIONE PAGINA
# ═══════════════════════════════════════════════════════════════
st.set_page_config(page_title="📊 Bukowski Stats", layout="wide", page_icon="⚽")

# ═══════════════════════════════════════════════════════════════
# GATE PAYPAL + ANTEPRIMA GRATUITA
# ═══════════════════════════════════════════════════════════════
PAYPAL_LINK = "https://www.paypal.com/paypalme/Bukowski1980/1"
SECRET_ADMIN_LINK = "?admin=true" 

if 'paid_access' not in st.session_state:
    st.session_state.paid_access = False

# Controllo accesso admin o ritorno da pagamento
query_params = st.query_params
if query_params.get("admin", None) == "true":
    st.session_state.paid_access = True

# ═══════════════════════════════════════════════════════════════
# CSS STYLES (Tab gialli + Layout ottimizzato + Overlay Anteprima)
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<style>
    .stApp { background-color: #0a0f0d; color: #e0e0e0; }
    
    /* TAB GIALLI ACCESI */
    .stTabs [data-baseweb="tab-list"] { gap: 6px; background-color: transparent; overflow-x: auto; padding: 5px 0; }
    .stTabs [data-baseweb="tab"], .stTabs [data-baseweb="tab"] *, .stTabs [data-baseweb="tab"] span, .stTabs [data-baseweb="tab"] div, .stTabs [data-baseweb="tab"] p {
        color: #ffffff !important; font-weight: 700 !important;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1a1f1d !important; border: 2px solid #FFD700 !important; border-radius: 8px;
        padding: 10px 14px; font-size: 0.85rem; white-space: nowrap; transition: all 0.3s; text-transform: uppercase; opacity: 1 !important;
    }
    .stTabs [data-baseweb="tab"]:hover { background-color: #FFD700 !important; transform: translateY(-2px); box-shadow: 0 4px 15px rgba(255, 215, 0, 0.5); }
    .stTabs [data-baseweb="tab"]:hover * { color: #000000 !important; }
    .stTabs [data-baseweb="tab"][aria-selected="true"] { background-color: #FFD700 !important; border-color: #FFD700 !important; box-shadow: 0 0 20px rgba(255, 215, 0, 0.6); }
    .stTabs [data-baseweb="tab"][aria-selected="true"] * { color: #000000 !important; }
    @media (max-width: 768px) { .stTabs [data-baseweb="tab"] { font-size: 0.75rem; padding: 8px 10px; } }
    
    /* KPI CARDS */
    .kpi-card { background: linear-gradient(145deg, #111816 0%, #0d1210 100%); border: 1px solid #1e2a25; border-radius: 8px; padding: 12px 15px; margin-bottom: 8px; }
    .kpi-card .label { font-size: 0.6rem; color: #8a8a8a; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 4px; }
    .kpi-card .value { font-size: 1.5rem; font-weight: 800; color: #ffffff; margin: 0; }
    @media (min-width: 768px) { .kpi-card .value { font-size: 2rem; } }
    .kpi-card .sub { font-size: 0.75rem; color: #4ade80; margin-top: 2px; font-weight: 600; }
    
    /* TABELLA E OVERLAY ANTEPRIMA */
    .preview-container { position: relative; }
    .blur-overlay { 
        position: absolute; bottom: 0; left: 0; right: 0; height: 300px; 
        background: linear-gradient(to top, #0a0f0d 20%, rgba(10, 15, 13, 0.9) 60%, transparent 100%);
        display: flex; flex-direction: column; justify-content: flex-end; align-items: center;
        padding-bottom: 40px; z-index: 10; border-radius: 8px;
    }
    .unlock-btn { 
        background: #0070ba; color: #fff; padding: 14px 30px; border-radius: 8px; 
        font-weight: 800; font-size: 1.1rem; text-decoration: none; border: none; cursor: pointer;
        box-shadow: 0 4px 15px rgba(0, 112, 186, 0.4); transition: transform 0.2s;
    }
    .unlock-btn:hover { transform: scale(1.05); }
    
    .custom-table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
    @media (min-width: 768px) { .custom-table { font-size: 0.9rem; } }
    .custom-table thead th { background-color: #111816; color: #8a8a8a; font-size: 0.6rem; letter-spacing: 1px; text-transform: uppercase; padding: 8px 4px; text-align: left; border-bottom: 1px solid #1e2a25; font-weight: 600; position: sticky; top: 0; z-index: 10; }
    .custom-table tbody tr { border-bottom: 1px solid #1a201d; transition: background 0.15s; }
    .custom-table tbody tr:hover { background-color: #151d1a; }
    .custom-table td { padding: 8px 4px; vertical-align: middle; white-space: nowrap; }
    .custom-table .row-num { color: #666; font-weight: 600; width: 20px; font-size: 0.7rem; }
    .custom-table .campionato { font-weight: 700; color: #ffffff; max-width: 80px; overflow: hidden; text-overflow: ellipsis; }
    .col-partite { color: #e0e0e0; font-weight: 600; text-align: center; }
    .col-pct { color: #ffffff; font-weight: 700; text-align: center; }
    .col-si { color: #4ade80; font-weight: 700; text-align: center; }
    .col-no { color: #ef4444; font-weight: 700; text-align: center; }
    .pct-cell { display: flex; align-items: center; gap: 4px; min-width: 60px; }
    .pct-bar-bg { flex: 1; height: 4px; background-color: #1e2a25; border-radius: 2px; overflow: hidden; min-width: 20px; }
    .pct-bar-fill { height: 100%; background: linear-gradient(90deg, #4ade80, #22d3ee); border-radius: 2px; }
    .pct-val { font-weight: 700; color:
