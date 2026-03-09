import requests
import time
from telegram import Bot

TOKEN = "8692668836:AAEPFPdraUN4dnc9OEOlVUmv_6-0ITxDnvo"
CHAT_ID = -1003108015866
API_KEY = "530d065b99ebcfe2513bfad3234a8ed3"

bot = Bot(token=TOKEN)

headers = {
    "x-apisports-key": API_KEY
}

sent_matches = set()

def get_live_matches():
    url = "https://v3.football.api-sports.io/fixtures?live=all"
    r = requests.get(url, headers=headers)
    return r.json()["response"]

def get_stats(fid):
    url = f"https://v3.football.api-sports.io/fixtures/statistics?fixture={fid}"
    r = requests.get(url, headers=headers)
    return r.json()["response"]

def val(stats,name):
    for s in stats:
        if s["type"] == name:
            if s["value"] is None:
                return 0
            if "%" in str(s["value"]):
                return int(s["value"].replace("%",""))
            return int(s["value"])
    return 0

def goal_probability(shots,on_target,attacks,corners,minute):

    xg_sim = (
        shots*0.05 +
        on_target*0.15 +
        attacks*0.01 +
        corners*0.03
    )

    pressure = (
        shots*1.3 +
        on_target*2.8 +
        attacks*0.25 +
        corners*1.1
    )

    prob = int(min(90, (xg_sim*40)+(pressure/5)+(minute*0.2)))

    return prob

def analyze(match):

    fid = match["fixture"]["id"]

    if fid in sent_matches:
        return None

    minute = match["fixture"]["status"]["elapsed"]

    if minute is None or minute < 52:
        return None

    home = match["teams"]["home"]["name"]
    away = match["teams"]["away"]["name"]

    gh = match["goals"]["home"] or 0
    ga = match["goals"]["away"] or 0

    total_goals = gh+ga

    stats = get_stats(fid)

    if len(stats) < 2:
        return None

    h = stats[0]["statistics"]
    a = stats[1]["statistics"]

    shots = val(h,"Total Shots")+val(a,"Total Shots")
    on_target = val(h,"Shots on Goal")+val(a,"Shots on Goal")
    attacks = val(h,"Dangerous Attacks")+val(a,"Dangerous Attacks")
    corners = val(h,"Corner Kicks")+val(a,"Corner Kicks")

    prob = goal_probability(shots,on_target,attacks,corners,minute)

    if total_goals <= 1 and prob >= 70:

        text=f"""
🚨 CANLI GOL SİNYALİ

⚽ {home} vs {away}

⏱ Dakika: {minute}

📊 Şut: {shots}
🎯 İsabetli: {on_target}
🔥 Tehlikeli Atak: {attacks}
🚩 Korner: {corners}

📈 Gol İhtimali: %{prob}

🎯 TAHMİN: 1.5 ÜST
"""

        sent_matches.add(fid)

        return text

    return None


def scan():

    matches=get_live_matches()

    for m in matches:

        r=analyze(m)

        if r:

            bot.send_message(chat_id=CHAT_ID,text=r)

while True:

    try:

        scan()

    except Exception as e:

        print("Hata:",e)

    time.sleep(120)
