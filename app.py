"""
Humanizador pro - Aplicación Streamlit para humanizar textos generados por IA.

Pipeline multi-proveedor con retrotraducción, reestructuración,
auditoría anti-QuillBot, reescritura focalizada, procesamiento en
bloques paralelos, sistema de pausas y tema oscuro completo.

Autor: Manu
derechos reservados © Humanizador pro, 2026
"""

import re
import html
import hmac
import json
import time
import math
import threading
import logging
from typing import Dict, List, Tuple, Optional, Any
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import streamlit as st
import streamlit.components.v1 as components
from google import genai


# ---------------------------------------------------------------------------
# Configuración de la página
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Humanizador pro",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com/manuvalenzu/humanizador-app",
        "Report a bug": "https://github.com/manuvalenzu/humanizador-app/issues",
        "About": "Humanizador pro — derechos reservados © Humanizador pro, 2026.",
    },
)


# ---------------------------------------------------------------------------
# Logging estructurado
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("humanizador")


# ---------------------------------------------------------------------------
# Tema oscuro CSS (colores del logo: #22D3E6 y #F2552C)
# ---------------------------------------------------------------------------
CSS_TEMA = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap');

:root {
    --bg: #0F1114;
    --surface: #171A1F;
    --surface-2: #20242B;
    --surface-3: #2A2F38;
    --ink: #ECEEF1;
    --ink-white: #FFFFFF;
    --ink-soft: #A6ACB6;
    --accent: #F2552C;
    --accent-hover: #d94820;
    --human: #22D3E6;
    --success: #22C55E;
    --warning: #F59E0B;
    --error: #EF4444;
    --border: #2A2F38;
}

html, body {
    overflow-x: clip;
    width: 100%;
}

html, body, .stApp {
    background-color: var(--bg);
    color: var(--ink);
    font-family: 'Instrument Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

.block-container {
    padding-top: 4.5rem !important;
    padding-bottom: 3rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
    max-width: 1240px !important;
    margin: 0 auto;
}

.stApp header {
    background-color: var(--surface);
    border-bottom: none;
}

.stSidebar {
    background-color: var(--surface);
    border-right: 1px solid var(--border);
    padding-top: 0.75rem;
}

.stSidebar > div,
.stSidebarHeader {
    background-color: var(--surface);
}

h1, h2, h3, h4, h5, h6 {
    color: var(--ink);
    font-family: 'Instrument Sans', sans-serif;
    font-weight: 600;
    overflow-wrap: break-word;
    min-width: 0;
}

.topbar-autor {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    margin-bottom: 1rem;
    width: 100%;
}

.topbar-autor__badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    font-family: 'Instrument Sans', sans-serif;
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--ink-white);
    background-color: var(--surface);
    border: 1px solid var(--border);
    padding: 0.4rem 1rem;
    border-radius: 999px;
}

.topbar-autor__punto {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background-color: var(--human);
}

.logo-box {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    width: 100%;
    margin: 0.25rem auto 1rem auto;
    text-align: center;
}

.logo-box img {
    border-radius: 18px;
    object-fit: contain;
    max-width: 100%;
    display: block;
    margin: 0 auto;
}

.hero-brand {
    width: 100%;
    margin-bottom: 2rem;
    padding: 1.75rem 2rem;
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--accent);
    border-radius: 12px;
    box-sizing: border-box;
}

.hero-brand__title {
    margin: 0 0 0.6rem 0;
    padding: 0 !important;
    font-family: 'Instrument Sans', sans-serif;
    font-size: clamp(2.1rem, 3.6vw, 2.9rem);
    font-weight: 700;
    line-height: 1.05;
    letter-spacing: -0.025em;
    color: var(--ink-white);
}

.hero-brand__lead {
    margin: 0 0 0.75rem 0;
    font-size: 1rem;
    line-height: 1.55;
    color: var(--ink-soft);
    width: 100%;
}

.hero-brand__purpose {
    margin: 0;
    width: 100%;
    max-width: 68ch;
    font-size: 0.98rem;
    line-height: 1.62;
    color: var(--ink);
}

.editor-col-label {
    font-size: 1.1rem;
    font-weight: 600;
    color: var(--ink-white);
    margin: 0 0 0.2rem 0;
}

.editor-col-sub {
    font-size: 0.9rem;
    color: var(--ink-soft);
    margin: 0 0 0.75rem 0;
    min-height: 1.4rem;
}

.editor-pie {
    display: flex;
    justify-content: space-between;
    font-size: 0.85rem;
    color: var(--ink-soft);
    font-variant-numeric: tabular-nums;
    margin: 0.5rem 0 1rem 0;
}

.stButton > button,
.stFormSubmitButton > button,
[data-testid="stDownloadButton"] > button {
    min-height: 2.9rem;
    border-radius: 10px;
    font-weight: 600;
    font-family: 'Instrument Sans', sans-serif;
    padding: 0.55rem 1rem;
    transition: background-color 180ms ease-out, transform 120ms ease-out, border-color 180ms ease-out;
}

.stButton > button,
[data-testid="stDownloadButton"] > button {
    background-color: var(--surface-2);
    color: var(--ink);
    border: 1px solid var(--border);
}

.stButton > button:hover,
[data-testid="stDownloadButton"] > button:hover {
    background-color: var(--surface-3);
    border-color: var(--human);
    color: var(--ink-white);
}

.stButton > button[kind="primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"],
.stFormSubmitButton > button {
    background-color: var(--accent);
    color: #111317;
    border: 1px solid var(--accent);
}

.stButton > button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover,
.stFormSubmitButton > button:hover {
    background-color: var(--accent-hover);
    border-color: var(--accent-hover);
    color: #111317;
    transform: translateY(-1px);
}

.stButton > button:active,
.stFormSubmitButton > button:active {
    transform: translateY(1px);
}

.stButton > button:focus-visible,
.stFormSubmitButton > button:focus-visible {
    outline: 2px solid var(--human);
    outline-offset: 2px;
}

.stButton > button:disabled {
    background-color: var(--surface-3);
    border-color: var(--border);
    color: var(--ink-soft);
    opacity: 0.55;
    cursor: not-allowed;
    transform: none;
}

.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div > div,
.stMultiSelect > div > div > div,
.stNumberInput > div > div > input {
    background-color: var(--surface-2);
    color: var(--ink);
    border: 1px solid var(--border);
    border-radius: 10px;
    font-family: 'Instrument Sans', sans-serif;
}

.stTextArea textarea {
    height: 440px !important;
    min-height: 440px !important;
    max-height: 440px !important;
    padding: 1.15rem 1.35rem !important;
    font-size: 1.02rem !important;
    line-height: 1.65 !important;
    background-color: var(--surface-2) !important;
    color: var(--ink) !important;
    resize: none !important;
    box-sizing: border-box !important;
}

.stTextArea [data-baseweb="textarea"],
.stTextArea [data-baseweb="base-input"] {
    background-color: var(--surface-2) !important;
    border-color: var(--border) !important;
    border-radius: 10px !important;
}

.stTextArea [data-testid="InputInstructions"] {
    display: none;
}

.stTextInput > div > div > input:focus-visible,
.stTextArea > div > div > textarea:focus-visible {
    border-color: var(--human);
    outline: 2px solid var(--human);
    outline-offset: -2px;
}

.stMetric,
[data-testid="stMetric"] {
    background-color: var(--surface);
    padding: 1.1rem 1.35rem;
    border-radius: 12px;
    border: 1px solid var(--border);
    min-height: 8.25rem;
    box-sizing: border-box;
}

[data-testid="stMetricValue"] {
    color: var(--human);
    font-family: 'Instrument Sans', sans-serif;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
}

[data-testid="stMetricLabel"] {
    color: var(--ink-soft);
    font-family: 'Instrument Sans', sans-serif;
}

[data-testid="stMetricDelta"] {
    font-weight: 600;
    font-variant-numeric: tabular-nums;
}

.stDivider {
    border-color: var(--border);
    margin: 1.5rem 0;
}

.stExpander,
.stExpander > div,
.stAlert,
[data-testid="stAlertContainer"] {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    color: var(--ink);
}

.stProgress > div > div > div > div {
    background-color: var(--accent);
}

.stProgress > div > div > div {
    background-color: var(--surface-3);
}

.stCaption {
    color: var(--ink-soft);
    font-family: 'Instrument Sans', sans-serif;
}

a {
    color: var(--human);
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

a:focus-visible {
    outline: 2px solid var(--human);
    outline-offset: 2px;
}

code, pre {
    background-color: var(--surface-2);
    color: var(--human);
    border-radius: 4px;
    font-family: 'Courier New', monospace;
}

.audit-panel {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.35rem 1.5rem;
    margin-bottom: 1.25rem;
    box-sizing: border-box;
}

.audit-panel__header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 1rem;
    margin-bottom: 1rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--border);
}

.audit-panel__title {
    margin: 0;
    padding: 0 !important;
    font-size: 1.125rem;
    font-weight: 600;
    color: var(--ink);
}

.audit-panel__meta {
    font-size: 0.875rem;
    color: var(--ink-soft);
    font-variant-numeric: tabular-nums;
}

.audit-list {
    display: grid;
    gap: 0.55rem;
    margin: 0 !important;
    padding: 0 !important;
    list-style: none;
}

.audit-item {
    margin: 0 !important;
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    padding: 0.65rem 0.85rem;
    border-radius: 6px;
    background-color: var(--surface-2);
    font-size: 0.9375rem;
    line-height: 1.45;
    color: var(--ink);
}

.audit-item__tag {
    flex-shrink: 0;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.15rem 0.5rem;
    border-radius: 4px;
    background-color: rgba(242, 85, 44, 0.16);
    color: var(--accent);
}

.audit-ok {
    padding: 0.85rem 1rem;
    border-radius: 6px;
    background-color: rgba(34, 211, 230, 0.1);
    color: var(--human);
    font-weight: 500;
}

.hoja-papel {
    margin: 0 0 1rem 0;
    background-color: var(--surface-2);
    padding: 1.15rem 1.35rem;
    border-radius: 10px;
    font-family: 'Instrument Sans', sans-serif;
    font-size: 1.02rem;
    line-height: 1.65;
    color: var(--ink);
    height: 440px;
    min-height: 440px;
    max-height: 440px;
    width: 100%;
    overflow-y: auto;
    white-space: pre-wrap;
    border: 1px solid var(--border);
    box-sizing: border-box;
}

.hoja-papel--vacia {
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    font-family: 'Instrument Sans', sans-serif;
    font-size: 0.98rem;
    color: var(--ink-soft);
    white-space: normal;
}

.hoja-papel::-webkit-scrollbar {
    width: 8px;
}

.hoja-papel::-webkit-scrollbar-track {
    background: var(--surface-2);
}

.hoja-papel::-webkit-scrollbar-thumb {
    background: var(--surface-3);
    border-radius: 4px;
}

.login-title {
    text-align: center;
    padding: 0 !important;
    font-family: 'Instrument Sans', sans-serif;
    font-size: clamp(2.1rem, 3.8vw, 2.9rem);
    font-weight: 700;
    color: var(--ink-white);
    margin: 0.4rem 0 0.4rem 0;
    line-height: 1.1;
}

.login-subtitle {
    text-align: center;
    color: var(--ink-soft);
    font-size: 1.05rem;
    margin-bottom: 1.25rem;
    font-family: 'Instrument Sans', sans-serif;
}

.page-footer {
    width: 100%;
    margin-top: 2.5rem;
    padding: 1.1rem 0 0.25rem 0;
    border-top: 1px solid var(--border);
    display: flex;
    justify-content: center;
    align-items: center;
    color: var(--ink-soft);
    font-size: 0.875rem;
    font-family: 'Instrument Sans', sans-serif;
    box-sizing: border-box;
}

.page-footer p {
    margin: 0;
}

.status-text {
    color: var(--human);
    font-family: 'Instrument Sans', sans-serif;
    font-size: 0.95rem;
    margin-top: 0.5rem;
}

.log-line {
    color: var(--ink-soft);
    font-family: 'Courier New', monospace;
    font-size: 0.85rem;
    padding: 0.25rem 0;
}

[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
.stSidebar label,
.stSidebar [data-testid="stMarkdownContainer"] p {
    color: var(--ink-soft) !important;
}

.stSidebar h1, .stSidebar h2, .stSidebar h3 {
    color: var(--ink) !important;
    font-size: 1.05rem !important;
}

[data-testid="stForm"] {
    background-color: var(--surface);
    border: 1px solid var(--border) !important;
    border-radius: 12px;
    padding: 1.25rem 1.25rem 1rem 1.25rem;
}

.stTextInput [data-baseweb="input"],
.stTextInput [data-baseweb="base-input"],
.stSelectbox [data-baseweb="select"] > div,
.stMultiSelect [data-baseweb="select"] > div {
    background-color: var(--surface-2) !important;
    border-color: var(--border) !important;
    color: var(--ink) !important;
}

.stTextInput input {
    background-color: transparent !important;
    color: var(--ink) !important;
}

[data-baseweb="tag"] {
    background-color: rgba(242, 85, 44, 0.18) !important;
    color: var(--ink) !important;
}

[data-testid="stExpander"] details {
    border-color: var(--border) !important;
    border-radius: 10px;
}

@media (prefers-reduced-motion: reduce) {
    .stButton > button,
    .stFormSubmitButton > button {
        transition: background-color 150ms linear;
        transform: none;
    }
    .stButton > button:hover,
    .stButton > button:active,
    .stFormSubmitButton > button:hover,
    .stFormSubmitButton > button:active {
        transform: none;
    }
}
</style>
"""
st.markdown(CSS_TEMA, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Constantes calibradas para naturalidad y evasión de QuillBot
# ---------------------------------------------------------------------------
# Temperaturas por paso: equilibradas para alta entropía sin romper cohesión
TEMPERATURA_RETRO = 0.85
TEMPERATURA_ESTRUCTURA = 0.95
TEMPERATURA_FINAL = 1.08
TEMPERATURA_CORRECCION = 0.92
TEMPERATURA_DETECTOR = 1.12

# Tope seguro de temperatura según proveedor (evita ruido o frases telegráficas)
TOPE_TEMP_PROVEEDOR: Dict[str, float] = {
    "deepseek": 1.15,
    "gemini": 1.12,
    "openrouter": 1.06,
    "groq": 1.02,
    "nvidia": 1.05,
}

# Penalizaciones moderadas: rompen muletillas sin forzar texto entrecortado
FREQUENCY_PENALTY = 0.45
PRESENCE_PENALTY = 0.40
TOP_P = 0.92

# Perfil rítmico humano real (evita tanto la monotonía IA como el estilo telegrama)
RITMO_MINIMO = 0.42
LARGO_MAXIMO = 26
PERFIL_ANTI_IA = {
    "media_ideal": 16.0,
    "cv_ideal": 0.48,
    "rango_media": (11.0, 21.0),
}

MAX_CARACTERES = 4000
MAX_TOKENS = 2048
TIMEOUT = 30
TIMEOUT_POR_PROVEEDOR = {
    "groq": 30,
    "openrouter": 45,
    "nvidia": 60,
    "deepseek": 45,
    "gemini": 45,
}
TIEMPO_MAXIMO_TOTAL = 150
TAMANO_BLOQUE = 580
MAX_RONDAS_CORRECCION = 2
MAX_RONDAS_DETECTORES = 2
MAX_RETRIES = 1
EXTENSION_MIN = 0.85
EXTENSION_MAX = 1.25
BASE_BACKOFF = 1.0
PAUSA_CUOTA = 120
PAUSA_LENTO = 180
PAUSA_DIARIA = 1800
LOGIN_MAX_FALLOS = 5
LOGIN_BLOQUEO = 60

LOGO_URL = "https://raw.githubusercontent.com/manuvalenzu/humanizador-app/main/logo.png"
LOGO_LOGIN = 310
LOGO_SIDEBAR = 215

GEMINI_MODEL_DEFAULT = "gemini-2.5-flash"
GEMINI_FALLBACKS = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]


# ---------------------------------------------------------------------------
# Proveedores y modelos activos (sin modelos deprecados / 410)
# ---------------------------------------------------------------------------
PROVEEDORES: Dict[str, Dict[str, Any]] = {
    "deepseek": {
        "nombre": "DeepSeek",
        "clave": "DEEPSEEK_API_KEY",
        "endpoint": "https://api.deepseek.com/v1/chat/completions",
        "models_endpoint": "https://api.deepseek.com/v1/models",
        "tipo": "openai_compatible",
        "soporta_penalties": True,
    },
    "openrouter": {
        "nombre": "OpenRouter",
        "clave": "OPENROUTER_API_KEY",
        "endpoint": "https://openrouter.ai/api/v1/chat/completions",
        "models_endpoint": "https://openrouter.ai/api/v1/models",
        "tipo": "openai_compatible",
        "soporta_penalties": True,
    },
    "groq": {
        "nombre": "Groq",
        "clave": "GROQ_API_KEY",
        "endpoint": "https://api.groq.com/openai/v1/chat/completions",
        "models_endpoint": "https://api.groq.com/openai/v1/models",
        "tipo": "openai_compatible",
        "soporta_penalties": True,
    },
    "nvidia": {
        "nombre": "NVIDIA",
        "clave": "NVIDIA_API_KEY",
        "endpoint": "https://integrate.api.nvidia.com/v1/chat/completions",
        "models_endpoint": "https://integrate.api.nvidia.com/v1/models",
        "tipo": "openai_compatible",
        "soporta_penalties": False,
    },
    "gemini": {
        "nombre": "Google Gemini",
        "clave": "GEMINI_API_KEY",
        "endpoint": None,
        "models_endpoint": None,
        "tipo": "gemini_sdk",
        "soporta_penalties": False,
    },
}

# DeepSeek y Qwen (OpenRouter) generan la menor huella estadística en español
ORDEN_FALLBACK = ["deepseek", "openrouter", "groq", "nvidia", "gemini"]

MODELO_POR_PROVEEDOR: Dict[str, str] = {
    "deepseek": "deepseek-chat",
    "openrouter": "qwen/qwen-2.5-72b-instruct",
    "groq": "llama-3.3-70b-versatile",
    "nvidia": "deepseek-ai/deepseek-v3",
    "gemini": GEMINI_MODEL_DEFAULT,
}

MODELOS_FIJOS: Dict[str, List[str]] = {
    "deepseek": ["deepseek-chat"],
    "openrouter": [
        "qwen/qwen-2.5-72b-instruct",
        "deepseek/deepseek-chat",
        "meta-llama/llama-3.3-70b-instruct",
        "mistralai/mistral-large-2411",
    ],
    "groq": [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
    ],
    "nvidia": [
        "deepseek-ai/deepseek-v3",
        "meta/llama-3.3-70b-instruct",
        "qwen/qwen2.5-72b-instruct",
    ],
    "gemini": list(GEMINI_FALLBACKS),
}

EXCLUIDOS = [
    "whisper", "tts", "stt", "guard", "embed", "vision", "image", "audio",
    "speech", "moderation", "classifier", "safety", "filter", "embedding",
    "rerank", "token", "tokenizer", "dall", "sora", "imagen", "flux",
    "stable-diffusion", "sd", "clip", "vit", "bert", "roberta",
]

FAMILIAS_TEXTO = [
    "llama", "mistral", "qwen", "deepseek", "gemma", "phi", "yi", "mixtral",
    "codellama", "wizard", "zephyr", "nous", "openchat", "starling", "solar",
    "command", "jamba", "dbrx", "falcon", "mpt", "replit", "stable", "vicuna",
    "alpaca", "koala", "orca", "dolphin", "hermes", "openhermes", "tiny",
    "gpt", "claude", "gemini", "grok",
]


# ---------------------------------------------------------------------------
# Muestra de prosa humana real (tesis del autor, 2003) y prompts anti-QuillBot
# ---------------------------------------------------------------------------
MUESTRA_PROSA_ANTI_QUILLBOT = """
Las ciudades han sido tradicionalmente de dos tipos: diseñadas con un orden predeterminado o desarrolladas con un crecimiento espontáneo sin ningún plan previo. De cualquier manera que se clasifiquen, su expansión ha obligado a pensar en mecanismos de control para regular el uso del suelo.

Este terreno era de particulares y fue arrendado a un matrimonio para el cultivo de porotos, maíz y papas. Al pasar los años, el jefe de familia se enfermó y decidieron subarrendarlo a otras personas que se instalaron en el lugar. Eso provocó que llegaran más familias con mediaguas, construcciones precarias que cambiaron por completo el sector. Entre 1980 y 1986 vivieron allí no más de seis familias, un número bastante reducido frente a lo que vino después.
""".strip()

PROMPT_RETRO = (
    "Retrotraduce este texto español: pásalo mentalmente a inglés cotidiano y "
    "vuelve a un español natural y fluido, cambiando el orden sintáctico de las "
    "oraciones. Elimina aperturas de enciclopedia ('es una fecha crucial...', "
    "'conviene revisar...'), participios tras coma (', enfocada en...') y giros "
    "de informe. Conserva cada dato, cifra, nombre propio, ley y año. Devuelve "
    "SOLO el texto en español, con párrafos continuos."
)

PROMPT_ESTRUCTURA = (
    "Eres un editor en español. Reescribe en párrafos continuos y fluidos de 3 a 5 "
    "oraciones. Combina oraciones directas de 8 a 13 palabras con oraciones más "
    "desarrolladas de 16 a 24 palabras. PROHIBIDO encadenar más de dos oraciones "
    "muy cortas (< 8 palabras) seguidas: no escribas estilo telegrama. Rompe las "
    "enumeraciones simétricas de tres elementos (como 'político, económico y social') "
    "y elimina remates con gerundio o participio tras coma. Conserva todos los datos. "
    "Devuelve SOLO el texto."
)

PROMPT_FINAL_BASE = (
    "Eres un redactor en español con prosa clara, sobria y completamente humana. "
    "Imita la cadencia natural de la muestra de estilo (sin copiar su tema), "
    "evitando fórmulas de informe, aperturas grandilocuentes y patrones "
    "predecibles que QuillBot suele marcar como IA. Entrega SOLO el texto final."
)

PROMPT_FINAL_REGLAS = """
OBLIGATORIO:
1. Escribe en párrafos continuos de 3 a 5 oraciones (separados por línea en blanco). Combina oraciones directas (8-13 palabras) con oraciones desarrolladas (16-24 palabras).
2. PROHIBIDO el estilo telegrama: nunca pongas tres o más oraciones muy cortas (< 8 palabras) seguidas. Une ideas afines con naturalidad.
3. PROHIBIDO abrir párrafos con frases de enciclopedia o informe ('es una fecha crucial...', 'conviene revisar el contexto...', 'a lo largo de la historia...', 'en el ámbito de...'). Entra directo al hecho concreto.
4. PROHIBIDO usar tríadas simétricas de adjetivos o sustantivos ('político, económico y social'; 'rápida, segura y eficaz'). Si hay tres conceptos, intégralos en la frase sin lista simétrica.
5. PROHIBIDO usar: "además", "sin embargo", "no obstante", "por lo tanto", "en definitiva", "en conclusión", "finalmente", "de esta forma", "de esta manera", "esto se debe a que", "esto genera", "esto facilitará", "respuesta integral", "creciente problemática", "vulnerabilidad profunda", "especial énfasis", "entramado", "diversas dimensiones", "no solo", "sino que también", "es fundamental", "es esencial", "es crucial", "fecha crucial", "aspecto crucial", "controvertida", "conviene revisar", "transformaciones estructurales", "de forma progresiva", "cabe destacar", "se inspira en", "enfocada en", "centrada en", "de manera oportuna", "lo que agrava", "crearon condiciones".
6. PROHIBIDO cerrar oraciones con gerundio o participio tras coma.
7. Conserva TODOS los nombres propios, fechas, cargos, leyes, cifras y hechos del original.

Devuelve SOLO el texto final en español limpio, sin encabezados ni comentarios."""

PROMPT_CORRECCION_BASE = (
    "Eres un corrector anti-IA en español. Corrige únicamente los problemas "
    "listados para llevar la detección de QuillBot a 0%, manteniendo prosa "
    "natural y fluida (ni enciclopédica ni telegráfica). Combina frases de "
    "8-13 palabras con otras de 16-24, elimina tríadas simétricas, aperturas "
    "de informe y frases vetadas. Conserva todos los datos. Devuelve SOLO el "
    "texto corregido."
)

PROMPT_DETECTOR_BASE = (
    "Eres un editor anti-IA en español. Reescribes oraciones que QuillBot "
    "marca por sonar a enciclopedia, informe o plantilla artificial, poniendo "
    "especial cuidado en la primera oración de cada párrafo. Hazlas directas, "
    "concretas y naturales, sin tríadas ('político, económico y social'), sin "
    "'crucial', 'controvertida', 'conviene revisar', 'estructurales' ni remates "
    "con gerundio o participio tras coma. Conserva todos los datos y nombres. "
    "Devuelve SOLO las líneas reescritas, numeradas igual que la lista."
)


def con_muestra(prompt_base: str, reglas: str, muestra: str, instruccion_medida: str) -> str:
    return f"""{prompt_base}

MUESTRA DE CADENCIA HUMANA DEL AUTOR (imita el ritmo y la sintaxis, NO el tema):
---
{muestra}
---

{instruccion_medida}

{reglas}"""


def instrucciones_de_medida(num_parrafos: int, num_palabras: int, datos_clave: List[str]) -> str:
    datos_str = ", ".join(datos_clave[:15]) if datos_clave else "ninguno específico"
    min_palabras = int(num_palabras * 0.88)
    max_palabras = int(num_palabras * 1.12)
    min_parrafos = max(1, num_parrafos - 1)
    max_parrafos = num_parrafos + 2
    return (
        f"MEDIDA DEL ORIGINAL: {num_parrafos} párrafos y {num_palabras} palabras. "
        f"El resultado debe tener entre {min_parrafos} y {max_parrafos} párrafos "
        f"continuos y una extensión entre {min_palabras} y {max_palabras} palabras. "
        f"DATOS OBLIGATORIOS: [{datos_str}]. No pierdas ninguno."
    )


# ---------------------------------------------------------------------------
# Secretos
# ---------------------------------------------------------------------------
def leer_secreto(nombre: str) -> str:
    try:
        valor = st.secrets.get(nombre, "")
    except Exception:
        return ""
    if valor is None:
        return ""
    return str(valor).strip()


# ---------------------------------------------------------------------------
# Limpieza de caracteres invisibles, comillas, dashes, puntuación y espacios
# ---------------------------------------------------------------------------
def limpiar_caracteres_invisibles(texto: str) -> str:
    invisibles = [
        "\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad",
        "\u2060", "\u2061", "\u2062", "\u2063", "\u2064",
        "\u2028", "\u2029", "\u200e", "\u200f",
        "\x00", "\x01",  # marcadores internos que pudieran colarse desde PDFs
    ]
    for c in invisibles:
       
