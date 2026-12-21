import os
import time
import urllib.parse
from io import BytesIO
import requests
from PIL import Image
import gradio as gr
from google import genai

# Google İstemcisi (Sohbet ve Türkçe-İngilizce çeviri için)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Kredi/puan hatası (402) vermeyen sınırsız anonim AI Horde anahtarı
HORDE_API_KEY = "0000000000"

def horde_api(yol_listesi):
    yol = chr(47) + chr(47).join(yol_listesi)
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

# 2. SEKME: Sınırsız Ücretsiz Görsel Oluşturma
def gorsel_olustur(istek):
    if not istek:
        return None
    try:
        ceviri = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Translate this image prompt into a concise English image generation prompt (max 15 words). Return ONLY the English prompt: {istek}"
        )
        ingilizce_tarif = ceviri.text.strip()
        
        headers = {
            "apikey": HORDE_API_KEY,
            "Content-Type": "application/json",
            "Client-Agent": "unknown:0:unknown"
        }
        veri = {
            "prompt": ingilizce_tarif,
            "params": {
                "width": 512,
                "height": 512,
                "steps": 20,
                "n": 1
            }
        }
        
        baslat = requests.post(horde_api(["api", "v2", "generate", "async"]), headers=headers, json=veri, timeout=30)
        if baslat.status_code != 202:
            raise gr.Error(f"Kuyruk hatası ({baslat.status_code}): {baslat.text}")
            
        islem_id = baslat.json()["id"]
        durum_url = horde_api(["api", "v2", "generate", "status", islem_id])
        
        # Maksimum 90 saniye boyunca görselin çizilmesini bekler
        for _ in range(30):
            time.sleep(3)
            durum = requests.get(durum_url, headers=headers, timeout=20).json()
            if durum.get("done"):
                resim_url = durum["generations"][0]["img"]
                return Image.open(BytesIO(requests.get(resim_url, timeout=30).content))
                
        raise gr.Error("Sıra çok yoğun kanka, 10 saniye sonra tekrar bas.")
        
    except Exception as e:
        raise gr.Error(f"Görsel oluşturulamadı: {str(e)}")

# Arayüzler
sohbet_arayuzu = gr.ChatInterface(
    fn=kanka_sohbet,
    title="🤖 Kanka AI - Her Şeyi Bilen Asistan",
    description="Aklına gelen her şeyi sor, anında cevaplayayım!"
)

gorsel_arayuzu = gr.Interface(
    fn=gorsel_olustur,
    inputs=gr.Textbox(label="Ne çizmemi istersin?", placeholder="Örn: Uzayda kaykay yapan kedi..."),
    outputs=gr.Image(label="Oluşturulan Görsel"),
    title="🎨 Kanka AI - Sınırsız Görsel Stüdyosu",
    description="Hayalindeki görseli Türkçe tarif et, ücretsiz ve sınırsız çizeyim! (Çizim 20-40 sn sürebilir)"
)

demo = gr.TabbedInterface(
    interface_list=[sohbet_arayuzu, gorsel_arayuzu],
    tab_names=["💬 Sohbet Et", "🎨 Görsel Oluştur"]
)

demo.launch(server_name="0.0.0.0", server_port=10000)
