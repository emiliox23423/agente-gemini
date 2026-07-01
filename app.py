import os 
import streamlit as str_visual
import json
from dotenv import load_dotenv 
from google import genai
from google.genai import types

# ==========================================
# 🧠 CEREBRO DEL AGENTE (CON MEMORIA ACTIVA)
# ==========================================
class AgenteSoporteIA:
    def __init__(self):
        # 2. Mandamos llamar la API key oculta de forma segura aqui dentro: 
        self.cliente = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
        
        self.instrucciones = (
            "Eres un agente de IA experto en soporte técnico y atención al cliente. "
            "Debes mantener una conversación fluida, recordar los mensajes anteriores y "
            "responder estrictamente en formato JSON válido en cada interacción.\n\n"
            "El JSON debe tener exactamente estas 4 claves:\n"
            "1. 'categoria_detectada' (Soporte Técnico, Ventas o Atención General).\n"
            "2. 'nivel_urgencia' (ALTA, MEDIA o BAJA).\n"
            "3. 'resumen_problema' (un resumen muy corto de una frase).\n"
            "4. 'respuesta_sugerida' (tu respuesta empática y profesional para el cliente)."
        )
        
        self.chat_sesion = self.cliente.chats.create(
            model='gemini-2.5-flash',
            config=types.GenerateContentConfig(
                system_instruction=self.instrucciones,
                response_mime_type="application/json"
            )
        )

    def enviar_mensaje(self, mensaje: str) -> dict:
        try:
            respuesta = self.chat_sesion.send_message(mensaje)
            return json.loads(respuesta.text)
        except Exception as e:
            return {"status": "error", "respuesta_sugerida": f"Error de conexión: {e}"}

# ==========================================
# 🎨 INTERFAZ VISUAL (STREAMLIT + CSS CUSTOM)
# ==========================================

# Configuración inicial de la página web
str_visual.set_page_config(page_title="Agente IA Chat", page_icon="💬", layout="centered")

# Inicializamos el bot en la sesión de la página para que no se borre al recargar
if "bot" not in str_visual.session_state:
    str_visual.session_state.bot = AgenteSoporteIA()
if "historial" not in str_visual.session_state:
    str_visual.session_state.historial = []

# --- ⚙️ BARRA LATERAL (CONTROLES PERSONALIZABLES) ---
str_visual.sidebar.title("🎨 Ajustes de Diseño")

# Selector de Modo de Fondo (Claro / Oscuro)
modo_fondo = str_visual.sidebar.selectbox("Fondo de Pantalla", ["Modo Oscuro 🌙", "Modo Claro ☀️"])

# Selector de Color para las Burbujas del Usuario (Brillantes / iMessage style)
color_burbuja = str_visual.sidebar.color_picker("Color de tus burbujas", "#007AFF") # Azul iMessage por defecto

# Definición de variables dinámicas según la selección
if modo_fondo == "Modo Oscuro 🌙":
    bg_app = "#1E1E24"
    text_color_app = "#FFFFFF"
    bg_bot_bubble = "#2C2C35"
    text_bot_bubble = "#F5F5F5"
else:
    bg_app = "#F4F6F9"
    text_color_app = "#111111"
    bg_bot_bubble = "#E9E9EB"
    text_bot_bubble = "#000000"

# --- 🚀 INYECCIÓN DE ESTILOS CSS PARA LOGRAR EL LOOK REDONDEADO Y CRISTALINO ---
str_visual.markdown(f"""
    <style>
        .stApp {{
            background-color: {bg_app} !important;
            color: {text_color_app} !important;
        }}
        .chat-container {{
            display: flex;
            flex-direction: column;
            gap: 12px;
            margin-bottom: 25px;
        }}
        /* Burbujas del Usuario (Tú) */
        .user-bubble {{
            background-color: {color_burbuja} !important;
            color: white !important;
            padding: 12px 18px;
            border-radius: 25px 25px 4px 25px !important;
            max-width: 75%;
            align-self: flex-end;
            margin-left: auto;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica;
            box-shadow: 0px 3px 8px rgba(0,0,0,0.15);
            font-size: 15px;
        }}
        /* Burbujas del Bot (Gemini) */
        .bot-bubble {{
            background-color: {bg_bot_bubble} !important;
            color: {text_bot_bubble} !important;
            padding: 12px 18px;
            border-radius: 25px 25px 25px 4px !important;
            max-width: 75%;
            align-self: flex-start;
            margin-right: auto;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica;
            box-shadow: 0px 3px 8px rgba(0,0,0,0.08);
            font-size: 15px;
        }}
        /* Cuadros informativos del JSON */
        .info-tag {{
            font-size: 11px;
            font-weight: bold;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 4px;
            opacity: 0.7;
        }}
    </style>
""", unsafe_allow_html=True)

# Encabezado de la App
str_visual.markdown("<h2 style='text-align: center;'>💬 Agente de Soporte Inteligente</h2>", unsafe_allow_html=True)
str_visual.markdown("<p style='text-align: center; opacity: 0.7;'>Estilo iMessage con Análisis Estructurado en tiempo real</p>", unsafe_allow_html=True)

# --- 📦 RENDERIZADO DEL HISTORIAL DE CHAT ---
str_visual.markdown("<div class='chat-container'>", unsafe_allow_html=True)
for chat in str_visual.session_state.historial:
    if chat["autor"] == "usuario":
        str_visual.markdown(f"<div class='user-bubble'>{chat['texto']}</div>", unsafe_allow_html=True)
    else:
        # Formateamos la burbuja del bot para mostrar de forma estética las métricas del JSON
        res = chat["json_data"]
        meta_info = f"<b>🏷️ Categoría:</b> {res.get('categoria_detectada', 'N/A')} | <b>🚨 Urgencia:</b> {res.get('nivel_urgencia', 'N/A')}"
        
        str_visual.markdown(f"""
            <div class='bot-bubble'>
                <div class='info-tag'>{meta_info}</div>
                <div>{res.get('respuesta_sugerida', '')}</div>
            </div>
        """, unsafe_allow_html=True)
str_visual.markdown("</div>", unsafe_allow_html=True)

# --- 📥 CAJA DE ENTRADA DE TEXTO ---
# Usamos un formulario para limpiar el input automáticamente al enviar
with str_visual.form(key="chat_form", clear_on_submit=True):
    entrada_usuario = str_visual.text_input("Escribe tu mensaje aquí...", placeholder="Tengo una avería con mi cuenta...")
    boton_enviar = str_visual.form_submit_button("Enviar 🚀")

if boton_enviar and entrada_usuario.strip():
    # Guardamos el mensaje del usuario
    str_visual.session_state.historial.append({"autor": "usuario", "texto": entrada_usuario})
    
    # Mandamos el mensaje al agente con memoria
    with str_visual.spinner("🧠 El agente está analizando la situación..."):
        reporte_json = str_visual.session_state.bot.enviar_mensaje(entrada_usuario)
        
    # Guardamos la respuesta estructurada del bot
    str_visual.session_state.historial.append({"autor": "bot", "json_data": reporte_json})
    
    # Forzamos recarga para que los estilos CSS acomoden las burbujas nuevas al instante
    str_visual.rerun()