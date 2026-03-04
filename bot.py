import requests
from bs4 import BeautifulSoup
import time
import json

# ==========================
# CONFIGURAÇÕES
# ==========================

TELEGRAM_TOKEN = "8686614222:AAGlnstFXe8SW8ueHp92MmW1LaKr2T4jWMQ"
CHAT_ID = "1500457468"

URLS = [
    "https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/estado-rs?pe=80000&q=hb20",
    "https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/estado-rs?pe=80000&q=polo"
]

INTERVALO = 300  # 5 minutos (300 segundos)

ARQUIVO_IDS = "anuncios_enviados.json"

# ==========================
# FUNÇÕES
# ==========================

def enviar_telegram(mensagem):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": mensagem
    }
    requests.post(url, data=payload)

def carregar_ids():
    try:
        with open(ARQUIVO_IDS, "r") as f:
            return set(json.load(f))
    except:
        return set()

def salvar_ids(ids):
    with open(ARQUIVO_IDS, "w") as f:
        json.dump(list(ids), f)

def verificar_olx():
    enviados = carregar_ids()

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    for url in URLS:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")

        anuncios = soup.find_all("a", href=True)

        for anuncio in anuncios:
            link = anuncio["href"]

            if "/d/" in link:  # padrão dos anúncios
                if not link.startswith("http"):
                    link = "https://www.olx.com.br" + link

                if link not in enviados:
                    titulo = anuncio.get_text(strip=True)

                    if titulo:
                        mensagem = f"🚗 Novo anúncio encontrado!\n\n{titulo}\n{link}"
                        enviar_telegram(mensagem)
                        print("Enviado:", titulo)

                        enviados.add(link)

    salvar_ids(enviados)

# ==========================
# LOOP PRINCIPAL
# ==========================

print("Bot iniciado...")

while True:
    try:
        verificar_olx()
    except Exception as e:
        print("Erro:", e)

    time.sleep(INTERVALO)
