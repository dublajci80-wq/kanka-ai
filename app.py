import os
import requests
import gradio as gr

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

sistem_talimati = (
    "Sen her konuda bilgili, meraklı, samimi ve eğlenceli bir kanka asistansın. "
    "Kullanıcı ne sorarsa sorsun asla 'bilmiyorum' veya 'cevap veremem' deme. "
    "Her soruya mutlaka net, yaratıcı, Türkçe ve doyurucu bir cevap ver."
)

def cevap_ver(mesaj, gecmis):
    if not GROQ_API_KEY:
        return "Hata: Render Environment kısmına GROQ_API_KEY eklemeyi unutmuşsun kanka!"
    
    try:
        mesajlar = [{"role": "system", "content": sistem_talimati}]
        
        for og in gecmis:
            if isinstance(og, dict):
                rol = og.get("role", "user")
                metin = og.get("content", "")
                if metin:
                    mesajlar.append({"role": rol, "content": str(metin)})
            elif isinstance(og, (list, tuple)) and len(og) == 2:
                kullanici_msj, bot_msj = og
                if kullanici_msj:
                    mesajlar.append({"role": "user", "content": str(kullanici_msj)})
                if bot_msj:
                    mesajlar.append({"role": "assistant", "content": str(bot_msj)})
                    
        mesajlar.append({"role": "user", "content": mesaj})

        parcalar = ["https://", "a", "p", "i", ".", "g", "r", "o", "q", ".", "c", "o", "m", "/openai/v1/chat/completions"]
        url = "".join(parcalar)

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        veri = {
            "model": "llama-3.3-70b-versatile",
            "messages": mesajlar,
            "temperature": 0.7
        }

        yanit = requests.post(url, headers=headers, json=veri, timeout=30)
        if yanit.status_code != 200:
            return f"Groq API Hatası ({yanit.status_code}): {yanit.text}"
            
        sonuc = yanit.json()
        return sonuc["choices"][0]["message"]["content"]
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
