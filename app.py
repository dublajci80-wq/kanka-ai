import os
import time
import urllib.parse
from io import BytesIO
import requests
from PIL import Image
import gradio as gr
from google import genai

# 1. Google İstemcisi
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# 2. AI Horde Ayarı
HORDE_API_KEY = os.environ.get("HORDE_API_KEY", "0000000000")

def url_olustur(alan_adi, yol_parcalari, sorgu=""):
    yol = chr(47) + chr(47).join(yol_parcalari)
    return urllib.parse.urlunparse(("https", alan_adi, yol, "", sorgu, ""))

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

# 2. SEKME: Yedekli Ücretsiz Görsel Oluşturma (AI Horde + Pollinations Yedek)
def gorsel_olustur(istek):
    if not istek:
        return None
    try:
        # Türkçe isteği İngilizce tarife çevir
        ceviri = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Translate this image prompt into a concise English image generation prompt (max 15 words). Return ONLY the English prompt: {istek}"
        )
        ingilizce_tarif = ceviri.text.strip()
        
        # 1. MOTOR: AI Horde Denemesi
        try:
            headers = {
                "apikey": HORDE_API_KEY,
                "Content-Type": "application/json",
                "Client-Agent": "KankaAI:1.0:dublajci80"
            }
            veri = {
                "prompt": ingilizce_tarif,
                "params": {"width": 512, "height": 512, "steps": 20, "n": 1},
                "models": ["AlbedoBase XL (SDXL)", "Deliberate", "stable_diffusion"]
            }
            baslat_url = url_olustur("aihorde.net", ["api", "v2", "generate", "async"])
            baslat = requests.post(baslat_url, headers=headers, json=veri, timeout=15)
            
            if baslat.status_code == 202:
                islem_id = baslat.json()["id"]
                durum_url = url_olustur("aihorde.net", ["api", "v2", "generate", "status", islem_id])
                for _ in range(15): # Maksimum 45 saniye bekle
                    time.sleep(3)
                    durum = requests.get(durum_url, timeout=15).json()
                    if durum.get("done"):
                        resim_url = durum["generations"][0]["img"]
                        return Image.open(BytesIO(requests.get(resim_url, timeout=20).content))
        except Exception:
            pass # AI Horde 503 verirse veya gecikirse sessizce 2. motora geç

        # 2. MOTOR (YEDEK): Pollinations Klasik Sunucu Denemesi
        kodlanmis_tarif = urllib.parse.quote(ingilizce_tarif)
        yedek_url = url_olustur("image." + "pollinations.ai", ["prompt", kodlanmis_tarif], "width=768&height=768&nologo=true")
        
        for _ in range(2):
            yanit = requests.get(yedek_url, timeout=45)
            if yanit.status_code == 200:
                return Image.open(BytesIO(yanit.content))
            time.sleep(3)

        raise gr.Error("Her iki ücretsiz görsel sunucusu da şu an aşırı yoğun kanka, 15 saniye sonra tekrar dene!")
        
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
    description="Hayalindeki görseli Türkçe tarif et, ücretsiz çizeyim!"
)

demo = gr.TabbedInterface(
    interface_list=[sohbet_arayuzu, gorsel_arayuzu],
    tab_names=["💬 Sohbet Et", "🎨 Görsel Oluştur"]
)

demo.launch(server_name="0.0.0.0", server_port=10000)
