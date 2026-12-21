import os
from io import BytesIO
from PIL import Image
import gradio as gr
from google import genai
from google.genai.types import GenerateContentConfig

# API İstemcisi (Render'daki GEMINI_API_KEY değişkenini otomatik okur)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# 1. SEKME: Mevcut Sohbet Fonksiyonun
def kanka_sohbet(mesaj, gecmis):
    # Buraya kendi mevcut sohbet kodunu koyabilirsin
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=mesaj
    )
    return response.text

# 2. SEKME: Yeni Görsel Oluşturma Fonksiyonu
def gorsel_olustur(istek):
    if not istek:
        return None
    
    # Gemini Nano Banana modeli ile görsel üretimi
    response = client.models.generate_content(
        model="gemini-nano-banana-3",
        contents=istek,
        config=GenerateContentConfig(response_modalities=["IMAGE"])
    )
    
    # Gelen görsel verisini Python Image nesnesine çevirme
    for part in response.candidates[0].content.parts:
        if part.inline_data:
            return Image.open(BytesIO(part.inline_data.data))
    return None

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
    description="Hayalindeki görseli tarif et, senin için çizeyim!"
)

# İki ekranı tek sitede sekmeler halinde birleştirme
demo = gr.TabbedInterface(
    interface_list=[sohbet_arayuzu, gorsel_arayuzu],
    tab_names=["💬 Sohbet Et", "🎨 Görsel Oluştur"]
)

demo.launch(server_name="0.0.0.0", server_port=10000)
