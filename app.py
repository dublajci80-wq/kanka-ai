import os
import time
import urllib.parse
from io import BytesIO
import requests
from PIL import Image
import gradio as gr
from google import genai

# 1. Google İstemcisi (Sohbet ve çeviri için)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# 2. AI Horde Ayarı (Render Environment sekmesinden HORDE_API_KEY okur)
HORDE_API_KEY = os.environ.get("HORDE_API_KEY", "0000000000")

def horde_url(yol_parcalari):
    yol = chr(47) + chr(47).join(yol_parcalari)
    return urllib.parse.urlunparse(("https", "aihorde.net", yol, "", "", ""))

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

# 2. SEKME: Sınırsız Ücretsiz Görsel Oluşturma (AI Horde)
def gorsel_olustur(istek):
    if not istek:
        return None
    try:
        # Türkçe isteği Gemini ile İngilizce detaylı tarife çevir
        ceviri = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Translate this image prompt into a detailed English image generation prompt. Return ONLY the English prompt: {istek}"
        )
        ingilizce_tarif = ceviri.text.strip()
        
        # AI Horde görsel üretim kuyruğuna istek gönder
        headers = {
            "apikey": HORDE_API_KEY,
            "Content-Type": "application/json",
            "Client-Agent": "KankaAI:1.0:dublajci80"
        }
        veri = {
            "prompt": ingilizce_tarif,
            "params": {
                "width": 512,
                "height": 512,
                "steps": 25,
                "n": 1
            },
            "models": ["AlbedoBase XL (SDXL)", "Deliberate", "stable_diffusion"]
        }
        
        baslat_url = horde_url(["api", "v2", "generate", "async"])
        baslat = requests.post(baslat_url, headers=headers, json=veri, timeout=30)
        if baslat.status_code != 202:
            raise gr.Error(f"Sunucu kuyruğa alamadı ({baslat.status_code}): {baslat.text}")
            
        islem_id = baslat.json()["id"]
        durum_url = horde_url(["api", "v2", "generate", "status", islem_id])
        
        # Görselin çizilmesini bekle (maksimum 90 saniye)
        for _ in range(30):
            time.sleep(3)
            durum = requests.get(durum_url, timeout=20).json()
            if durum.get("done"):
                resim_url = durum["generations"][0]["img"]
                resim_verisi = requests.get(resim_url, timeout=30).content
                return Image.open(BytesIO(resim_verisi))
                
        raise gr.Error("Çizim sırası çok yoğun, lütfen tekrar dene kanka.")
        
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
    title="🎨 Kanka AI - Sınırsız Görsel Stüdyosu",
    description="Hayalindeki görseli Türkçe tarif et, ücretsiz ve sınırsız çizeyim! (Çizim 15-30 sn sürebilir)"
)

# İki ekranı tek sitede sekmeler halinde birleştirme
demo = gr.TabbedInterface(
    interface_list=[sohbet_arayuzu, gorsel_arayuzu],
    tab_names=["💬 Sohbet Et", "🎨 Görsel Oluştur"]
)

demo.launch(server_name="0.0.0.0", server_port=10000)
