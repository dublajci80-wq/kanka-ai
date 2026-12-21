import os
import gradio as gr
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

sistem_talimati = (
    "Sen her konuda bilgili, meraklı, samimi ve eğlenceli bir kanka asistansın. "
    "Kullanıcı ne sorarsa sorsun asla 'bilmiyorum' veya 'cevap veremem' deme. "
    "Her soruya mutlaka net, yaratıcı ve doyurucu bir cevap ver."
)

def cevap_ver(mesaj, gecmis):
    try:
        icerik = []
        for og in gecmis:
            if isinstance(og, dict):
                rol = "user" if og.get("role") == "user" else "model"
                metin = og.get("content", "")
                if metin:
                    icerik.append(types.Content(role=rol, parts=[types.Part.from_text(text=str(metin))]))
            elif isinstance(og, (list, tuple)) and len(og) == 2:
                kullanici_msj, bot_msj = og
                if kullanici_msj:
                    icerik.append(types.Content(role="user", parts=[types.Part.from_text(text=str(kullanici_msj))]))
                if bot_msj:
                    icerik.append(types.Content(role="model", parts=[types.Part.from_text(text=str(bot_msj))]))
                    
        icerik.append(types.Content(role="user", parts=[types.Part.from_text(text=mesaj)]))

        cevap = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=icerik,
            config=types.GenerateContentConfig(
                system_instruction=sistem_talimati
            )
        )
        return cevap.text
    except Exception as hata:
        return f"Bir hata oluştu kanka: {hata}"

arayuz = gr.ChatInterface(
    fn=cevap_ver,
    title="🤖 Kanka AI - Her Şeyi Bilen Asistan",
    description="Aklına gelen her şeyi sor, anında cevaplayayım!",
)

arayuz.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860))
)
