import os
import io
import requests
from PIL import Image
import gradio as gr
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
HF_TOKEN = os.environ.get("HF_TOKEN")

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

def gorsel_ciz(istek):
    if not istek or not istek.strip():
        raise gr.Error("Kanka önce ne çizmemi istediğini yazmalısın!")
    if not HF_TOKEN:
        raise gr.Error("Render Environment kısmına HF_TOKEN eklemeyi unutmuşsun kanka!")
    
    try:
        ceviri = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Translate this to a short, clear English image prompt. Return ONLY the prompt: {istek}"
        )
        ingilizce_istek = ceviri.text.strip()
    except Exception:
        ingilizce_istek = istek

    parcalar = [
        "https://huggingface.co",
        "hf-inference",
        "models",
        "black-forest-labs",
        "FLUX.1-schnell"
    ]
    API_URL = "/".join(parcalar)
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}

    try:
        yanit = requests.post(API_URL, headers=headers, json={"inputs": ingilizce_istek}, timeout=45)
        if yanit.status_code != 200:
            raise gr.Error(f"Hugging Face Hatası ({yanit.status_code}): {yanit.text}")
        return Image.open(io.BytesIO(yanit.content))
    except gr.Error:
        raise
    except Exception as hata:
        raise gr.Error(f"Bağlantı hatası: {hata}")

with gr.Blocks(title="🤖 Kanka AI") as arayuz:
    gr.Markdown("# 🤖 Kanka AI - Her Şeyi Bilen Asistan\nAklına gelen her şeyi sor veya hayalindeki görseli saniyeler içinde çizdir!")
    
    with gr.Tab("💬 Sohbet Et"):
        gr.ChatInterface(fn=cevap_ver)
        
    with gr.Tab("🎨 Görsel Çiz"):
        with gr.Row():
            with gr.Column():
                cizim_kutusu = gr.Textbox(
                    label="Ne çizmemi istersin kanka?",
                    placeholder="Örn: Pencere kenarında güneşlenen tatlı bir kedi..."
                )
                ciz_butonu = gr.Button("✨ Hemen Çiz", variant="primary")
            with gr.Column():
                cizim_sonucu = gr.Image(label="Çizilen Görsel")
                
        ciz_butonu.click(fn=gorsel_ciz, inputs=cizim_kutusu, outputs=cizim_sonucu)

arayuz.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860))
)
