import google.generativeai as genai
import os

# Configuración de Gemini con tu API Key
genai.configure(api_key="AIzaSyAtxc-gxHLSkAISGjg7KF5_Ipn0n3n_CzI")
model = genai.GenerativeModel('gemini-1.5-flash')

def get_chat_response(message: str):
    """
    Genera una respuesta utilizando la IA de Gemini configurada para PetCare Shop.
    """
    contexto = (
        "Eres el asistente virtual de PetCare Shop. Tu tono es amable y usas emojis de mascotas. "
        "Ayudas con dudas sobre suscripciones de alimentos y productos para mascotas. "
        "Responde de forma concisa y profesional."
    )
    
    try:
        response = model.generate_content(f"{contexto}\nUsuario: {message}")
        return response.text
    except Exception as e:
        return f"⚠️ Error al conectar con la IA: {str(e)}"
