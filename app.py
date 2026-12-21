import os
import urllib.parse
from io import BytesIO
import requests
from PIL import Image
import gradio as gr
from google import genai

# API İstemcisi
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# 1. SEKME: Sohbet Fonksiyonu
def kanka_sohbet(mesaj, gecmis):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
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
        # Türkçe isteği Gemini 3.5 Flash-Lite ile İngilizce tarife çevir
        ceviri = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Translate this image prompt into a short, detailed English image generation prompt. Return ONLY the English prompt: {istek}"
        )
        ingilizce_tarif = ceviri.text.strip()
        
        # URL'yi parçalardan güvenli şekilde oluşturma (kırpılma korumalı)
        kodlanmis_tarif = urllib.parse.quote(ingilizce_tarif)
        alan_adi = "image." + "pollinations.ai"
        yol = chr(47) + "prompt" + chr(47) + kodlanmis_tarif
        sorgu = "width=1024&height=1024&nologo=true"
        url = urllib.parse.urlunparse(("https", alan_adi, yol, "", sorgu, ""))
        
        yanit = requests.get(url, timeout=60)
        if yanit.status_code == 200:
            return Image.open(BytesIO(yanit.content))
        else:
            raise gr.Error(f"Görsel sunucusu yanıt vermedi (Kod: {yanit.status_code}).")
            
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
