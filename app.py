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
    .badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.7rem; font-weight: 700; letter-spacing: 1px; }
    .badge-ottimo { background-color: #4ade80; color: #000; }
    .badge-buono { background-color: #22d3ee; color: #000; }
    .badge-medio { background-color: #fbbf24; color: #000; }
    .badge-scarso { background-color: #ef4444; color: #fff; }
    
    /* SEARCH BAR & SELECTBOX */
    .search-container input, [data-baseweb="select"] > div { background-color: #111816 !important; border: 1px solid #1e2a25 !important; color: #e0e0e0 !important; border-radius: 8px !important; }
    [data-baseweb="select"] > div > div { color: #e0e0e0 !important; }
    
    /* NASCONDI ELEMENTI STREAMLIT DEFAULT */
    #MainMenu {visibility: hidden;} footer {visibility: hidden;} .stDeployButton {display: none;}
    
    /* UPLOAD AREA CUSTOM */
    .upload-box { background: #111816; border: 2px dashed #1e2a25; border-radius: 12px; padding: 30px; text-align: center; margin: 20px 0; }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<div class="main-header">
    <div class="subtitle">ANALISI CAMPIONATI</div>
    <h1>LE STATISTICHE DI BUKOWSKI<br></h1>
    <div class="file-info" id="fileInfo">Caricamento dati...</div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# CARICAMENTO DATI AUTOMATICO O MANUALE
# ═══════════════════════════════════════════════════════════════
GITHUB_EXCEL_FILE = "statistiche_campionati_ordinate_SI.xlsx"

uploaded_file = None
if os.path.exists(GITHUB_EXCEL_FILE):
    try:
        with open(GITHUB_EXCEL_FILE, "rb") as f:
            uploaded_file = BytesIO(f.read())
            uploaded_file.name = GITHUB_EXCEL_FILE
    except Exception:
        pass

if not uploaded_file:
    uploaded_file = st.file_uploader("📁 Carica il tuo file Excel", type=['xlsx', 'xls'], label_visibility="collapsed")

if not uploaded_file:
    st.markdown('<div class="upload-box"><p style="color: #8a8a8a; font-size: 1.1rem;">📁 Nessun file trovato. Carica il tuo Excel per iniziare.</p></div>', unsafe_allow_html=True)
    st.stop()

# ═══════════════════════════════════════════════════════════════
# LETTURA DATI
# ═══════════════════════════════════════════════════════════════
xls = pd.ExcelFile(uploaded_file)
sheet_names = [s for s in xls.sheet_names if not s.lower().startswith('input') and 'ordinato' not in s.lower()]

st.markdown(f"""
<script>
document.getElementById('fileInfo').textContent = '{uploaded_file.name} · Aggiornato {datetime.now().strftime("%d/%m/%Y, %H:%M:%S")}';
</script>
""", unsafe_allow_html=True)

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
    
    df = df[df['CAMPIONATO'].notna() & (df['CAMPIONATO'].astype(str).str.strip() != '')]
    df = df.reset_index(drop=True)
    
    df['% SUCCESSO'] = (df['SI'] / df['PARTITE'].replace(0, float('nan')) * 100).round(1)
    df['QUOTA MIN'] = (df['PARTITE'] / df['SI'].replace(0, float('nan'))).round(2)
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
# TAB E CONTENUTO
# ═══════════════════════════════════════════════════════════════
tabs = st.tabs(sheet_names)

for tab, sheet_name in zip(tabs, sheet_names):
    with tab:
        df = process_sheet(sheet_name)
        
        if df is None:
            st.error(f"❌ Impossibile leggere il foglio '{sheet_name}'")
            continue
        
        # ── KPI CARDS ──
        best_idx = df['% SUCCESSO'].idxmax()
        best_camp = df.loc[best_idx, 'CAMPIONATO']
        best_pct = df.loc[best_idx, '% SUCCESSO']
        media_successo = df['% SUCCESSO'].mean()
        n_ottimi_buoni = len(df[df['VAL_CLASS'].isin(['ottimo', 'buono'])])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f'<div class="kpi-card"><div class="label">MIGLIOR CAMPIONATO</div><div class="value">{best_camp.upper()}</div><div class="sub">{best_pct}%</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="kpi-card"><div class="label">MEDIA SUCCESSO</div><div class="value">{media_successo:.1f}%</div><div class="sub">{len(df)} campionati</div></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="kpi-card"><div class="label">OTTIMI + BUONI</div><div class="value">{n_ottimi_buoni}</div><div class="sub">su {len(df)}</div></div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # ── SEARCH & SORT ──
        search_col, sort_col = st.columns([3, 1])
        with search_col:
            search_term = st.text_input("", placeholder="Cerca campionato...", key=f"search_{sheet_name}", label_visibility="collapsed")
        with sort_col:
            sort_option = st.selectbox("", options=["% successo", "ROI @1.80", "Partite", "Campionato A-Z"], key=f"sort_{sheet_name}", label_visibility="collapsed")
        
        # Filtra e ordina
        df_display = df.copy()
        if search_term:
            df_display = df_display[df_display['CAMPIONATO'].astype(str).str.contains(search_term, case=False, na=False)]
        
        if sort_option == "% successo": df_display = df_display.sort_values('% SUCCESSO', ascending=False)
        elif sort_option == "ROI @1.80": df_display = df_display.sort_values('ROI @1.80', ascending=False)
        elif sort_option == "Partite": df_display = df_display.sort_values('PARTITE', ascending=False)
        elif sort_option == "Campionato A-Z": df_display = df_display.sort_values('CAMPIONATO', ascending=True)
        
        df_display = df_display.reset_index(drop=True)
        
        # ── COSTRUZIONE TABELLA HTML ──
        table_html = """<table class="custom-table"><thead><tr>
            <th>#</th><th>CAMPIONATO</th><th>PARTITE</th><th>SI / NO</th>
            <th>% SUCCESSO</th><th>QUOTA MIN</th><th>ROI @1.80</th><th>VALUTAZIONE</th>
        </tr></thead><tbody>"""
        
        for idx, row in df_display.iterrows():
            rank = idx + 1
            campionato = str(row['CAMPIONATO'])
            partite = int(row['PARTITE'])
            si = int(row['SI'])
            no = int(row['NO'])
            pct = row['% SUCCESSO']
            quota = row['QUOTA MIN']
            roi = row['ROI @1.80']
            val_text = row['VALUTAZIONE']
            val_class = row['VAL_CLASS']
            
            roi_str = f"+{roi*100:.1f}%" if roi >= 0 else f"{roi*100:.1f}%"
            roi_cls = "roi-pos" if roi >= 0 else "roi-neg"
            
            table_html += f"""<tr>
                <td class="row-num">{rank}</td>
                <td class="campionato">{campionato}</td>
                <td class="partite">{partite}</td>
                <td class="si-no">{si} / {no}</td>
                <td><div class="progress-bar-container"><div class="progress-bar-bg"><div class="progress-bar-fill" style="width: {min(pct, 100)}%"></div></div><div class="progress-value">{pct}%</div></div></td>
                <td class="quota">{quota}</td>
                <td class="{roi_cls}">{roi_str}</td>
                <td><span class="badge badge-{val_class}">{val_text}</span></td>
            </tr>"""
        
        table_html += "</tbody></table>"
        
        # Wrappa l'HTML in un documento completo
        full_html_doc = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            body {{ margin: 0; padding: 0; background: transparent; }}
            .custom-table {{ width: 100%; border-collapse: collapse; font-family: sans-serif; font-size: 14px; }}
            .custom-table thead th {{ background-color: #111816; color: #8a8a8a; padding: 12px 10px; text-align: left; border-bottom: 1px solid #1e2a25; text-transform: uppercase; letter-spacing: 1px; }}
            .custom-table tbody tr {{ border-bottom: 1px solid #1a201d; }}
            .custom-table td {{ padding: 14px 10px; color: #e0e0e0; }}
            .row-num {{ color: #666; }} .campionato {{ font-weight: bold; color: white; }}
            .roi-pos {{ color: #4ade80; font-weight: bold; }} .roi-neg {{ color: #ef4444; font-weight: bold; }}
            .progress-bar-container {{ display: flex; align-items: center; gap: 10px; }}
            .progress-bar-bg {{ flex: 1; height: 6px; background: #1e2a25; border-radius: 3px; }}
            .progress-bar-fill {{ height: 100%; background: linear-gradient(90deg, #4ade80, #22d3ee); border-radius: 3px; }}
            .badge {{ padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: bold; }}
            .badge-ottimo {{ background: #4ade80; color: black; }} .badge-buono {{ background: #22d3ee; color: black; }}
            .badge-medio {{ background: #fbbf24; color: black; }} .badge-scarso {{ background: #ef4444; color: white; }}
        </style>
        </head>
        <body>{table_html}</body>
        </html>
        """
        
        estimated_height = max(400, len(df_display) * 52 + 50)
        components.html(full_html_doc, height=estimated_height, scrolling=False)
        
        # ── GRAFICI ──
        st.markdown("<br>", unsafe_allow_html=True)
        col_g1, col_g2 = st.columns(2)
        
        with col_g1:
            fig = px.bar(df_display.head(10), x='CAMPIONATO', y='% SUCCESSO', color='% SUCCESSO', color_continuous_scale=['#1e2a25', '#4ade80'], title=f'Top 10 % Successo - {sheet_name}')
            fig.update_layout(paper_bgcolor='#0a0f0d', plot_bgcolor='#0a0f0d', font=dict(color='#e0e0e0'), xaxis=dict(tickangle=-45))
            st.plotly_chart(fig, use_container_width=True)
        
        with col_g2:
            fig2 = px.bar(df_display.head(10), x='CAMPIONATO', y='ROI @1.80', color='ROI @1.80', color_continuous_scale=['#ef4444', '#4ade80'], title=f'Top 10 ROI - {sheet_name}')
            fig2.update_layout(paper_bgcolor='#0a0f0d', plot_bgcolor='#0a0f0d', font=dict(color='#e0e0e0'), xaxis=dict(tickangle=-45))
            st.plotly_chart(fig2, use_container_width=True)
