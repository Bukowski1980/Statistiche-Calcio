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
    .pct-val { font-weight: 700; color: #ffffff; font-size: 0.7rem; min-width: 28px; text-align: right; }
    .col-roi-pos { color: #4ade80; font-weight: 700; font-family: monospace; font-size: 0.8rem; }
    .col-roi-neg { color: #ef4444; font-weight: 700; font-family: monospace; font-size: 0.8rem; }
    .badge { display: inline-block; padding: 2px 6px; border-radius: 10px; font-size: 0.6rem; font-weight: 700; letter-spacing: 0.5px; }
    .badge-ottimo { background-color: #4ade80; color: #000; }
    .badge-buono { background-color: #22d3ee; color: #000; }
    .badge-medio { background-color: #fbbf24; color: #000; }
    .badge-scarso { background-color: #ef4444; color: #fff; }
    .search-container input, [data-baseweb="select"] > div { background-color: #111816 !important; border: 1px solid #1e2a25 !important; color: #e0e0e0 !important; border-radius: 6px !important; font-size: 0.8rem !important; }
    [data-baseweb="select"] > div > div { color: #e0e0e0 !important; }
    #MainMenu {visibility: hidden;} footer {visibility: hidden;} .stDeployButton {display: none;}
    .upload-box { background: #111816; border: 2px dashed #1e2a25; border-radius: 8px; padding: 20px; text-align: center; margin: 15px 0; }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# HEADER CON FOTO BUKOWSKI (Base64)
# ═══════════════════════════════════════════════════════════════
foto_path = "Bukowski.jpeg"
if os.path.exists(foto_path):
    with open(foto_path, "rb") as f:
        foto_base64 = base64.b64encode(f.read()).decode()
        foto_src = f"data:image/jpeg;base64,{foto_base64}"
else:
    foto_src = ""

html_header = f"""
<div style="display: flex; align-items: center; gap: 15px; margin-bottom: 10px;">
    <img src="{foto_src}" style="width: 120px; height: auto; border-radius: 8px;">
    <div>
        <div style="font-size: 0.7rem; color: #8a8a8a; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 5px;">ANALISI CAMPIONATI</div>
        <h1 style="font-size: 2rem; font-weight: 900; color: #ffffff; margin: 0; line-height: 1.1;">LE STATISTICHE DI BUKOWSKI(per ogni esisto i campionati con la piu alta percentuale)</h1>
        <div style="font-size: 0.75rem; color: #8a8a8a; margin-top: 5px;">📅 Dati aggiornati settimanalmente</div>
    </div>
</div>
"""
st.markdown(html_header, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# CARICAMENTO DATI
# ═══════════════════════════════════════════════════════════════
GITHUB_EXCEL_FILE = "statistiche_campionati_ordinate_SI.xlsx"
uploaded_file = None
if os.path.exists(GITHUB_EXCEL_FILE):
    try:
        with open(GITHUB_EXCEL_FILE, "rb") as f:
            uploaded_file = BytesIO(f.read())
            uploaded_file.name = GITHUB_EXCEL_FILE
    except Exception: pass

if not uploaded_file:
    html_upload = '<div class="upload-box"><p style="color: #8a8a8a; font-size: 0.9rem;">📁 Nessun file trovato. Carica Excel.</p></div>'
    st.markdown(html_upload, unsafe_allow_html=True)
    st.stop()

xls = pd.ExcelFile(uploaded_file)
sheet_names = [s for s in xls.sheet_names if not s.lower().startswith('input') and 'ordinato' not in s.lower()]

file_info_script = f"""<script>document.getElementById('fileInfo').textContent = '{uploaded_file.name} · {datetime.now().strftime("%d/%m %H:%M")}';</script>"""
st.markdown(file_info_script, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# FUNZIONI DI CALCOLO
# ═══════════════════════════════════════════════════════════════
def process_sheet(sheet_name):
    df_raw = pd.read_excel(xls, sheet_name=sheet_name, header=None)
    header_row = 0
    for i in range(min(10, len(df_raw))):
        row_str = ' '.join([str(c).upper() for c in df_raw.iloc[i] if pd.notna(c)])
        if 'CAMPIONATO' in row_str:
            header_row = i
            break
    
    df = pd.read_excel(xls, sheet_name=sheet_name, header=header_row)
    df.columns = [str(col).strip().upper() for col in df.columns]
    df = df.dropna(how='all')
    
    col_map = {}
    for c in df.columns:
        if 'CAMPIONATO' in c or 'LEGA' in c: col_map['CAMPIONATO'] = c
        elif 'PARTITE' in c or 'GIOCATE' in c or 'MATCH' in c: col_map['PARTITE'] = c
        elif c == 'NO' or 'TOT NO' in c: col_map['NO'] = c
        elif c == 'SI' or 'TOT SI' in c: col_map['SI'] = c
    
    required = ['CAMPIONATO', 'PARTITE', 'NO', 'SI']
    missing = [r for r in required if r not in col_map]
    if missing: return None
    
    df.rename(columns=col_map, inplace=True)
    for col in ['PARTITE', 'NO', 'SI']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)
    
    df = df[df['CAMPIONATO'].notna() & (df['CAMPIONATO'].astype(str).str.strip() != '')].reset_index(drop=True)
    
    df['% SI'] = (df['SI'] / df['PARTITE'].replace(0, float('nan')) * 100).round(1)
    df['ROI @1.80'] = ((df['SI'] / df['PARTITE'].replace(0, float('nan')) * 1.80) - 1)
    
    def valuta(roi):
        if pd.isna(roi): return ("-", "scarso")
        if roi >= 0.35: return ("OTTIMO", "ottimo")
        elif roi >= 0.20: return ("BUONO", "buono")
        elif roi >= 0.10: return ("MEDIO", "medio")
        else: return ("SCARSO", "scarso")
    
    df[['VALUTAZIONE', 'VAL_CLASS']] = pd.DataFrame(df['ROI @1.80'].apply(valuta).tolist(), index=df.index)
    df['ROI @1.80'] = df['ROI @1.80'].round(3)
    return df

# ═══════════════════════════════════════════════════════════════
# GENERATORE HTML TABELLA
# ═══════════════════════════════════════════════════════════════
def generate_table_html(df_display):
    table_html = """<table class="custom-table"><thead><tr>
        <th>#</th><th>CAMP.</th><th>PART.</th><th>%</th><th>SI</th><th>NO</th><th>% (BAR)</th><th>ROI</th><th>VAL</th>
    </tr></thead><tbody>"""
    
    for idx, row in df_display.iterrows():
        rank = idx + 1
        campionato = str(row['CAMPIONATO'])
        partite = int(row['PARTITE'])
        si = int(row['SI'])
        no = int(row['NO'])
        pct_si = row['% SI']
        roi = row['ROI @1.80']
        val_text = row['VALUTAZIONE']
        val_class = row['VAL_CLASS']
        roi_str = f"+{roi*100:.0f}%" if roi >= 0 else f"{roi*100:.0f}%"
        roi_cls = "col-roi-pos" if roi >= 0 else "col-roi-neg"
        
        table_html += f"""<tr>
            <td class="row-num">{rank}</td>
            <td class="campionato" title="{campionato}">{campionato}</td>
            <td class="col-partite">{partite}</td>
            <td class="col-pct">{pct_si:.0f}%</td>
            <td class="col-si">{si}</td>
            <td class="col-no">{no}</td>
            <td><div class="pct-cell"><div class="pct-bar-bg"><div class="pct-bar-fill" style="width: {min(pct_si, 100)}%"></div></div><div class="pct-val">{pct_si:.0f}%</div></div></td>
            <td class="{roi_cls}">{roi_str}</td>
            <td><span class="badge badge-{val_class}">{val_text[:3]}</span></td>
        </tr>"""
    
    table_html += "</tbody></table>"
    return table_html

# ═══════════════════════════════════════════════════════════════
# TAB E CONTENUTO
# ═══════════════════════════════════════════════════════════════
tabs = st.tabs(sheet_names)

for tab, sheet_name in zip(tabs, sheet_names):
    with tab:
        df = process_sheet(sheet_name)
        if df is None:
            st.error(f"❌ Errore lettura '{sheet_name}'")
            continue
        
        best_idx = df['% SI'].idxmax()
        best_camp = df.loc[best_idx, 'CAMPIONATO']
        best_pct = df.loc[best_idx, '% SI']
        media_si = df['% SI'].mean()
        n_ottimi_buoni = len(df[df['VAL_CLASS'].isin(['ottimo', 'buono'])])
        
        col1, col2, col3 = st.columns(3)
        with col1: st.markdown(f'<div class="kpi-card"><div class="label">MIGLIOR</div><div class="value">{best_camp[:10].upper()}</div><div class="sub">{best_pct}% SI</div></div>', unsafe_allow_html=True)
        with col2: st.markdown(f'<div class="kpi-card"><div class="label">MEDIA % SI</div><div class="value">{media_si:.1f}%</div><div class="sub">{len(df)} leghe</div></div>', unsafe_allow_html=True)
        with col3: st.markdown(f'<div class="kpi-card"><div class="label">TOP</div><div class="value">{n_ottimi_buoni}</div><div class="sub">su {len(df)}</div></div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        search_col, sort_col = st.columns([2, 1])
        with search_col: search_term = st.text_input("", placeholder="Cerca...", key=f"search_{sheet_name}", label_visibility="collapsed")
        with sort_col: sort_option = st.selectbox("", options=["% SI", "ROI", "Partite"], key=f"sort_{sheet_name}", label_visibility="collapsed")
        
        df_display = df.copy()
        if search_term: df_display = df_display[df_display['CAMPIONATO'].astype(str).str.contains(search_term, case=False, na=False)]
        if sort_option == "% SI": df_display = df_display.sort_values('% SI', ascending=False)
        elif sort_option == "ROI": df_display = df_display.sort_values('ROI @1.80', ascending=False)
        elif sort_option == "Partite": df_display = df_display.sort_values('PARTITE', ascending=False)
        df_display = df_display.reset_index(drop=True)
        
        # LOGICA ANTEPRIMA VS FULL ACCESS
        if st.session_state.paid_access:
            # UTENTE PAGANTE: Mostra tutto
            table_html = generate_table_html(df_display)
            full_html_doc = f"""
            <!DOCTYPE html><html><head><style>
                body {{ margin: 0; padding: 0; background: transparent; }}
                .custom-table {{ width: 100%; border-collapse: collapse; font-family: sans-serif; font-size: 12px; }}
                .custom-table thead th {{ background-color: #111816; color: #8a8a8a; padding: 6px 3px; text-align: left; border-bottom: 1px solid #1e2a25; text-transform: uppercase; font-size: 10px; }}
                .custom-table tbody tr {{ border-bottom: 1px solid #1a201d; }}
                .custom-table td {{ padding: 6px 3px; color: #e0e0e0; }}
                .row-num {{ color: #666; font-size: 10px; }} .campionato {{ font-weight: bold; color: white; max-width: 70px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
                .col-partite {{ text-align: center; }} .col-pct {{ text-align: center; font-weight: bold; }} 
                .col-si {{ color: #4ade80; font-weight: bold; text-align: center; }} .col-no {{ color: #ef4444; font-weight: bold; text-align: center; }}
                .col-roi-pos {{ color: #4ade80; font-weight: bold; font-family: monospace; }} .col-roi-neg {{ color: #ef4444; font-weight: bold; font-family: monospace; }}
                .pct-cell {{ display: flex; align-items: center; gap: 4px; }}
                .pct-bar-bg {{ flex: 1; height: 3px; background: #1e2a25; border-radius: 2px; min-width: 15px; }}
                .pct-bar-fill {{ height: 100%; background: linear-gradient(90deg, #4ade80, #22d3ee); border-radius: 2px; }}
                .pct-val {{ font-weight: bold; font-size: 10px; min-width: 24px; text-align: right; }}
                .badge {{ padding: 2px 5px; border-radius: 8px; font-size: 8px; font-weight: bold; }}
                .badge-ottimo {{ background: #4ade80; color: black; }} .badge-buono {{ background: #22d3ee; color: black; }}
                .badge-medio {{ background: #fbbf24; color: black; }} .badge-scarso {{ background: #ef4444; color: white; }}
            </style></head><body>{table_html}</body></html>
            """
            estimated_height = max(300, len(df_display) * 30 + 30)
            components.html(full_html_doc, height=estimated_height, scrolling=False)
            
        else:
            # UTENTE NON PAGANTE: Mostra solo anteprime + overlay
            preview_df = df_display.head(3) # Mostra solo le prime 3 righe
            table_html = generate_table_html(preview_df)
            
            full_html_doc = f"""
            <!DOCTYPE html><html><head><style>
                body {{ margin: 0; padding: 0; background: transparent; }}
                .custom-table {{ width: 100%; border-collapse: collapse; font-family: sans-serif; font-size: 12px; }}
                .custom-table thead th {{ background-color: #111816; color: #8a8a8a; padding: 6px 3px; text-align: left; border-bottom: 1px solid #1e2a25; text-transform: uppercase; font-size: 10px; }}
                .custom-table tbody tr {{ border-bottom: 1px solid #1a201d; }}
                .custom-table td {{ padding: 6px 3px; color: #e0e0e0; }}
                .row-num {{ color: #666; font-size: 10px; }} .campionato {{ font-weight: bold; color: white; max-width: 70px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
                .col-partite {{ text-align: center; }} .col-pct {{ text-align: center; font-weight: bold; }} 
                .col-si {{ color: #4ade80; font-weight: bold; text-align: center; }} .col-no {{ color: #ef4444; font-weight: bold; text-align: center; }}
                .col-roi-pos {{ color: #4ade80; font-weight: bold; font-family: monospace; }} .col-roi-neg {{ color: #ef4444; font-weight: bold; font-family: monospace; }}
                .pct-cell {{ display: flex; align-items: center; gap: 4px; }}
                .pct-bar-bg {{ flex: 1; height: 3px; background: #1e2a25; border-radius: 2px; min-width: 15px; }}
                .pct-bar-fill {{ height: 100%; background: linear-gradient(90deg, #4ade80, #22d3ee); border-radius: 2px; }}
                .pct-val {{ font-weight: bold; font-size: 10px; min-width: 24px; text-align: right; }}
                .badge {{ padding: 2px 5px; border-radius: 8px; font-size: 8px; font-weight: bold; }}
                .badge-ottimo {{ background: #4ade80; color: black; }} .badge-buono {{ background: #22d3ee; color: black; }}
                .badge-medio {{ background: #fbbf24; color: black; }} .badge-scarso {{ background: #ef4444; color: white; }}
            </style></head><body>{table_html}</body></html>
            """
            
            st.markdown('<div class="preview-container">', unsafe_allow_html=True)
            components.html(full_html_doc, height=150, scrolling=False)
            
            # Overlay che copre il resto e invita al pagamento
            st.markdown(f"""
            <div class="blur-overlay">
                <p style="color: #ffffff; font-size: 1.2rem; font-weight: 700; margin-bottom: 15px; text-align: center;">
                    🔒 Vedi solo le prime 3 classifiche.<br>
                    Sblocca tutte le {len(df_display)} leghe per 1€
                </p>
                <a href="{PAYPAL_LINK}" target="_blank" class="unlock-btn">💳 Sblocca Accesso Completo</a>
                <p style="color: #8a8a8a; font-size: 0.8rem; margin-top: 10px;">Pagamento sicuro via PayPal</p>
            </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Pulsante per confermare il pagamento manualmente
            st.markdown("<br>", unsafe_allow_html=True)
            confirm_btn = st.button("✅ Ho effettuato il pagamento", key=f"confirm_{sheet_name}")
            if confirm_btn:
                st.session_state.paid_access = True
                st.rerun()
