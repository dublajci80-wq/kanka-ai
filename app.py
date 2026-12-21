import os
from io import BytesIO
from PIL import Image
import gradio as gr
from google import genai
from google.genai.types import GenerateContentConfig

# API İstemcisi (Render'daki GEMINI_API_KEY değişkenini otomatik okur)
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

# 2. SEKME: Görsel Oluşturma Fonksiyonu
def gorsel_olustur(istek):
    if not istek:
        return None
    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite-image",
            contents=istek,
            config=GenerateContentConfig(response_modalities=["IMAGE"])
        )
        
        for part in response.candidates[0].content.parts:
            if part.inline_data:
                return Image.open(BytesIO(part.inline_data.data))
        return None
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
    description="Hayalindeki görseli tarif et, senin için çizeyim!"
)

# İki ekranı tek sitede sekmeler halinde birleştirme
demo = gr.TabbedInterface(
    interface_list=[sohbet_arayuzu, gorsel_arayuzu],
    tab_names=["💬 Sohbet Et", "🎨 Görsel Oluştur"]
)

demo.launch(server_name="0.0.0.0", server_port=10000)
import os
from io import BytesIO
from PIL import Image
import gradio as gr
from google import genai
from google.genai.types import GenerateContentConfig

# API İstemcisi (Render'daki GEMINI_API_KEY değişkenini otomatik okur)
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

# 2. SEKME: Görsel Oluşturma Fonksiyonu
def gorsel_olustur(istek):
    if not istek:
        return None
    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite-image",
            contents=istek,
            config=GenerateContentConfig(response_modalities=["IMAGE"])
        )
        
        for part in response.candidates[0].content.parts:
            if part.inline_data:
                return Image.open(BytesIO(part.inline_data.data))
        return None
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
    description="Hayalindeki görseli tarif et, senin için çizeyim!"
)

# İki ekranı tek sitede sekmeler halinde birleştirme
demo = gr.TabbedInterface(
    interface_list=[sohbet_arayuzu, gorsel_arayuzu],
    tab_names=["💬 Sohbet Et", "🎨 Görsel Oluştur"]
)

demo.launch(server_name="0.0.0.0", server_port=10000)
