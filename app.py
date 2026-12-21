import os
import urllib.parse
from io import BytesIO
import requests
from PIL import Image
import gradio as gr
from google import genai

# API İstemcisi (Render'daki GEMINI_API_KEY değişkenini otomatik okur)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# 1. SEKME: Sohbet Fonksiyonu
def kanka_sohbet(mesaj, gecmis):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=mesaj
        )
        return response.text
    except Exception as e:
        return f"Bir hata oluştu kanka: {str(e)}"

# 2. SEKME: Ücretsiz Görsel Oluşturma Fonksiyonu
def gorsel_olustur(istek):
    if not istek:
        return None
    try:
        # 1. Aşama: Türkçe isteği Gemini ile daha kaliteli çizim için İngilizce detaya çevir
        ceviri = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Translate and expand this image prompt into a short, detailed English image generation prompt. Return ONLY the English prompt, nothing else: {istek}"
        )
        ingilizce_tarif = ceviri.text.strip()
        
        # 2. Aşama: Ücretsiz Pollinations.ai üzerinden görseli oluştur
        kodlanmis_tarif = urllib.parse.quote(ingilizce_tarif)
        url = f"https://pollinations.ai{kodlanmis_tarif}?width=1024&height=1024&nologo=true"
        
        yanit = requests.get(url, timeout=45)
        if yanit.status_code == 200:
            return Image.open(BytesIO(yanit.content))
        else:
            raise gr.Error("Görsel sunucusuna şu an ulaşılamıyor, tekrar dene.")
            
    except Exception as e:
        raise gr.Error(f"Görsel oluşturulamadı: {str(e)}")

# Arayüzleri Oluşturma
sohbet_arayuzu = gr.ChatInterface(
    fn=kanka_sohbet,
    title="🤖 Kanka AI - Her Şeyi Bilen Asistan",
    description="Aklına gelen her şeyi sor, anında cevaplayayım!"
)

gorsel_arayuzu = gr.Interface(
    fn=gorsel_olustur,
    inputs=gr.Textbox(label="Ne çizmemi istersin?", placeholder="Örn: Uzayda kaykay yapan kedi, dijital sanat..."),
    outputs=gr.Image(label="Oluşturulan Görsel"),
    title="🎨 Kanka AI - Görsel Stüdyosu",
    description="Hayalindeki görseli Türkçe tarif et, senin için çizeyim!"
)

# İki ekranı tek sitede sekmeler halinde birleştirme
demo = gr.TabbedInterface(
    interface_list=[sohbet_arayuzu, gorsel_arayuzu],
    tab_names=["💬 Sohbet Et", "🎨 Görsel Oluştur"]
)

demo.launch(server_name="0.0.0.0", server_port=10000)
