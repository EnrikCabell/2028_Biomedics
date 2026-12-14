import streamlit as st
import pandas as pd
import sqlite3
import json
import os
import hmac
import hashlib
from datetime import date
from io import BytesIO
from html import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

st.set_page_config(page_title="SILCAB", page_icon="S", layout="wide")

NAVY = "#092B50"
ROYAL = "#123B78"
BLUE = "#2056A3"
MID = "#347FC1"
SKY = "#64B5E8"
PALE = "#EAF4FC"
ICE = "#D9EFFB"
GOLD = "#E5B83F"
BROWN = "#795548"
GRAY = "#A7ADB5"

st.markdown(f"""
<style>
:root {{ color-scheme: light; }}
.stApp {{ background: #F4F7FA; }}
[data-testid="stSidebar"] {{ background: linear-gradient(180deg,{NAVY},{ROYAL}); }}
[data-testid="stSidebar"] * {{ color: white !important; }}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stCaption,
[data-testid="stSidebar"] p {{ color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important; }}

.brand {{ display:flex;align-items:center;gap:13px;padding:10px 0 24px; }}
.brand-mark {{ width:68px;height:68px;min-width:68px;display:flex;align-items:center;justify-content:center;border-radius:0;background:transparent;border:0;box-shadow:none; }}
.brand-mark svg {{ width:64px;height:64px;display:block;overflow:visible; }}
.brand-name {{ display:block;font-weight:900;letter-spacing:3px;font-size:27px;line-height:1.05;color:#FFFFFF !important;text-shadow:0 2px 8px rgba(0,0,0,.25); }}
.brand-sub {{ display:block;font-size:11px;font-weight:800;letter-spacing:1.05px;color:#FFFFFF !important;margin:7px 0 0;line-height:1.4;text-shadow:0 1px 3px rgba(0,0,0,.4); }}
.hero {{ background:linear-gradient(110deg,{NAVY},{ROYAL} 58%,{BLUE});padding:25px 26px;border-radius:18px;color:#fff;margin-bottom:20px;position:relative;overflow:hidden;border:1px solid rgba(140,203,240,.55);box-shadow:0 8px 22px rgba(9,43,80,.16);display:flex;flex-direction:column;align-items:stretch; }}
.hero-brand {{ display:flex;justify-content:center;align-items:center;margin:0 auto 4px;width:82px;height:82px; }}
.hero-brand svg {{ width:82px;height:82px;display:block; }}
.hero .hero-title {{ display:flex !important;justify-content:center !important;align-items:center !important;width:100% !important;max-width:100% !important;margin:5px 0 7px !important;padding:0 !important;text-align:center !important; }}
.hero .hero-title span {{ display:block !important;width:auto !important;margin:0 auto !important;padding:0 !important;text-align:center !important;color:#FFFFFF !important;font-size:40px;font-weight:900;letter-spacing:6px;line-height:1.2;text-shadow:0 2px 10px rgba(0,0,0,.22); }}
.hero > div {{ color:#FFFFFF !important; }}
.hero p {{ color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important;font-size:15px;font-weight:600;line-height:1.55;margin:9px 0 0;text-shadow:0 1px 3px rgba(0,0,0,.35);opacity:1 !important; }}

.section-kicker {{ color:{MID};font-size:11px;font-weight:800;letter-spacing:1.5px;text-transform:uppercase;margin:4px 0 5px; }}
.panel {{ background:white;border:1px solid #E2E8F0;border-radius:14px;padding:15px 17px;margin-bottom:12px; }}
.small-muted {{ color:#64748B;font-size:12px; }}
.status-pill {{ display:inline-block;padding:4px 9px;border-radius:20px;background:#FFF4D6;color:#795548;font-size:11px;font-weight:700; }}
div[data-testid="stMetric"] {{ background:white;border:1px solid #E2E8F0;padding:13px 15px;border-radius:13px; }}
.stButton button[kind="primary"] {{ background:{ROYAL};border-color:{ROYAL}; }}
h1,h2,h3 {{ color:{NAVY}; }}
/* Contraste: texto oscuro sobre superficies claras */
.stButton button {{ color:{NAVY} !important; font-weight:700; }}
.stButton button[kind="primary"] {{ color:#FFFFFF !important; background:{ROYAL} !important; border-color:{ROYAL} !important; }}
[data-testid="stAlert"] {{ background:#EAF4FC !important; color:{NAVY} !important; border:1px solid #B9D9EF !important; }}
[data-testid="stAlert"] p, [data-testid="stAlert"] div {{ color:{NAVY} !important; }}
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {{ color:{NAVY} !important; }}
[data-testid="stWidgetLabel"] p, label, .stMarkdown p {{ color:#243B53 !important; }}
/* Campos claros: fondo blanco y texto azul oscuro, también en la barra lateral */
.stApp input, .stApp textarea,
.stApp [data-baseweb="input"] input,
.stApp [data-baseweb="textarea"] textarea,
.stApp [data-baseweb="select"] input,
.stApp [data-baseweb="select"] div,
.stApp [data-baseweb="select"] span,
.stApp [data-testid="stNumberInput"] input,
.stApp [data-testid="stDateInput"] input {{
  background-color:#FFFFFF !important;
  color:{NAVY} !important;
  -webkit-text-fill-color:{NAVY} !important;
}}
.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="textarea"] > div {{
  background-color:#FFFFFF !important;
}}
.stApp [data-baseweb="input"] input {{ line-height:1.5 !important; min-height:44px !important; padding-top:10px !important; padding-bottom:10px !important; box-sizing:border-box !important; }}
.stApp input::placeholder, .stApp textarea::placeholder {{
  color:#64748B !important;
  -webkit-text-fill-color:#64748B !important;
  opacity:1 !important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-baseweb="input"] input,
[data-testid="stSidebar"] [data-baseweb="textarea"] textarea,
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea {{
  color:{NAVY} !important;
  -webkit-text-fill-color:{NAVY} !important;
  background-color:#FFFFFF !important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="input"] > div,
[data-testid="stSidebar"] [data-baseweb="textarea"] > div {{
  background-color:#FFFFFF !important;
}}
[data-testid="stSidebar"] [role="listbox"],
[data-testid="stSidebar"] [role="option"] {{
  color:{NAVY} !important;
  -webkit-text-fill-color:{NAVY} !important;
  background-color:#FFFFFF !important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] svg {{ fill:{NAVY} !important; }}
[data-testid="stSidebar"] .stButton button[kind="primary"] {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
  background-color:{ROYAL} !important;
  border-color:{ROYAL} !important;
}}
/* Código de muestra: texto oscuro sobre bloque claro */
[data-testid="stSidebar"] [data-testid="stCode"],
[data-testid="stSidebar"] [data-testid="stCode"] pre,
[data-testid="stSidebar"] [data-testid="stCode"] code,
[data-testid="stSidebar"] [data-testid="stCode"] span {{
  background-color:#FFFFFF !important;
  color:{NAVY} !important;
  -webkit-text-fill-color:{NAVY} !important;
  opacity:1 !important;
}}
[data-testid="stSidebar"] [data-testid="stCode"] pre {{
  border:1px solid #A9C5D9 !important;
  border-radius:8px !important;
}}

/* Contraste reforzado: no usar texto claro sobre superficies claras. */
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] *,
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stMarkdownContainer"] span,
.stApp [data-testid="stCaptionContainer"] *,
.stApp [data-testid="stMetricLabel"],
.stApp [data-testid="stMetricValue"],
.stApp [data-testid="stMetricDelta"] {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
.stApp [data-testid="stAlert"] *,
.stApp [data-testid="stNotification"] * {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
.stApp [data-baseweb="select"] [data-testid="stMarkdownContainer"] *,
.stApp [data-baseweb="popover"] *,
.stApp [role="listbox"] *,
.stApp [role="option"] * {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
.stApp input, .stApp textarea,
.stApp [data-baseweb="select"] input {{
  background:#FFFFFF !important;
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
.stApp input::placeholder, .stApp textarea::placeholder {{
  color:#52677D !important;
  -webkit-text-fill-color:#52677D !important;
  opacity:1 !important;
}}
.stApp .stButton button:not([kind="primary"]),
.stApp [data-testid="stDownloadButton"] button {{
  background:#FFFFFF !important;
  color:#092B50 !important;
  border:1px solid #8AA6BF !important;
}}
.stApp .stButton button[kind="primary"] {{
  background:#123B78 !important;
  color:#FFFFFF !important;
  border:1px solid #123B78 !important;
}}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] .stCaption {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
}}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [role="option"] * {{
  background:#FFFFFF !important;
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}

/* Contraste de barra lateral: texto blanco sobre azul marino. */
.stApp [data-testid="stSidebar"] .brand-name,
.stApp [data-testid="stSidebar"] .brand-sub,
.stApp [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
.stApp [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
.stApp [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
.stApp [data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
.stApp [data-testid="stSidebar"] label,
.stApp [data-testid="stSidebar"] .stCaption,
.stApp [data-testid="stSidebar"] [data-testid="stRadio"] *,
.stApp [data-testid="stSidebar"] [data-testid="stCheckbox"] * {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
}}
/* Campos de captura: superficie blanca, texto azul marino. */
.stApp [data-testid="stSidebar"] input,
.stApp [data-testid="stSidebar"] textarea,
.stApp [data-testid="stSidebar"] [data-baseweb="input"] input,
.stApp [data-testid="stSidebar"] [data-baseweb="textarea"] textarea,
.stApp [data-testid="stSidebar"] [data-baseweb="select"] input,
.stApp [data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"],
.stApp [data-testid="stSidebar"] [role="listbox"],
.stApp [data-testid="stSidebar"] [role="option"],
.stApp [data-testid="stSidebar"] [role="option"] * {{
  background-color:#FFFFFF !important;
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
/* Botón celeste con texto azul marino, sin texto claro sobre base clara. */
.stApp [data-testid="stSidebar"] .stButton button[kind="primary"],
[data-testid="stSidebar"] button[kind="primaryFormSubmit"] {{
  background:#64B5E8 !important;
  color:#123B78 !important;
  -webkit-text-fill-color:#123B78 !important;
  border:1px solid #64B5E8 !important;
}}
.stApp [data-testid="stSidebar"] .stButton button:not([kind="primary"]) {{
  background:#FFFFFF !important;
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
  border:1px solid #FFFFFF !important;
}}
/* El botón que cierra la sesión debe mostrar siempre su etiqueta Exit. */
.stApp [data-testid="stSidebar"] .stButton button,
.stApp [data-testid="stSidebar"] .stButton button *,
.stApp [data-testid="stSidebar"] .stButton button p,
.stApp [data-testid="stSidebar"] .stButton button span {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
  font-size:16px !important;
  font-weight:800 !important;
  line-height:1.25 !important;
  opacity:1 !important;
  visibility:visible !important;
  text-shadow:none !important;
}}
.stApp [data-testid="stSidebar"] .st-key-silcab_exit button {{
  background:#FFFFFF !important;
  border:1px solid #FFFFFF !important;
}}

/* Botón de acceso: letras azul rey, forzadas también en el formulario. */
.stApp [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button,
.stApp [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button *,
.stApp [data-testid="stSidebar"] button[kind="primaryFormSubmit"],
.stApp [data-testid="stSidebar"] button[kind="primaryFormSubmit"] * {{
  background-color:#64B5E8 !important;
  color:#123B78 !important;
  -webkit-text-fill-color:#123B78 !important;
  border-color:#64B5E8 !important;
  opacity:1 !important;
}}


/* Aviso de acceso: caja blanca con texto azul marino legible. */
.stApp [data-testid="stSidebar"] [data-testid="stAlert"],
.stApp [data-testid="stSidebar"] [data-testid="stAlert"] > div {{
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  border:1px solid #C7D7E5 !important;
  color:#092B50 !important;
}}
.stApp [data-testid="stSidebar"] [data-testid="stAlert"] *,
.stApp [data-testid="stSidebar"] [data-testid="stAlert"] p,
.stApp [data-testid="stSidebar"] [data-testid="stAlert"] span,
.stApp [data-testid="stSidebar"] [data-testid="stAlert"] div {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}


/* Ocultar controles y accesos de Streamlit/GitHub en escritorio y móvil.
   Se conserva el encabezado funcional para poder abrir la barra lateral. */
header [data-testid="stToolbar"],
header [data-testid="stDecoration"],
#MainMenu,
[data-testid="stDeployButton"],
[data-testid="stStatusWidget"],
[data-testid="stToolbar"] {{
  display:none !important;
  visibility:hidden !important;
  height:0 !important;
}}
footer {{
  display:none !important;
  visibility:hidden !important;
}}
@media (max-width: 768px) {{
  /* En móvil el acceso de SILCAB vive en la barra lateral.
     Se oculta el menú de Streamlit, pero se conserva el control
     para desplegar la barra lateral e iniciar sesión. */
  header [data-testid="stToolbar"],
  #MainMenu,
  [data-testid="stDeployButton"],
  [data-testid="stStatusWidget"] {{
    display:none !important;
    visibility:hidden !important;
  }}
  [data-testid="stSidebarCollapsedControl"] {{
    display:flex !important;
    visibility:visible !important;
    opacity:1 !important;
    pointer-events:auto !important;
    position:fixed !important;
    top:0.5rem !important;
    left:0.5rem !important;
    z-index:999999 !important;
  }}
  [data-testid="stSidebarCollapsedControl"] button {{
    display:flex !important;
    visibility:visible !important;
    opacity:1 !important;
    pointer-events:auto !important;
    background:#FFFFFF !important;
    color:#092B50 !important;
    border:1px solid #8AA6BF !important;
  }}
  [data-testid="stSidebar"] {{
    width: min(88vw, 360px) !important;
    min-width: min(88vw, 360px) !important;
  }}
}}
.hero-ornament {{ display:flex;align-items:center;justify-content:center;gap:9px;margin:1px auto 0; }}
.hero-ornament span {{ display:block;width:48px;height:1.5px;background:linear-gradient(90deg,transparent,{SKY}); }}
.hero-ornament span:last-child {{ transform:scaleX(-1); }}
.hero-ornament i {{ display:block;width:8px;height:8px;background:{GOLD};transform:rotate(45deg);border:1px solid #F7E3A1; }}
.hero::before,.hero::after {{ content:"";position:absolute;width:78px;height:78px;border:1px solid rgba(140,203,240,.22);transform:rotate(45deg); }}
.hero::before {{ left:-43px;top:-43px; }}
.hero::after {{ right:-43px;bottom:-43px; }}

/* Contraste definitivo: cada superficie usa texto de alto contraste. */
.stApp [data-testid="stSidebar"] {{
  background:linear-gradient(180deg,#092B50,#123B78) !important;
}}
.stApp [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
.stApp [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
.stApp [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
.stApp [data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
.stApp [data-testid="stSidebar"] label,
.stApp [data-testid="stSidebar"] .stCaption,
.stApp [data-testid="stSidebar"] [data-testid="stRadio"] *,
.stApp [data-testid="stSidebar"] [data-testid="stCheckbox"] * {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
}}
/* Campos de captura: blanco con texto azul marino, también en la barra lateral. */
.stApp input,
.stApp textarea,
.stApp [data-baseweb="select"] input,
.stApp [data-baseweb="select"] [role="combobox"],
.stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="textarea"] > div,
.stApp [data-baseweb="select"] > div {{
  background:#FFFFFF !important;
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
.stApp input::placeholder,
.stApp textarea::placeholder {{
  color:#52677D !important;
  -webkit-text-fill-color:#52677D !important;
  opacity:1 !important;
}}
.stApp [data-baseweb="popover"] *,
.stApp [role="listbox"],
.stApp [role="option"],
.stApp [role="option"] * {{
  background:#FFFFFF !important;
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
/* Botón azul rey: texto blanco. Los botones secundarios son blancos con texto oscuro. */
.stApp .stButton button[kind="primary"],
.stApp [data-testid="stFormSubmitButton"] button,
.stApp button[kind="primaryFormSubmit"],
.stApp [data-testid="stDownloadButton"] button[kind="primary"] {{
  background:#123B78 !important;
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
  border:1px solid #123B78 !important;
  opacity:1 !important;
}}
.stApp .stButton button:not([kind="primary"]),
.stApp [data-testid="stDownloadButton"] button:not([kind="primary"]) {{
  background:#FFFFFF !important;
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
  border:1px solid #8AA6BF !important;
}}
/* Textos de contenido sobre las superficies claras del área de trabajo. */
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] *,
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stCaptionContainer"] *,
.stApp [data-testid="stMetricLabel"],
.stApp [data-testid="stMetricValue"],
.stApp [data-testid="stMetricDelta"],
.stApp h1, .stApp h2, .stApp h3 {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
.stApp [data-testid="stAlert"],
.stApp [data-testid="stNotification"] {{
  background:#EAF4FC !important;
  border:1px solid #B9D9EF !important;
}}
.stApp [data-testid="stAlert"] *,
.stApp [data-testid="stNotification"] * {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
.stApp [data-testid="stMetric"] {{
  background:#FFFFFF !important;
  color:#092B50 !important;
}}
.stApp [data-testid="stDataFrame"],
.stApp [data-testid="stDataEditor"] {{
  color:#092B50 !important;
}}


/* El encabezado conserva texto blanco sobre su fondo azul rey. */
.stApp .hero,
.stApp .hero > div,
.stApp .hero p,
.stApp .hero .hero-title span {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
}}

/* Acceso: texto oscuro en controles blancos; etiquetas según el fondo. */
/* Área principal clara: etiquetas azul marino. */
.stApp [data-testid="stMain"] [data-testid="stTextInput"] label,
.stApp [data-testid="stMain"] [data-testid="stSelectbox"] label,
.stApp [data-testid="stMain"] [data-testid="stTextInput"] [data-testid="stWidgetLabel"] *,
.stApp [data-testid="stMain"] [data-testid="stSelectbox"] [data-testid="stWidgetLabel"] * {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
/* Barra lateral azul: etiquetas blancas. */
.stApp [data-testid="stSidebar"] [data-testid="stTextInput"] label,
.stApp [data-testid="stSidebar"] [data-testid="stSelectbox"] label,
.stApp [data-testid="stSidebar"] [data-testid="stTextInput"] [data-testid="stWidgetLabel"] *,
.stApp [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-testid="stWidgetLabel"] * {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
}}
/* Los campos Customer y Key Access siempre tienen fondo blanco y texto oscuro. */
.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] input {{
  background:#FFFFFF !important;
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
/* Customer: flecha nativa del selectbox, con contraste AA alto. */
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] svg {{
  display:block !important;
  width:20px !important;
  height:20px !important;
  opacity:1 !important;
  visibility:visible !important;
  color:#092B50 !important;
  filter:brightness(0) saturate(100%) !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] svg path {{
  fill:none !important;
  stroke:#092B50 !important;
  stroke-width:2.8px !important;
  stroke-linecap:round !important;
  stroke-linejoin:round !important;
  opacity:1 !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
  background-color:#FFFFFF !important;
}}
/* Key Access: botón de mostrar/ocultar con icono oscuro y centrado en el campo blanco. */
.stApp [data-testid="stTextInput"]:has(input[type="password"]) button,
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button[aria-label*="password"],
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button[aria-label*="Password"],
.stApp [data-testid="stPasswordInput"] button {{
  width:42px !important;
  min-width:42px !important;
  height:42px !important;
  min-height:42px !important;
  padding:0 !important;
  margin:0 !important;
  display:flex !important;
  align-items:center !important;
  justify-content:center !important;
  background:#FFFFFF !important;
  border:0 !important;
  border-radius:0 6px 6px 0 !important;
  box-shadow:none !important;
  color:#092B50 !important;
  opacity:1 !important;
  visibility:visible !important;
}}
.stApp [data-testid="stTextInput"]:has(input[type="password"]) button svg,
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button[aria-label*="password"] svg,
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button[aria-label*="Password"] svg,
.stApp [data-testid="stPasswordInput"] button svg {{
  width:20px !important;
  height:20px !important;
  display:block !important;
  fill:none !important;
  stroke:#092B50 !important;
  stroke-width:2.2px !important;
  stroke-linecap:round !important;
  stroke-linejoin:round !important;
  opacity:1 !important;
}}
.stApp [data-testid="stTextInput"]:has(input[type="password"]) button svg *,
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button[aria-label*="password"] svg *,
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button[aria-label*="Password"] svg *,
.stApp [data-testid="stPasswordInput"] button svg * {{
  fill:none !important;
  stroke:#092B50 !important;
  stroke-width:2.2px !important;
  stroke-linecap:round !important;
  stroke-linejoin:round !important;
  opacity:1 !important;
}}
button[aria-label*="password" i],
[data-testid="stTextInput"] button {{
  color:#092B50 !important;
  background-color:#FFFFFF !important;
  opacity:1 !important;
  visibility:visible !important;
}}


/* Key Access: ojo personalizado; el control nativo conserva el clic. */
.stApp [data-testid="stTextInput"]:has(input[type="password"]) button,
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button {{
  position:relative !important;
  width:42px !important;
  min-width:42px !important;
  height:42px !important;
  min-height:42px !important;
  padding:0 !important;
  margin:0 !important;
  display:flex !important;
  align-items:center !important;
  justify-content:center !important;
  background:#FFFFFF !important;
  border:0 !important;
  border-radius:0 6px 6px 0 !important;
  box-shadow:none !important;
  color:#092B50 !important;
  opacity:1 !important;
  visibility:visible !important;
}}
.stApp [data-testid="stTextInput"]:has(input[type="password"]) button svg,
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button svg {{
  display:none !important;
}}
.stApp [data-testid="stTextInput"]:has(input[type="password"]) button::after,
.stApp [data-testid="stTextInput"]:has(input[type="text"]) button::after {{
  content:"" !important;
  display:block !important;
  width:21px !important;
  height:21px !important;
  background-repeat:no-repeat !important;
  background-position:center !important;
  background-size:21px 21px !important;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23092B50' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z'/%3E%3Ccircle cx='12' cy='12' r='3'/%3E%3C/svg%3E") !important;
  opacity:1 !important;
  pointer-events:none !important;
}}


/* Customer: selector restaurado con contraste alto en el texto y la flecha nativa. */
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
  background-color:#FFFFFF !important;
  border:1.5px solid #456783 !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"],
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] * {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] svg {{
  display:block !important;
  width:20px !important;
  height:20px !important;
  color:#092B50 !important;
  fill:#092B50 !important;
  stroke:#092B50 !important;
  opacity:1 !important;
  visibility:visible !important;
  filter:brightness(0) saturate(100%) !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] svg path {{
  fill:#092B50 !important;
  stroke:#092B50 !important;
  stroke-width:1.5px !important;
  opacity:1 !important;
}}


/* Corrección específica del indicador Customer: oscuro sobre blanco. */
.stApp .st-key-login_customer [data-baseweb="select"] > div > div:last-child,
.stApp .st-key-login_customer [data-baseweb="select"] > div > div:last-child * {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
  opacity:1 !important;
  visibility:visible !important;
}}
.stApp .st-key-login_customer [data-baseweb="select"] > div > div:last-child svg,
.stApp .st-key-login_customer [data-baseweb="select"] > div > div:last-child svg * {{
  color:#092B50 !important;
  fill:#092B50 !important;
  stroke:#092B50 !important;
  opacity:1 !important;
  visibility:visible !important;
  filter:brightness(0) saturate(100%) !important;
}}
.stApp .st-key-login_customer [data-baseweb="select"] > div > div:last-child svg path {{
  fill:none !important;
  stroke:#092B50 !important;
  stroke-width:2.8px !important;
  stroke-linecap:round !important;
  stroke-linejoin:round !important;
}}




/* Customer: sustituye el indicador interno por una flecha CSS propia y visible. */
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div:last-child {{
  position:relative !important;
  min-width:38px !important;
  width:38px !important;
  height:100% !important;
  display:flex !important;
  align-items:center !important;
  justify-content:center !important;
  background:#FFFFFF !important;
  opacity:1 !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div:last-child svg {{
  display:none !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div:last-child::after {{
  content:"" !important;
  display:block !important;
  width:10px !important;
  height:10px !important;
  border-right:3px solid #092B50 !important;
  border-bottom:3px solid #092B50 !important;
  transform:rotate(45deg) translateY(-2px) !important;
  box-sizing:border-box !important;
  opacity:1 !important;
  visibility:visible !important;
  pointer-events:none !important;
}}


/* CUSTOMER: indicador dibujado sobre el contenedor completo, no sobre el SVG de Streamlit. */
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
  position:relative !important;
  padding-right:48px !important;
  background:#FFFFFF !important;
  border:1.5px solid #456783 !important;
  box-sizing:border-box !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] svg,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] [role="presentation"] {{
  display:none !important;
  visibility:hidden !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div::after {{
  content:"" !important;
  position:absolute !important;
  top:50% !important;
  right:17px !important;
  width:11px !important;
  height:11px !important;
  display:block !important;
  border-right:3px solid #092B50 !important;
  border-bottom:3px solid #092B50 !important;
  transform:translateY(-70%) rotate(45deg) !important;
  box-sizing:border-box !important;
  opacity:1 !important;
  visibility:visible !important;
  pointer-events:none !important;
  z-index:999 !important;
}}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div * {{
  color:#092B50 !important;
  -webkit-text-fill-color:#092B50 !important;
}}


/* CUSTOMER: control reconstruido visualmente en azul rey con flecha blanca de alto contraste. */
.stApp .st-key-login_customer [data-baseweb="select"] > div {{
  position:relative !important;
  min-height:44px !important;
  padding-right:46px !important;
  background:#123B78 !important;
  border:2px solid #8CCBFF !important;
  border-radius:8px !important;
  box-shadow:none !important;
  overflow:visible !important;
}}
.stApp .st-key-login_customer [data-baseweb="select"] > div * {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
}}
.stApp .st-key-login_customer [data-baseweb="select"] input {{
  background:#123B78 !important;
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
}}
.stApp .st-key-login_customer [data-baseweb="select"] svg {{
  display:none !important;
}}
.stApp .st-key-login_customer [data-baseweb="select"] > div::after {{
  content:"⌄" !important;
  position:absolute !important;
  top:50% !important;
  right:13px !important;
  transform:translateY(-58%) !important;
  display:block !important;
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
  font-family:Arial,sans-serif !important;
  font-size:27px !important;
  font-weight:900 !important;
  line-height:1 !important;
  opacity:1 !important;
  visibility:visible !important;
  pointer-events:none !important;
  z-index:1000 !important;
}}
.stApp .st-key-login_customer [data-baseweb="select"] [data-baseweb="tag"] {{
  background:#FFFFFF !important;
  color:#092B50 !important;
}}

</style>
""", unsafe_allow_html=True)

if "demo_status" not in st.session_state:
    st.session_state.demo_status = "En diagnóstico"
if "demo_ack_gerencia" not in st.session_state:
    st.session_state.demo_ack_gerencia = False
if "demo_ack_direccion" not in st.session_state:
    st.session_state.demo_ack_direccion = False
if "demo_comments" not in st.session_state:
    st.session_state.demo_comments = {"Gerencia": "", "Dirección general": ""}
if "conteo_asignaciones" not in st.session_state:
    st.session_state.conteo_asignaciones = {}
DB_PATH = os.environ.get("SILCAB_DB_PATH", "silcab.db")

def conectar_db():
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.execute("""CREATE TABLE IF NOT EXISTS servicios (
        codigo TEXT PRIMARY KEY,
        datos TEXT NOT NULL,
        actualizado TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS configuracion (
        clave TEXT PRIMARY KEY,
        contenido TEXT NOT NULL,
        actualizado TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    return conn

def cargar_registros():
    with conectar_db() as conn:
        filas = conn.execute("SELECT datos FROM servicios ORDER BY codigo DESC").fetchall()
    registros = [json.loads(fila[0]) for fila in filas]
    clave_anterior = "Valida" + "ción"
    valor_anterior = "Valida" + "do"
    for registro in registros:
        for pago in registro.get("Pagos", []):
            if clave_anterior in pago and "Confirmación" not in pago:
                pago["Confirmación"] = pago.pop(clave_anterior)
            if pago.get("Confirmación") == valor_anterior:
                pago["Confirmación"] = "Confirmado"
    return registros

def guardar_registro(registro):
    with conectar_db() as conn:
        conn.execute(
            "INSERT INTO servicios(codigo, datos, actualizado) VALUES (?, ?, CURRENT_TIMESTAMP) "
            "ON CONFLICT(codigo) DO UPDATE SET datos=excluded.datos, actualizado=CURRENT_TIMESTAMP",
            (registro["Código"], json.dumps(registro, ensure_ascii=False))
        )

def guardar_todos(registros):
    with conectar_db() as conn:
        conn.executemany(
            "INSERT INTO servicios(codigo, datos, actualizado) VALUES (?, ?, CURRENT_TIMESTAMP) "
            "ON CONFLICT(codigo) DO UPDATE SET datos=excluded.datos, actualizado=CURRENT_TIMESTAMP",
            [(r["Código"], json.dumps(r, ensure_ascii=False)) for r in registros]
        )

# Cada vista lee la misma base de datos al iniciar una ejecución de Streamlit.
st.session_state.servicios_registrados = cargar_registros()
st.session_state.siguiente_codigo = max(
    [int(str(r.get("Código", "SRV-2028-000")).split("-")[-1]) for r in st.session_state.servicios_registrados] or [0]
) + 1
folios = [int(str(p.get("Folio de pago", "PAG-0000")).split("-")[-1])
          for r in st.session_state.servicios_registrados for p in r.get("Pagos", [])]
st.session_state.siguiente_pago = max(folios or [0]) + 1


PERFILES = ["Recepción", "Laboratorio", "Gerencia", "Dirección general", "Cobranza", "Administrador"]

CUENTAS_BASE = {
    "recepcion": {"perfil": "Recepción"},
    "laboratorio": {"perfil": "Laboratorio", "tecnicos": ["Técnico A", "Raúl"]},
    "ajustes": {"perfil": "Laboratorio", "tecnicos": ["Alberto", "Yon"]},
    "inge": {"perfil": "Laboratorio", "tecnicos": ["Ing. Echeverría"]},
    "gerencia": {"perfil": "Gerencia"},
    "ceo": {"perfil": "Dirección general"},
    "cobranza": {"perfil": "Cobranza"},
    "administracion": {"perfil": "Administrador"},
}

PERMISOS = {
    "ver_recepcion": "Consultar Recepción",
    "registrar_servicios": "Registrar servicios",
    "registrar_pagos_auxiliares": "Registrar pagos de auxiliares",
    "ver_laboratorio": "Consultar Laboratorio",
    "actualizar_laboratorio": "Actualizar estatus y reportes",
    "registrar_pagos_equipos": "Registrar pagos de equipos",
    "ver_gerencia": "Consultar Gerencia",
    "guardar_constancia_gerencia": "Guardar constancia y comentarios de Gerencia",
    "ver_direccion": "Consultar Dirección general",
    "ver_cobranza": "Consultar Cobranza",
    "revisar_pagos": "Confirmar o rechazar pagos",
    "ver_entrega": "Consultar Entrega",
    "registrar_entregas": "Registrar entrega y pagos recibidos",
    "ver_administracion": "Consultar Administración",
    "administrar_matriz": "Modificar matriz de permisos",
    "descargar_pdf": "Descargar reporte PDF",
}
MATRIZ_PREDETERMINADA = {
    "Recepción": ["ver_recepcion", "registrar_servicios", "registrar_pagos_auxiliares"],
    "Laboratorio": ["ver_laboratorio", "actualizar_laboratorio", "registrar_pagos_equipos"],
    "Gerencia": ["ver_gerencia", "guardar_constancia_gerencia"],
    "Dirección general": ["ver_direccion"],
    "Cobranza": ["ver_cobranza", "revisar_pagos"],
    "Administrador": list(PERMISOS.keys()),
}
PERMISO_VISTA = {
    "Recepción": "ver_recepcion", "Laboratorio": "ver_laboratorio",
    "Gerencia": "ver_gerencia", "Dirección general": "ver_direccion",
    "Cobranza": "ver_cobranza",
    "Administrador": "ver_administracion",
}

def normalizar_matriz_permisos(matriz):
    """Conserva los permisos elegidos y evita bloquear el acceso base de un perfil."""
    normalizada = {}
    for nombre in PERFILES:
        permisos = matriz.get(nombre, MATRIZ_PREDETERMINADA[nombre])
        normalizada[nombre] = [p for p in permisos if p in PERMISOS]
        permiso_vista = PERMISO_VISTA[nombre]
        if permiso_vista not in normalizada[nombre]:
            normalizada[nombre].append(permiso_vista)
    # El Administrador siempre conserva el control de la matriz y la administración.
    normalizada["Administrador"] = list(PERMISOS.keys())
    return normalizada

def cargar_matriz_permisos():
    try:
        with conectar_db() as conn:
            fila = conn.execute("SELECT contenido FROM configuracion WHERE clave='matriz_permisos'").fetchone()
        if fila:
            guardada = json.loads(fila[0])
            return normalizar_matriz_permisos(guardada)
    except Exception:
        pass
    return normalizar_matriz_permisos(MATRIZ_PREDETERMINADA)

def guardar_matriz_permisos(matriz):
    matriz = normalizar_matriz_permisos(matriz)
    contenido = json.dumps(matriz, ensure_ascii=False)
    with conectar_db() as conn:
        conn.execute(
            "INSERT INTO configuracion(clave, contenido, actualizado) VALUES('matriz_permisos', ?, CURRENT_TIMESTAMP) "
            "ON CONFLICT(clave) DO UPDATE SET contenido=excluded.contenido, actualizado=CURRENT_TIMESTAMP",
            (contenido,)
        )
MATRIZ_PERMISOS = cargar_matriz_permisos()
# Inicializa la matriz en SQLite y conserva los permisos normalizados entre ejecuciones.
guardar_matriz_permisos(MATRIZ_PERMISOS)
def tiene_permiso(permiso):
    return permiso in MATRIZ_PERMISOS.get(perfil_cuenta, [])


def obtener_usuarios_configurados():
    try:
        return dict(st.secrets.get("usuarios", {}))
    except Exception:
        return {}

def verificar_password(clave, hash_configurado):
    try:
        salt, hash_esperado = str(hash_configurado).split("$", 1)
    except ValueError:
        return False
    hash_calculado = hashlib.pbkdf2_hmac(
        "sha256", clave.encode("utf-8"), salt.encode("utf-8"), 310000
    ).hex()
    return hmac.compare_digest(hash_calculado, hash_esperado)

usuarios_configurados = obtener_usuarios_configurados()
autenticacion_activa = bool(usuarios_configurados)

try:
    entorno_silcab = str(st.secrets.get("APP_ENV", "development")).strip().lower()
except Exception:
    entorno_silcab = "development"
if entorno_silcab == "production" and not autenticacion_activa:
    st.error("SILCAB está en producción, pero no hay cuentas configuradas. Define usuarios y contraseñas en Streamlit Secrets.")
    st.stop()

with st.sidebar:
    st.markdown("""<div class="brand"><div class="brand-mark"><svg viewBox="-25 -22 380 435" role="img" aria-label="Monograma SC con contorno rosa exterior claramente separado del heptágono azul">
  <defs>
    <linearGradient id="silcabFrame" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#102A45"/>
      <stop offset="1" stop-color="#3698D4"/>
    </linearGradient>
    <clipPath id="silcabWeaveSidebar"><rect x="142" y="148" width="48" height="58"/></clipPath>
  </defs>
  <path d="M150 8 L276 8 L328 132 L296 286 L150 382 L34 286 L2 132 Z"
        transform="translate(-19.8 -23.4) scale(1.12)"
        fill="none" stroke="#E84F9D" stroke-width="3.5" stroke-linejoin="miter"/>
  <path d="M150 8 L276 8 L328 132 L296 286 L150 382 L34 286 L2 132 Z"
        fill="none" stroke="url(#silcabFrame)" stroke-width="13" stroke-linejoin="miter"/>
  <path d="M150 27 L265 27 L312 135 L284 278 L150 362 L46 278 L16 135 Z"
        fill="none" stroke="#F6B5D5" stroke-width="2.5" opacity=".9" stroke-linejoin="miter"/>
  <g font-family="Arial, Helvetica, sans-serif" font-weight="800" isolation="isolate">
    <text x="139" y="286" font-size="166" fill="#29C5FF" letter-spacing="-12">C</text>
    <text x="82" y="222" font-size="184" fill="#E84F9D" letter-spacing="-15">S</text>
    <text x="139" y="286" font-size="166" fill="#29C5FF" letter-spacing="-12" clip-path="url(#silcabWeaveSidebar)" style="mix-blend-mode:multiply">C</text>
  </g>
</svg></div><div><span class="brand-name">SILCAB</span><span class="brand-sub">SISTEMA DE GESTIÓN<br>Y CONTROL DE SERVICIOS</span></div></div>""", unsafe_allow_html=True)
    st.markdown("### Acceso")
    if autenticacion_activa:
        if st.session_state.get("silcab_usuario") not in usuarios_configurados:
            st.session_state.pop("silcab_usuario", None)
            with st.form("silcab_login"):
                customers_disponibles = sorted(usuarios_configurados.keys())
                usuario_login = st.selectbox("Customer", options=customers_disponibles, index=None, placeholder="Customer", key="login_customer")
                clave_login = st.text_input("Key Access", type="password", placeholder="Key Access", autocomplete="current-password")
                ingresar = st.form_submit_button("Ingresar", type="primary", use_container_width=True)
            if ingresar:
                cuenta = usuarios_configurados.get(usuario_login.strip(), {}) if usuario_login else {}
                hash_configurado = str(cuenta.get("password_hash", ""))
                perfil_login = cuenta.get("perfil", CUENTAS_BASE.get(usuario_login.strip().lower(), {}).get("perfil")) if usuario_login else None
                if hash_configurado and verificar_password(clave_login, hash_configurado) and perfil_login in PERFILES:
                    tecnicos_cuenta = cuenta.get("tecnicos", CUENTAS_BASE.get(usuario_login.strip().lower(), {}).get("tecnicos", []))
                    tecnico_unico = str(cuenta.get("tecnico", "")).strip()
                    if tecnico_unico and not tecnicos_cuenta:
                        tecnicos_cuenta = [tecnico_unico]
                    if perfil_login == "Laboratorio" and not tecnicos_cuenta:
                        st.error("La cuenta de Laboratorio requiere el campo tecnicos en la configuración.")
                    else:
                        st.session_state["silcab_usuario"] = usuario_login.strip()
                        st.rerun()
                else:
                    st.error("Customer o Key incorrectos.")
            st.info("Acceso protegido por Customer y Key.")
            st.stop()
        usuario_actual = st.session_state["silcab_usuario"]
        cuenta_actual = usuarios_configurados[usuario_actual]
        perfil_cuenta = cuenta_actual.get("perfil", CUENTAS_BASE.get(usuario_actual.lower(), {}).get("perfil"))
        tecnicos_usuario = list(cuenta_actual.get("tecnicos", CUENTAS_BASE.get(usuario_actual.lower(), {}).get("tecnicos", [])))
        tecnico_unico = str(cuenta_actual.get("tecnico", "")).strip()
        if tecnico_unico and not tecnicos_usuario:
            tecnicos_usuario = [tecnico_unico]
        if usuario_actual == "laboratorio" and not tecnicos_usuario:
            tecnicos_usuario = ["Técnico A", "Raúl"]
        elif usuario_actual == "ajustes" and not tecnicos_usuario:
            tecnicos_usuario = ["Alberto", "Yon"]
        elif usuario_actual == "inge" and not tecnicos_usuario:
            tecnicos_usuario = ["Ing. Echeverría"]
        st.write(f"**Customer:** {usuario_actual}")
        st.caption(f"Perfil: {perfil_cuenta}")
        areas_disponibles = [perfil_cuenta]
        if "ver_entrega" in MATRIZ_PERMISOS.get(perfil_cuenta, []):
            areas_disponibles.append("Entrega")
        perfil = st.selectbox("Acceso habilitado", areas_disponibles, key="silcab_area_activa")
        if perfil_cuenta == "Laboratorio":
            st.caption("Personal asociado: " + ", ".join(tecnicos_usuario))
        if st.button("Exit", use_container_width=True, key="silcab_exit", type="secondary"):
            st.session_state.pop("silcab_usuario", None)
            st.rerun()
    elif not autenticacion_activa:
        perfil = st.selectbox("Vista de demostración", PERFILES)
        perfil_cuenta = perfil
        tecnicos_usuario = []
        areas_disponibles = [perfil_cuenta]
        if "ver_entrega" in MATRIZ_PERMISOS.get(perfil_cuenta, []):
            areas_disponibles.append("Entrega")
        perfil = st.selectbox("Acceso habilitado", areas_disponibles, key="silcab_area_activa_demo")
        st.warning("Modo demostración: no hay autenticación activa. Configura usuarios en Streamlit Secrets para proteger los accesos.")


# En móviles la barra lateral inicia cerrada. Mostrar el acceso en el área
# principal evita una pantalla vacía antes de iniciar sesión.
if autenticacion_activa and st.session_state.get("silcab_usuario") not in usuarios_configurados:
    st.session_state.pop("silcab_usuario", None)
    st.markdown("""
    <div style="background:linear-gradient(110deg,#092B50,#123B78);padding:18px;border-radius:16px;text-align:center;margin:8px 0 20px;min-height:38vh;display:flex;flex-direction:column;align-items:center;justify-content:center;">
      <svg viewBox="-25 -22 380 435" role="img" aria-label="Logo SILCAB" style="width:88px;height:88px;display:block;margin:0 auto 8px;">
        <defs>
          <linearGradient id="silcabFrameMobile" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#102A45"/><stop offset="1" stop-color="#3698D4"/></linearGradient>
          <clipPath id="silcabWeaveMobile"><rect x="142" y="148" width="48" height="58"/></clipPath>
        </defs>
        <path d="M150 8 L276 8 L328 132 L296 286 L150 382 L34 286 L2 132 Z" transform="translate(-19.8 -23.4) scale(1.12)" fill="none" stroke="#E84F9D" stroke-width="3.5" stroke-linejoin="miter"/>
        <path d="M150 8 L276 8 L328 132 L296 286 L150 382 L34 286 L2 132 Z" fill="none" stroke="url(#silcabFrameMobile)" stroke-width="13" stroke-linejoin="miter"/>
        <path d="M150 27 L265 27 L312 135 L284 278 L150 362 L46 278 L16 135 Z" fill="none" stroke="#F6B5D5" stroke-width="2.5" opacity=".9" stroke-linejoin="miter"/>
        <g font-family="Arial, Helvetica, sans-serif" font-weight="800" isolation="isolate">
          <text x="139" y="286" font-size="166" fill="#29C5FF" letter-spacing="-12">C</text>
          <text x="82" y="222" font-size="184" fill="#E84F9D" letter-spacing="-15">S</text>
          <text x="139" y="286" font-size="166" fill="#29C5FF" letter-spacing="-12" clip-path="url(#silcabWeaveMobile)" style="mix-blend-mode:multiply">C</text>
        </g>
      </svg>
      <div style="font-size:30px;font-weight:900;letter-spacing:4px;color:#FFFFFF;">SILCAB</div>
      <div style="font-size:12px;font-weight:700;letter-spacing:1px;color:#D9EFFB;">SISTEMA DE GESTIÓN Y CONTROL DE SERVICIOS</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("### Acceso")
    with st.form("silcab_login_main"):
        customers_disponibles = sorted(usuarios_configurados.keys())
        usuario_login = st.selectbox("Customer", options=customers_disponibles, index=None, placeholder="Customer", key="login_customer")
        clave_login = st.text_input("Key Access", type="password", placeholder="Key Access", autocomplete="current-password")
        ingresar = st.form_submit_button("Ingresar", type="primary", use_container_width=True)
    if ingresar:
        cuenta = usuarios_configurados.get(usuario_login.strip(), {}) if usuario_login else {}
        hash_configurado = str(cuenta.get("password_hash", ""))
        perfil_login = cuenta.get("perfil", CUENTAS_BASE.get(usuario_login.strip().lower(), {}).get("perfil")) if usuario_login else None
        if hash_configurado and verificar_password(clave_login, hash_configurado) and perfil_login in PERFILES:
            tecnicos_cuenta = cuenta.get("tecnicos", CUENTAS_BASE.get(usuario_login.strip().lower(), {}).get("tecnicos", []))
            tecnico_unico = str(cuenta.get("tecnico", "")).strip()
            if tecnico_unico and not tecnicos_cuenta:
                tecnicos_cuenta = [tecnico_unico]
            if perfil_login == "Laboratorio" and not tecnicos_cuenta:
                st.error("La cuenta de Laboratorio requiere el campo tecnicos en la configuración.")
            else:
                st.session_state["silcab_usuario"] = usuario_login.strip()
                st.rerun()
        else:
            st.error("Customer o Key incorrectos.")
    st.info("Acceso protegido por Customer y Key.")
    st.stop()

permiso_vista_activa = "ver_entrega" if perfil == "Entrega" else PERMISO_VISTA.get(perfil_cuenta, "")
if not tiene_permiso(permiso_vista_activa):
    st.error("Tu cuenta no tiene autorización para consultar este acceso. Solicita al Administrador que revise la matriz de permisos.")
    st.stop()

st.markdown(f"""
<div class="hero">
  <div style="font-size:11px;letter-spacing:2.5px;color:#BBDDF4;font-weight:800">PLATAFORMA DE GESTIÓN</div>
  <div class="hero-brand"><svg viewBox="-25 -22 380 435" role="img" aria-label="Monograma SC con contorno rosa exterior claramente separado del heptágono azul">
  <defs>
    <linearGradient id="silcabFrame" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#102A45"/>
      <stop offset="1" stop-color="#3698D4"/>
    </linearGradient>
    <clipPath id="silcabWeaveHero"><rect x="142" y="148" width="48" height="58"/></clipPath>
  </defs>
  <path d="M150 8 L276 8 L328 132 L296 286 L150 382 L34 286 L2 132 Z"
        transform="translate(-19.8 -23.4) scale(1.12)"
        fill="none" stroke="#E84F9D" stroke-width="3.5" stroke-linejoin="miter"/>
  <path d="M150 8 L276 8 L328 132 L296 286 L150 382 L34 286 L2 132 Z"
        fill="none" stroke="url(#silcabFrame)" stroke-width="13" stroke-linejoin="miter"/>
  <path d="M150 27 L265 27 L312 135 L284 278 L150 362 L46 278 L16 135 Z"
        fill="none" stroke="#F6B5D5" stroke-width="2.5" opacity=".9" stroke-linejoin="miter"/>
  <g font-family="Arial, Helvetica, sans-serif" font-weight="800" isolation="isolate">
    <text x="139" y="286" font-size="166" fill="#29C5FF" letter-spacing="-12">C</text>
    <text x="82" y="222" font-size="184" fill="#E84F9D" letter-spacing="-15">S</text>
    <text x="139" y="286" font-size="166" fill="#29C5FF" letter-spacing="-12" clip-path="url(#silcabWeaveHero)" style="mix-blend-mode:multiply">C</text>
  </g>
</svg></div>
  <div class="hero-title"><span>SILCAB</span></div>
  <div class="hero-ornament"><span></span><i></i><span></span></div>
  <p>Control y seguimiento de servicios · Registro · Asignación automática · Laboratorio · Supervisión · Historial</p>
</div>
""", unsafe_allow_html=True)

def header(kicker, title, desc=""):
    st.markdown(f'<div class="section-kicker">{kicker}</div><h2 style="margin-top:0">{title}</h2><p class="small-muted">{desc}</p>', unsafe_allow_html=True)

def kpis(items):
    cols = st.columns(len(items))
    for col, (label, value, delta) in zip(cols, items):
        col.metric(label, value, delta)

servicios_aux = ["Reparación sencilla", "Reparación especializada", "Mantenimiento preventivo", "Mantenimiento correctivo", "Ajustes", "Cambio de tubo"]
servicios_equipo = ["Reparación sencilla", "Reparación especializada", "Mantenimiento preventivo", "Mantenimiento correctivo", "Calibraciones", "Actualizaciones"]

def asignar_tecnico(categoria, servicio):
    """Asigna una persona concreta y distribuye las asignaciones según los porcentajes."""
    if categoria == "Equipo audiológico":
        candidatos = [("Ing. Echeverría", 60), ("Raúl", 40)]
    elif servicio == "Cambio de tubo":
        candidatos = [("Alberto", 50), ("Yon", 50)]
    else:
        candidatos = [("Técnico A", 60), ("Raúl", 40)]

    conteos = st.session_state.conteo_asignaciones
    # Se elige al técnico con menor carga relativa respecto de su porcentaje.
    tecnico, porcentaje = min(
        candidatos,
        key=lambda item: conteos.get(item[0], 0) / item[1]
    )
    conteos[tecnico] = conteos.get(tecnico, 0) + 1
    return tecnico, porcentaje

servicios_demo = pd.DataFrame([
    ["SRV-2028-001", "Cliente de ejemplo", "Auxiliar auditivo", "Reparación sencilla", "Técnico A", "En diagnóstico"],
    ["SRV-2028-002", "Clínica demostración", "Equipo audiológico", "Calibraciones", "Ing. Echeverría", "En calibración"],
    ["SRV-2028-003", "Cliente de ejemplo 2", "Auxiliar auditivo", "Cambio de tubo", "Alberto", "En ejecución"],
], columns=["Código", "Cliente", "Categoría", "Servicio", "Técnico", "Estatus"])

def resumen_pagos(registro):
    movimientos = registro.get("Pagos", [])
    confirmados = sum(float(p.get("Importe", 0)) for p in movimientos if p.get("Confirmación") == "Confirmado")
    pagos_en_espera = sum(float(p.get("Importe", 0)) for p in movimientos if p.get("Confirmación") == "En espera de revisión")
    rechazados = sum(float(p.get("Importe", 0)) for p in movimientos if p.get("Confirmación") == "Rechazado")
    precio = float(registro.get("Precio", 0) or 0)
    balance = max(precio - confirmados, 0)
    estatus = "No pagado" if confirmados <= 0 else ("Pago parcial" if balance > 0 else "Liquidado")
    return confirmados, pagos_en_espera, rechazados, balance, estatus

def generar_reporte_pdf(registros):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=landscape(letter),
        rightMargin=14*mm, leftMargin=14*mm,
        topMargin=14*mm, bottomMargin=14*mm
    )
    styles = getSampleStyleSheet()
    titulo = ParagraphStyle(
        "TituloSILCAB", parent=styles["Title"], alignment=TA_CENTER,
        textColor=colors.HexColor(ROYAL), fontSize=18, leading=22,
        spaceAfter=5*mm
    )
    subtitulo = ParagraphStyle(
        "SubtituloSILCAB", parent=styles["Normal"], alignment=TA_CENTER,
        textColor=colors.HexColor("#526477"), fontSize=9, leading=12,
        spaceAfter=6*mm
    )
    etiqueta = ParagraphStyle(
        "EtiquetaServicio", parent=styles["Heading2"],
        textColor=colors.HexColor(ROYAL), fontSize=11, leading=14,
        spaceBefore=2*mm, spaceAfter=2*mm
    )
    celda = ParagraphStyle(
        "CeldaServicio", parent=styles["BodyText"],
        fontSize=8, leading=10, textColor=colors.HexColor(NAVY)
    )
    elementos = [
        Paragraph("SILCAB", titulo),
        Paragraph("REPORTE GENERAL DE SERVICIOS", subtitulo),
        Paragraph(
            f"Fecha de generación: {date.today().strftime('%d/%m/%Y')} "
            f" · Total de servicios registrados: {len(registros)}",
            subtitulo
        )
    ]
    if not registros:
        elementos.append(Paragraph("No hay servicios registrados.", styles["Normal"]))
    else:
        for indice, registro in enumerate(registros):
            elementos.append(Paragraph(
                f"Servicio {indice + 1} · {escape(str(registro.get('Código', 'Sin código')))}",
                etiqueta
            ))
            campos = [
                ("Cliente", "Cliente"),
                ("Correo", "Correo"),
                ("Contacto", "Contacto"),
                ("Empresa", "Empresa"),
                ("Categoría", "Categoría"),
                ("Equipo / auxiliar", "Equipo"),
                ("Número de serie", "Número de serie"),
                ("Servicio solicitado", "Servicio"),
                ("Técnico asignado", "Técnico asignado"),
                ("Estatus", "Estatus"),
                ("Precio", "Precio"),
                ("Estatus de entrega", "Estatus de entrega"),
                ("Estatus de pago", "Estatus de pago"),
                ("Periodo de entrega", "Periodo de entrega"),
                ("Recibido por", "Recibido por"),
                ("Empresa que realiza el servicio", "Empresa que realiza el servicio"),
                ("Reporte de revisión de ingreso", "Reporte de ingreso"),
            ]
            filas = []
            for etiqueta_campo, clave in campos:
                valor = registro.get(clave, "")
                if clave == "Precio":
                    try:
                        valor = f"$ {float(valor):,.2f} MXN"
                    except (TypeError, ValueError):
                        valor = str(valor or "—")
                valor = escape(str(valor if valor not in (None, "") else "—")).replace("\n", "<br/>")
                filas.append([
                    Paragraph(f"<b>{escape(etiqueta_campo)}</b>", celda),
                    Paragraph(valor, celda)
                ])
            tabla = Table(filas, colWidths=[62*mm, 188*mm], repeatRows=0, hAlign="LEFT")
            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF4FC")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor(NAVY)),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C9D7E3")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            elementos.extend([tabla, Spacer(1, 5*mm)])
    doc.build(elementos)
    buffer.seek(0)
    return buffer.getvalue()


if perfil == "Recepción":
    header("RECEPCIÓN", "Recepción de servicios", "Registro del cliente, equipo y servicio solicitado. El sistema propone al técnico conforme a las reglas configuradas.")
    registros_recepcion = st.session_state.servicios_registrados
    total_registrados = len(registros_recepcion)
    sin_tecnico = sum(not str(r.get("Técnico asignado", "")).strip() for r in registros_recepcion)
    en_ejecucion = sum(r.get("Estatus") not in ("Terminado", "Entregado") for r in registros_recepcion)
    kpis([("Servicios registrados", total_registrados, "Base compartida"), ("Sin técnico asignado", sin_tecnico, "Requieren asignación"), ("En ejecución", en_ejecucion, "Servicios activos")])
    st.markdown("### Registrar un nuevo servicio")
    if tiene_permiso("registrar_servicios"):
      with st.form("form_recepcion", border=True):
          c1, c2 = st.columns(2)
          with c1:
              cliente = st.text_input("Nombre del cliente *", placeholder="Nombre completo")
              correo = st.text_input("Correo electrónico", placeholder="cliente@correo.com")
              contacto = st.text_input("Contacto", placeholder="Teléfono")
              empresa_cliente = st.text_input("Empresa del cliente", placeholder="Razón social")
              categoria = st.selectbox("Categoría del equipo", ["Auxiliares auditivos", "Equipo audiológico"])
              equipo = st.text_input("Equipo / auxiliar", placeholder="Marca y modelo")
          with c2:
              serial = st.text_input("Número de serie", placeholder="Número de serie")
              opciones = servicios_aux if categoria == "Auxiliares auditivos" else servicios_equipo
              servicio = st.selectbox("Servicio solicitado", opciones)
              precio = st.number_input("Precio", min_value=0.0, step=100.0, format="%.2f")
              entrega = st.text_input("Periodo de entrega", placeholder="Anota el plazo")
              recibido = st.text_input("Recibido por", placeholder="Nombre del empleado")
              empresa_servicio = st.text_input("Empresa que realiza el servicio", placeholder="Empresa responsable")
          revision = st.text_area("Reporte de revisión de ingreso", placeholder="Condiciones físicas, pruebas iniciales, accesorios recibidos y observaciones...", height=110)
          st.caption("Al registrar el servicio, el sistema seleccionará un técnico conforme a las reglas y a la distribución acumulada.")
          submitted = st.form_submit_button("Registrar servicio y asignar técnico", type="primary", use_container_width=True)
          if submitted:
              if not cliente.strip():
                  st.error("Captura el nombre del cliente para registrar el servicio.")
              else:
                  tecnico, porcentaje = asignar_tecnico(categoria, servicio)
                  codigo = f"SRV-2028-{st.session_state.siguiente_codigo:03d}"
                  st.session_state.siguiente_codigo += 1
                  registro = {
                      "Código": codigo,
                      "Cliente": cliente.strip(),
                      "Categoría": categoria,
                      "Equipo": equipo,
                      "Número de serie": serial,
                      "Servicio": servicio,
                      "Técnico asignado": tecnico,
                      "Regla aplicada": f"{porcentaje}%",
                      "Estatus": "Por asignar",
                      "Correo": correo,
                      "Contacto": contacto,
                      "Empresa": empresa_cliente,
                      "Reporte de ingreso": revision,
                      "Precio": precio,
                      "Estatus de entrega": "No entregado",
                      "Estatus de pago": "No pagado",
                      "Pagos": [],
                      "Periodo de entrega": entrega,
                      "Recibido por": recibido,
                      "Empresa que realiza el servicio": empresa_servicio,
                  }
                  guardar_registro(registro)
                  st.session_state.servicios_registrados = cargar_registros()
                  st.session_state.ultimo_registro = registro
  
    else:
        st.info("Tu perfil puede consultar Recepción, pero no tiene permiso para registrar servicios.")
    if "ultimo_registro" in st.session_state:
        ultimo = st.session_state.ultimo_registro
        st.markdown(
            f"""
            <div style="background:#FFFFFF;border:1px solid #B9D9EF;border-left:6px solid {BLUE};
                        border-radius:12px;padding:18px 20px;margin:14px 0;">
              <div style="font-size:11px;letter-spacing:1px;font-weight:800;color:{MID};">SERVICIO REGISTRADO</div>
              <div style="font-size:22px;font-weight:800;color:{NAVY};margin:5px 0 12px;">{ultimo["Código"]}</div>
              <div style="color:#243B53;"><b>Cliente:</b> {ultimo["Cliente"]}</div>
              <div style="color:#243B53;"><b>Servicio:</b> {ultimo["Servicio"]}</div>
              <div style="color:#243B53;"><b>Técnico asignado:</b> <span style="font-size:18px;font-weight:800;color:{ROYAL};">{ultimo["Técnico asignado"]}</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    header("CONSULTA", "Servicios recientes")
    if st.session_state.servicios_registrados:
        tabla_registros = pd.DataFrame(st.session_state.servicios_registrados)
        st.dataframe(
            tabla_registros[["Código", "Cliente", "Categoría", "Servicio", "Técnico asignado", "Estatus"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Todavía no hay servicios registrados.")

    st.markdown("### Registrar pago recibido en recepción")
    pagos_recepcion = [r for r in st.session_state.servicios_registrados if r.get("Categoría") == "Auxiliares auditivos"]
    if pagos_recepcion:
        codigo_pago = st.selectbox("Servicio de auxiliar auditivo", [r["Código"] for r in pagos_recepcion], key="recepcion_codigo_pago")
        registro_pago = next(r for r in pagos_recepcion if r["Código"] == codigo_pago)
        confirmado, revision, rechazado, balance, estatus = resumen_pagos(registro_pago)
        st.write(f"Precio: $ {float(registro_pago.get('Precio', 0)):,.2f} · Pagos confirmados: $ {confirmado:,.2f} · Balance: $ {balance:,.2f}")
        if tiene_permiso("registrar_pagos_auxiliares"):
          with st.form("form_pago_recepcion", border=True):
              importe = st.number_input("Importe recibido", min_value=0.01, step=100.0, format="%.2f")
              metodo = st.selectbox("Método de pago", ["Efectivo", "Transferencia", "Tarjeta", "Otro"])
              fecha = st.date_input("Fecha de recepción", value=date.today())
              referencia = st.text_input("Referencia de operación")
              receptor = st.text_input("Nombre de quien recibe")
              comprobante = st.text_input("Nombre o referencia del comprobante")
              guardar = st.form_submit_button("Registrar pago recibido", type="primary", use_container_width=True)
              if guardar:
                  if importe > balance:
                      st.error("El importe supera el balance por cubrir calculado sobre pagos confirmados.")
                  elif not receptor.strip():
                      st.error("Indica quién recibió el pago.")
                  else:
                      pago = {"Folio de pago": f"PAG-{st.session_state.siguiente_pago:04d}", "Importe": float(importe), "Método": metodo, "Fecha": fecha.isoformat(), "Referencia": referencia.strip(), "Recibido por": receptor.strip(), "Comprobante": comprobante.strip(), "Registrado desde": "Recepción", "Confirmación": "En espera de revisión", "Observaciones de Cobranza": ""}
                      st.session_state.siguiente_pago += 1
                      registro_pago.setdefault("Pagos", []).append(pago)
                      guardar_registro(registro_pago)
                      st.success(f"Pago {pago['Folio de pago']} registrado para revisión de Cobranza.")
        else:
            st.info("Tu perfil no tiene permiso para registrar pagos de auxiliares.")
    else:
        st.info("No hay servicios de auxiliares auditivos registrados para capturar pagos.")

elif perfil == "Laboratorio":
    header("LABORATORIO", "Bandeja de laboratorio", "Servicios asignados al personal técnico. La información procede de los registros de Recepción.")
    registros_lab = st.session_state.servicios_registrados
    if registros_lab:
        tecnicos = sorted({r.get("Técnico asignado", "") for r in registros_lab if r.get("Técnico asignado")})
        if autenticacion_activa:
            tecnicos_actuales = tecnicos_usuario
            st.caption("Cuenta técnica: " + ", ".join(tecnicos_actuales))
        else:
            tecnicos_actuales = [st.selectbox("Técnico (demostración)", tecnicos)]
        asignados = [r for r in registros_lab if r.get("Técnico asignado") in tecnicos_actuales]
        kpis([("Asignados", len(asignados), "Registros reales"), ("En proceso", sum(r.get("Estatus") not in ("Terminado", "Entregado") for r in asignados), "Activos"), ("Terminados", sum(r.get("Estatus") == "Terminado" for r in asignados), "Cerrados")])
        st.markdown("### Incidencias registradas")
        incidencias_lab = pd.DataFrame([{"Código": r.get("Código"), "Cliente": r.get("Cliente"), "Equipo": r.get("Equipo"), "Incidencia registrada": r.get("Incidencia registrada", "") or "—", "Estatus": r.get("Estatus")} for r in asignados])
        st.dataframe(incidencias_lab, use_container_width=True, hide_index=True)
        opciones_reg = {f'{r.get("Código")} · {r.get("Cliente")} · {r.get("Servicio")}': r for r in asignados}
        if opciones_reg:
            seleccion = st.selectbox("Servicio asignado", list(opciones_reg), key="lab_servicio")
            registro_lab = opciones_reg[seleccion]
            with st.container(border=True):
                st.markdown("**Datos del servicio**")
                for campo in ["Código", "Cliente", "Categoría", "Equipo", "Número de serie", "Servicio", "Reporte de ingreso", "Periodo de entrega", "Recibido por", "Empresa que realiza el servicio", "Técnico asignado"]:
                    st.write(f'**{campo}:** {registro_lab.get(campo) or "—"}')
            estatuses = ["Recibido", "En diagnóstico", "En reparación", "En espera de refacciones", "En mantenimiento", "En calibración", "En pruebas", "Terminado"]
            estatus_actual = registro_lab.get("Estatus", "Recibido")
            if estatus_actual not in estatuses:
                estatuses.insert(0, estatus_actual)
            nuevo_estatus = st.selectbox("Estatus del servicio", estatuses, index=estatuses.index(estatus_actual), key=f'estatus_{registro_lab["Código"]}')
            with st.form(f'form_reportes_{registro_lab["Código"]}', border=True):
                reporte_inicial = st.text_area("Reporte inicial", value=registro_lab.get("Reporte inicial", ""), height=100)
                reporte_progresion = st.text_area("Reporte de progresión", value=registro_lab.get("Reporte de progresión", ""), height=100)
                reporte_cierre = st.text_area("Reporte de cierre", value=registro_lab.get("Reporte de cierre", ""), height=100)
                especificaciones = st.text_area("Especificaciones del servicio", value=registro_lab.get("Especificaciones", ""), height=100)
                comentarios = st.text_area("Comentarios generales", value=registro_lab.get("Comentarios laboratorio", ""))
                incidencia = st.text_area("Incidencia registrada", value=registro_lab.get("Incidencia registrada", ""), height=100, help="Describe fallas, retrasos, falta de refacciones, riesgos o cualquier situación que requiera seguimiento de Gerencia.")
                guardar_lab = st.form_submit_button("Guardar actualización del servicio", type="primary", use_container_width=True, disabled=not tiene_permiso("actualizar_laboratorio"))
                if guardar_lab and tiene_permiso("actualizar_laboratorio"):
                    registro_lab.update({"Estatus": nuevo_estatus, "Reporte inicial": reporte_inicial, "Reporte de progresión": reporte_progresion, "Reporte de cierre": reporte_cierre, "Especificaciones": especificaciones, "Comentarios laboratorio": comentarios, "Incidencia registrada": incidencia.strip()})
                    guardar_registro(registro_lab)
                    st.success("La actualización quedó guardada y estará disponible en las demás vistas.")
                    st.rerun()
        else:
            st.info("Este técnico todavía no tiene servicios asignados.")
    else:
        kpis([("Asignados", 0, "Sin registros")])
        st.info("No hay servicios registrados para asignación.")
    st.markdown("### Registrar pago recibido por técnico")
    pagos_tecnico = [r for r in st.session_state.servicios_registrados if r.get("Categoría") == "Equipo audiológico"]
    if pagos_tecnico:
        codigo_tecnico = st.selectbox("Servicio de equipo audiológico", [r["Código"] for r in pagos_tecnico], key="laboratorio_codigo_pago")
        registro_tecnico = next(r for r in pagos_tecnico if r["Código"] == codigo_tecnico)
        confirmado, revision, rechazado, balance, estatus = resumen_pagos(registro_tecnico)
        st.write(f"Precio: $ {float(registro_tecnico.get('Precio', 0)):,.2f} · Pagos confirmados: $ {confirmado:,.2f} · Balance: $ {balance:,.2f}")
        if tiene_permiso("registrar_pagos_equipos"):
          with st.form("form_pago_tecnico", border=True):
              importe = st.number_input("Importe recibido", min_value=0.01, step=100.0, format="%.2f")
              metodo = st.selectbox("Método de pago", ["Efectivo", "Transferencia", "Tarjeta", "Otro"])
              fecha = st.date_input("Fecha de recepción", value=date.today())
              referencia = st.text_input("Referencia de operación")
              receptor = st.text_input("Nombre del técnico que recibe")
              comprobante = st.text_input("Nombre o referencia del comprobante")
              guardar = st.form_submit_button("Registrar pago recibido", type="primary", use_container_width=True)
              if guardar:
                  if importe > balance:
                      st.error("El importe supera el balance por cubrir calculado sobre pagos confirmados.")
                  elif not receptor.strip():
                      st.error("Indica quién recibió el pago.")
                  else:
                      pago = {"Folio de pago": f"PAG-{st.session_state.siguiente_pago:04d}", "Importe": float(importe), "Método": metodo, "Fecha": fecha.isoformat(), "Referencia": referencia.strip(), "Recibido por": receptor.strip(), "Comprobante": comprobante.strip(), "Registrado desde": "Laboratorio", "Confirmación": "En espera de revisión", "Observaciones de Cobranza": ""}
                      registro_tecnico.setdefault("Pagos", []).append(pago)
                      guardar_registro(registro_tecnico)
                      st.success(f"Pago {pago['Folio de pago']} registrado para revisión de Cobranza.")
        else:
            st.info("Tu perfil no tiene permiso para registrar pagos de equipos.")
    else:
        st.info("No hay servicios de equipo audiológico registrados para capturar pagos.")

elif perfil == "Gerencia":
    header("GERENCIA", "Asignaciones y supervisión", "Consulta todos los servicios registrados y su técnico responsable.")
    registros_gerencia = st.session_state.servicios_registrados
    kpis([("Servicios registrados", len(registros_gerencia), "Base compartida"), ("En ejecución", sum(r.get("Estatus") not in ("Terminado", "Entregado") for r in registros_gerencia), "Activos"), ("Terminados", sum(r.get("Estatus") == "Terminado" for r in registros_gerencia), "Cerrados")])
    if registros_gerencia:
        tabla_gerencia = pd.DataFrame(registros_gerencia)
        columnas = [c for c in ["Código", "Cliente", "Categoría", "Servicio", "Técnico asignado", "Estatus", "Incidencia registrada", "Periodo de entrega"] if c in tabla_gerencia.columns]
        st.dataframe(tabla_gerencia[columnas], use_container_width=True, hide_index=True)
        codigo_gerencia = st.selectbox("Consultar asignación", [r["Código"] for r in registros_gerencia], key="gerencia_codigo")
        detalle = next(r for r in registros_gerencia if r["Código"] == codigo_gerencia)
        with st.container(border=True):
            for campo in ["Código", "Cliente", "Empresa", "Categoría", "Equipo", "Número de serie", "Servicio", "Técnico asignado", "Estatus", "Incidencia registrada", "Reporte de ingreso", "Reporte inicial", "Reporte de progresión", "Reporte de cierre", "Periodo de entrega"]:
                st.write(f'**{campo}:** {detalle.get(campo) or "—"}')
            constancia_gerencia = st.checkbox("He revisado este registro y estoy enterado.", value=bool(detalle.get("Constancia Gerencia", False)), key=f'ack_gerencia_{codigo_gerencia}', disabled=not tiene_permiso("guardar_constancia_gerencia"))
            comentario = st.text_area("Comentarios de Gerencia", value=detalle.get("Comentarios Gerencia", ""), key=f'comentario_gerencia_{codigo_gerencia}', disabled=not tiene_permiso("guardar_constancia_gerencia"))
            if st.button("Guardar comentarios de Gerencia", type="primary", key=f'guardar_gerencia_{codigo_gerencia}', disabled=not tiene_permiso("guardar_constancia_gerencia")) and tiene_permiso("guardar_constancia_gerencia"):
                detalle["Constancia Gerencia"] = constancia_gerencia
                detalle["Comentarios Gerencia"] = comentario
                guardar_registro(detalle)
                st.success("Constancia y comentario guardados.")
    else:
        st.info("No hay servicios registrados para consulta.")

elif perfil == "Dirección general":
    header("DIRECCIÓN GENERAL", "Consulta general de servicios", "Indicadores operativos y acumulados financieros calculados desde los registros compartidos.")
    registros_direccion = st.session_state.servicios_registrados
    kpis([("Servicios totales", len(registros_direccion), "Base compartida"), ("Terminados", sum(r.get("Estatus") == "Terminado" for r in registros_direccion), "Cerrados"), ("En ejecución", sum(r.get("Estatus") not in ("Terminado", "Entregado") for r in registros_direccion), "Activos")])
    total_precios = sum(float(r.get("Precio", 0) or 0) for r in registros_direccion)
    total_confirmado = total_revision = total_rechazado = total_balance = 0.0
    filas_resumen_pago = []
    for reg in registros_direccion:
        confirmado, revision, rechazado, balance, estatus_pago = resumen_pagos(reg)
        total_confirmado += confirmado
        total_revision += revision
        total_rechazado += rechazado
        total_balance += balance
        filas_resumen_pago.append({"Código": reg.get("Código"), "Cliente": reg.get("Cliente"), "Importe del servicio": float(reg.get("Precio", 0) or 0), "Pagos confirmados": confirmado, "Pagos en revisión": revision, "Pagos rechazados": rechazado, "Balance": balance, "Estatus de pago": estatus_pago})
    st.markdown("### Acumulados financieros")
    kpis([("Importe total de servicios", f"$ {total_precios:,.2f}", "MXN"), ("Pagos recibidos y confirmados", f"$ {total_confirmado:,.2f}", "MXN"), ("Pagos en revisión", f"$ {total_revision:,.2f}", "MXN"), ("Balance por cubrir", f"$ {total_balance:,.2f}", "MXN")])
    st.markdown("#### Resumen acumulado por servicio")
    if filas_resumen_pago:
        st.dataframe(pd.DataFrame(filas_resumen_pago), use_container_width=True, hide_index=True)
    st.markdown("#### Concentrado general de pagos")
    resumen_general = pd.DataFrame([
        {"Concepto": "Importe total de servicios", "Acumulado": total_precios},
        {"Concepto": "Pagos confirmados", "Acumulado": total_confirmado},
        {"Concepto": "Pagos en revisión", "Acumulado": total_revision},
        {"Concepto": "Pagos rechazados", "Acumulado": total_rechazado},
        {"Concepto": "Balance por cubrir", "Acumulado": total_balance},
    ])
    st.dataframe(resumen_general, use_container_width=True, hide_index=True)
    if registros_direccion:
        df_direccion = pd.DataFrame(registros_direccion)
        columnas = [c for c in ["Código", "Cliente", "Categoría", "Servicio", "Técnico asignado", "Estatus", "Precio", "Estatus de entrega", "Estatus de pago"] if c in df_direccion.columns]
        st.markdown("### Relación general de servicios")
        st.dataframe(df_direccion[columnas], use_container_width=True, hide_index=True)
        codigo_dir = st.selectbox("Consultar servicio", [r["Código"] for r in registros_direccion], key="direccion_codigo")
        detalle_dir = next(r for r in registros_direccion if r["Código"] == codigo_dir)
        with st.expander(f'Detalle del servicio {codigo_dir}', expanded=True):
            for campo in ["Cliente", "Equipo", "Número de serie", "Servicio", "Técnico asignado", "Estatus", "Incidencia registrada", "Reporte de ingreso", "Reporte inicial", "Reporte de progresión", "Reporte de cierre"]:
                st.write(f'**{campo}:** {detalle_dir.get(campo) or "—"}')
    else:
        st.info("No hay servicios registrados para consulta.")
    st.caption("Vista de consulta; los cambios operativos se realizan desde el área responsable.")

elif perfil == "Cobranza":
    header("COBRANZA", "Revisión y conciliación de pagos", "Consulta pagos y confirma o rechaza transacciones registradas.")
    registros_cobranza = st.session_state.servicios_registrados
    for registro in registros_cobranza:
        confirmado, en_revision, rechazado, balance, estatus = resumen_pagos(registro)
        registro["Estatus de pago"] = estatus
        guardar_registro(registro)
    tab_pagos = st.tabs(["Pagos"])[0]
    with tab_pagos:
        datos_cobranza = pd.DataFrame(registros_cobranza)
        kpis([("Servicios consultables", len(datos_cobranza), "Registros disponibles")])
        st.markdown("### Relación de servicios")
        columnas_cobranza = [col for col in ["Código", "Cliente", "Empresa", "Categoría", "Equipo", "Número de serie", "Servicio", "Técnico asignado", "Estatus", "Precio", "Estatus de entrega", "Estatus de pago", "Periodo de entrega"] if col in datos_cobranza.columns]
        if not datos_cobranza.empty:
            st.dataframe(datos_cobranza[columnas_cobranza], use_container_width=True, hide_index=True)
            st.markdown("### Detalle de consulta")
            codigo_consulta = st.selectbox("Seleccionar servicio", datos_cobranza["Código"].astype(str).tolist())
            detalle_cobranza = next(r for r in registros_cobranza if str(r.get("Código")) == codigo_consulta)
            with st.container(border=True):
                for campo in columnas_cobranza:
                    st.write(f"**{campo}:** {detalle_cobranza.get(campo, '—')}")
        st.markdown("### Transacciones de pago")
        movimientos = [(reg, pago) for reg in registros_cobranza for pago in reg.get("Pagos", [])]
        if movimientos:
            filas = [{"Folio": p.get("Folio de pago"), "Código": reg.get("Código"), "Cliente": reg.get("Cliente"), "Importe": p.get("Importe"), "Método": p.get("Método"), "Fecha": p.get("Fecha"), "Recibido por": p.get("Recibido por"), "Área": p.get("Registrado desde"), "Confirmación": p.get("Confirmación")} for reg, p in movimientos]
            st.dataframe(pd.DataFrame(filas), use_container_width=True, hide_index=True)
        else:
            st.info("Todavía no hay transacciones de pago registradas.")
        pagos_en_espera = [(reg, p) for reg, p in movimientos if p.get("Confirmación") == "En espera de revisión"]
        if pagos_en_espera:
            folio = st.selectbox("Seleccionar pago para revisión", [p.get("Folio de pago") for _, p in pagos_en_espera])
            registro_revision, pago_revision = next((reg, p) for reg, p in pagos_en_espera if p.get("Folio de pago") == folio)
            with st.container(border=True):
                st.write(f"**Servicio:** {registro_revision.get('Código')} · {registro_revision.get('Cliente')}")
                st.write(f"**Importe:** $ {float(pago_revision.get('Importe', 0)):,.2f} · **Recibido por:** {pago_revision.get('Recibido por')}")
                st.write(f"**Método:** {pago_revision.get('Método')} · **Referencia:** {pago_revision.get('Referencia') or '—'}")
                st.write(f"**Comprobante:** {pago_revision.get('Comprobante') or 'No indicado'}")
                decision = st.selectbox("Resultado de revisión", ["En espera de revisión", "Confirmado", "Rechazado"], key=f"decision_{folio}")
                observacion = st.text_area("Observaciones de Cobranza", key=f"observacion_{folio}")
                if st.button("Guardar revisión de pago", type="primary", key=f"guardar_{folio}", disabled=not tiene_permiso("revisar_pagos")) and tiene_permiso("revisar_pagos"):
                    pago_revision["Confirmación"] = decision
                    pago_revision["Observaciones de Cobranza"] = observacion.strip()
                    _, _, _, balance_recalculado, estatus_recalculado = resumen_pagos(registro_revision)
                    registro_revision["Estatus de pago"] = estatus_recalculado
                    guardar_registro(registro_revision)
                    st.success(f"Revisión guardada para {folio}. Estatus de pago actualizado: {estatus_recalculado}.")
                    st.rerun()
        else:
            st.info("No hay pagos en espera de revisión.")
        st.markdown("### Balance por servicio")
        resumen = []
        for reg in registros_cobranza:
            confirmado, revision, rechazado, balance, estatus = resumen_pagos(reg)
            resumen.append({"Código": reg.get("Código"), "Cliente": reg.get("Cliente"), "Precio": reg.get("Precio"), "Pagos confirmados": confirmado, "En revisión": revision, "Rechazados": rechazado, "Balance por cubrir": balance, "Estatus": estatus})
        if resumen:
            st.dataframe(pd.DataFrame(resumen), use_container_width=True, hide_index=True)
        st.caption("Los pagos en espera de revisión y rechazados no reducen el balance. Los pagos capturados al entregar el equipo se registran como confirmados.")

elif perfil == "Entrega":
    registros_entrega = st.session_state.servicios_registrados
    header("ENTREGA", "Entrega de equipos", "Registro independiente de entrega de equipos terminados y pagos recibidos en ventanilla.")
    st.markdown("### Equipos terminados para entrega")
    listos_entrega = [r for r in registros_entrega if r.get("Estatus") == "Terminado" and r.get("Estatus de entrega") != "Entregado"]
    if listos_entrega:
        filas_entrega = []
        for r in listos_entrega:
            confirmado, en_revision, rechazado, balance, estatus_pago = resumen_pagos(r)
            filas_entrega.append({
                "Código de servicio": r.get("Código"),
                "Cliente": r.get("Cliente"),
                "Equipo": r.get("Equipo"),
                "Número de serie": r.get("Número de serie"),
                "Servicio": r.get("Servicio"),
                "Estatus del servicio": r.get("Estatus"),
                "Precio del servicio": float(r.get("Precio", 0) or 0),
                "Pagos confirmados": confirmado,
                "Pagos en revisión": en_revision,
                "Pagos rechazados": rechazado,
                "Balance por cubrir": balance,
                "ESTATUS DEL PAGO": estatus_pago,
            })
        df_entrega = pd.DataFrame(filas_entrega)
        st.dataframe(
            df_entrega,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Precio del servicio": st.column_config.NumberColumn(format="$ %.2f"),
                "Pagos confirmados": st.column_config.NumberColumn(format="$ %.2f"),
                "Pagos en revisión": st.column_config.NumberColumn(format="$ %.2f"),
                "Pagos rechazados": st.column_config.NumberColumn(format="$ %.2f"),
                "Balance por cubrir": st.column_config.NumberColumn(format="$ %.2f"),
                "ESTATUS DEL PAGO": st.column_config.TextColumn(help="Se calcula únicamente con pagos confirmados por Cobranza o recibidos al entregar."),
            },
        )
        cod_entrega = st.selectbox("Código de servicio para entregar", [r.get("Código") for r in listos_entrega], key="codigo_entrega")
        registro_entrega = next(r for r in listos_entrega if r.get("Código") == cod_entrega)
        confirmado, revision, rechazado, balance, estatus_pago = resumen_pagos(registro_entrega)
        st.write(f"**Equipo:** {registro_entrega.get('Equipo') or '—'} · **Número de serie:** {registro_entrega.get('Número de serie') or '—'}")
        st.markdown("### VERIFICACIÓN DEL PAGO ANTES DE ENTREGAR")
        c_pago1, c_pago2, c_pago3 = st.columns(3)
        c_pago1.metric("Precio del servicio", f"$ {float(registro_entrega.get('Precio', 0) or 0):,.2f}")
        c_pago2.metric("Pagos confirmados", f"$ {confirmado:,.2f}")
        c_pago3.metric("Balance por cubrir", f"$ {balance:,.2f}")
        if estatus_pago == "Liquidado":
            st.success("ESTATUS: PAGO LIQUIDADO. Puede continuar con la entrega.")
        elif estatus_pago == "Pago parcial":
            st.warning(f"ESTATUS: PAGO PARCIAL. Antes de entregar, revise el balance por cubrir de $ {balance:,.2f}.")
        else:
            st.error(f"ESTATUS: NO PAGADO. Antes de entregar, revise que el balance por cubrir es de $ {balance:,.2f}.")
        if revision > 0 or rechazado > 0:
            st.caption(f"Además: pagos en revisión $ {revision:,.2f} · pagos rechazados $ {rechazado:,.2f}. Ninguno reduce el balance hasta ser confirmado.")
        st.info(f"El servicio seleccionado es {cod_entrega}. El estatus del pago que debe revisar antes de entregar el equipo es: {estatus_pago.upper()}.")
        with st.form(f"form_entrega_{cod_entrega}", border=True):
            persona_entrega = st.text_input("Persona que entrega el equipo *", value=registro_entrega.get("Entregado por", ""))
            fecha_entrega = st.date_input("Fecha de entrega", value=date.today(), key=f"fecha_entrega_{cod_entrega}")
            st.markdown("#### Pago recibido al entregar")
            importe_entrega = st.number_input("Importe recibido", min_value=0.0, max_value=float(balance), step=100.0, format="%.2f", help="Registra cero si no se recibió un pago en esta entrega.")
            metodo_entrega = st.selectbox("Método de pago", ["Efectivo", "Transferencia", "Tarjeta", "Otro"], key=f"metodo_entrega_{cod_entrega}")
            referencia_entrega = st.text_input("Referencia de operación", key=f"referencia_entrega_{cod_entrega}")
            comprobante_entrega = st.text_input("Comprobante o referencia", key=f"comprobante_entrega_{cod_entrega}")
            confirmar_entrega = st.form_submit_button("Registrar entrega y actualizar pago", type="primary", use_container_width=True, disabled=not tiene_permiso("registrar_entregas"))
            if confirmar_entrega and tiene_permiso("registrar_entregas"):
                if not persona_entrega.strip():
                    st.error("Indica el nombre de la persona que entrega el equipo.")
                elif importe_entrega > balance:
                    st.error("El importe supera los pagos balance por cubrir.")
                else:
                    registro_entrega["Estatus de entrega"] = "Entregado"
                    registro_entrega["Entregado por"] = persona_entrega.strip()
                    registro_entrega["Fecha de entrega"] = fecha_entrega.isoformat()
                    if importe_entrega > 0:
                        pago_entrega = {"Folio de pago": f"PAG-{st.session_state.siguiente_pago:04d}", "Importe": float(importe_entrega), "Método": metodo_entrega, "Fecha": fecha_entrega.isoformat(), "Referencia": referencia_entrega.strip(), "Recibido por": persona_entrega.strip(), "Comprobante": comprobante_entrega.strip(), "Registrado desde": "Entrega", "Confirmación": "Confirmado", "Observaciones de Cobranza": "Pago recibido al entregar el equipo."}
                        registro_entrega.setdefault("Pagos", []).append(pago_entrega)
                        st.session_state.siguiente_pago += 1
                    _, _, _, balance_actualizado, estatus_actualizado = resumen_pagos(registro_entrega)
                    registro_entrega["Estatus de pago"] = estatus_actualizado
                    guardar_registro(registro_entrega)
                    st.success(f"Entrega del servicio {cod_entrega} registrada. Estatus de pago: {estatus_actualizado}.")
                    st.rerun()
    else:
        st.info("No hay equipos con estatus Terminado disponibles para entrega.")
    entregas_realizadas = [r for r in registros_entrega if r.get("Estatus de entrega") == "Entregado"]
    st.markdown("### Entregas realizadas")
    if entregas_realizadas:
        tabla_entregas = pd.DataFrame([{
            "Código de servicio": r.get("Código"),
            "Cliente": r.get("Cliente"),
            "Equipo": r.get("Equipo"),
            "Entregado por": r.get("Entregado por", "—"),
            "Fecha de entrega": r.get("Fecha de entrega", "—"),
            "ESTATUS DEL PAGO": resumen_pagos(r)[4],
            "Pagos confirmados": resumen_pagos(r)[0],
            "Balance por cubrir": resumen_pagos(r)[3],
        } for r in entregas_realizadas])
        st.dataframe(tabla_entregas, use_container_width=True, hide_index=True)
    else:
        st.info("Todavía no hay entregas registradas.")


else:
    header("ADMINISTRACIÓN GENERAL", "Administración general", "Consulta la matriz de permisos y configura reglas, catálogos y notificaciones. Las cuentas se administran desde Streamlit Secrets.")
    kpis([("Cuentas genéricas", "08", "Accesos configurables"), ("Servicios", "12", "Catálogo inicial"), ("Reglas", "03", "Distribución")])
    st.markdown("### Reporte de servicios")
    registros_reporte = st.session_state.servicios_registrados
    pdf_reporte = generar_reporte_pdf(registros_reporte)
    st.download_button(
        "Descargar reporte de servicios en PDF",
        data=pdf_reporte,
        file_name=f"SILCAB_reporte_servicios_{date.today().isoformat()}.pdf",
        mime="application/pdf",
        disabled=not tiene_permiso("descargar_pdf"),
        type="primary",
        use_container_width=True,
    )
    st.caption("El PDF incluye los servicios registrados en la sesión actual y sus datos de recepción.")
    st.caption("La entrega de equipos se habilita como acceso adicional desde la matriz de permisos. Cobranza conserva la revisión y confirmación de pagos.")
    tab1, tab2, tab3, tab4 = st.tabs(["Reglas para asignación", "Accesos", "Catálogo", "Avisos"])
    with tab1:
        st.markdown("#### Reglas para asignación automática")
        asignaciones = pd.DataFrame([
            ["Equipo audiológico", "Ing. Echeverría", 60], ["Equipo audiológico", "Raúl", 40],
            ["Auxiliares (excepto cambio de tubo)", "Técnico A", 60], ["Auxiliares (excepto cambio de tubo)", "Raúl", 40],
            ["Cambio de tubo", "Alberto", 50], ["Cambio de tubo", "Yon", 50],
        ], columns=["Categoría / excepción", "Técnico", "Porcentaje"])
        st.data_editor(asignaciones, use_container_width=True, hide_index=True, disabled=True, column_config={"Porcentaje": st.column_config.NumberColumn("Porcentaje", min_value=0, max_value=100, step=5, format="%d%%")})
        st.caption("En producción, la distribución se calculará sobre las asignaciones realizadas y la carga de trabajo, conservando las proporciones configuradas.")
    with tab2:
        st.markdown("#### Matriz efectiva de permisos")
        st.caption("Los cambios se guardan en la base de datos SILCAB. Entrega es un permiso adicional, no un perfil: habilita su consulta y registro para los perfiles que selecciones.")
        filas_matriz = []
        for perfil_nombre in PERFILES:
            fila = {"Perfil": perfil_nombre}
            for permiso_id, etiqueta_permiso in PERMISOS.items():
                fila[etiqueta_permiso] = permiso_id in MATRIZ_PERMISOS.get(perfil_nombre, [])
            filas_matriz.append(fila)
        matriz_df = pd.DataFrame(filas_matriz, columns=["Perfil"] + list(PERMISOS.values()))
        matriz_editada = st.data_editor(
            matriz_df, use_container_width=True, hide_index=True,
            disabled=["Perfil"] if tiene_permiso("administrar_matriz") else True,
            column_config={etiqueta: st.column_config.CheckboxColumn(etiqueta) for etiqueta in PERMISOS.values()},
            key="matriz_permisos_editor",
        )
        if st.button("Guardar matriz de permisos", type="primary", disabled=not tiene_permiso("administrar_matriz")) and tiene_permiso("administrar_matriz"):
            nueva_matriz = {}
            for _, fila in matriz_editada.iterrows():
                nombre_perfil = str(fila["Perfil"])
                nueva_matriz[nombre_perfil] = [pid for pid, etiqueta in PERMISOS.items() if bool(fila[etiqueta])]
            nueva_matriz = normalizar_matriz_permisos(nueva_matriz)
            guardar_matriz_permisos(nueva_matriz)
            st.success("Matriz guardada. Los permisos se aplicaron y el acceso principal de cada perfil quedó protegido.")
            st.rerun()
        if autenticacion_activa:
            st.info("Cada cuenta recibe los permisos del perfil asignado en Streamlit Secrets. El Administrador puede ajustar la matriz desde esta pantalla.")
        else:
            st.warning("La matriz se puede preparar en modo de demostración, pero la protección de producción exige cuentas y contraseñas en Streamlit Secrets.")
    with tab3:
        st.markdown("**Auxiliares auditivos**")
        st.write(", ".join(servicios_aux))
        st.markdown("**Equipo audiológico**")
        st.write(", ".join(servicios_equipo))
    with tab4:
        st.markdown("#### Avisos sobre asignaciones")
        avisos_asignacion = [
            r for r in st.session_state.servicios_registrados
            if str(r.get("Técnico asignado", "")).strip()
        ]
        sin_asignacion = [
            r for r in st.session_state.servicios_registrados
            if not str(r.get("Técnico asignado", "")).strip()
        ]
        a1, a2, a3 = st.columns(3)
        a1.metric("Asignaciones registradas", len(avisos_asignacion))
        a2.metric("Servicios sin asignar", len(sin_asignacion))
        a3.metric("Asignaciones activas", sum(r.get("Estatus") not in ("Terminado", "Entregado") for r in avisos_asignacion))
        if avisos_asignacion:
            st.info("Aviso: las siguientes asignaciones ya tienen técnico responsable. El personal de Laboratorio puede consultar cada servicio desde su acceso.")
            avisos_df = pd.DataFrame([{
                "Código": r.get("Código"),
                "Cliente": r.get("Cliente"),
                "Categoría": r.get("Categoría"),
                "Servicio": r.get("Servicio"),
                "Técnico asignado": r.get("Técnico asignado"),
                "Estatus": r.get("Estatus", "Por asignar"),
                "Periodo de entrega": r.get("Periodo de entrega", ""),
            } for r in avisos_asignacion])
            st.dataframe(avisos_df, use_container_width=True, hide_index=True)
            with st.expander("Consultar detalle de una asignación"):
                codigo_aviso = st.selectbox(
                    "Código de servicio",
                    [str(r.get("Código")) for r in avisos_asignacion],
                    key="codigo_aviso_asignacion",
                )
                aviso = next(r for r in avisos_asignacion if str(r.get("Código")) == codigo_aviso)
                st.write(f"**Técnico responsable:** {aviso.get('Técnico asignado')}")
                st.write(f"**Cliente:** {aviso.get('Cliente')}")
                st.write(f"**Servicio:** {aviso.get('Servicio')}")
                st.write(f"**Estatus:** {aviso.get('Estatus', 'Por asignar')}")
                st.write(f"**Periodo de entrega:** {aviso.get('Periodo de entrega') or '—'}")
        else:
            st.info("Todavía no hay asignaciones registradas. Cuando Recepción registre un servicio, aquí aparecerá el aviso con el técnico asignado.")
        if sin_asignacion:
            st.warning(f"Hay {len(sin_asignacion)} servicio(s) sin técnico asignado.")
            st.dataframe(pd.DataFrame([{
                "Código": r.get("Código"),
                "Cliente": r.get("Cliente"),
                "Servicio": r.get("Servicio"),
                "Estatus": r.get("Estatus", "Por asignar"),
            } for r in sin_asignacion]), use_container_width=True, hide_index=True)
        st.caption("Estos avisos se actualizan al consultar SILCAB. El envío de correos requiere conectar y configurar un servicio de correo.")

st.markdown("---")
st.markdown('<div style="text-align:center;padding:10px 0 4px;color:#64748B;font-size:11px;letter-spacing:.5px;"><i style="font-weight:600;color:#123B78;">Created and managed by</i><br><i>Juan Enrique Cabello Vargas MSc. &amp; PhD.</i></div>', unsafe_allow_html=True)
