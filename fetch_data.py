"""شغّله مرة واحدة:  python fetch_data.py
ينزّل المصحف العثماني + التفسير الميسر + نص التجويد، ويحفظهم في data/quran.json"""
import json, os, urllib.request

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mushaf-pwa"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

print("تنزيل النص...")
quran = get("https://api.alquran.cloud/v1/quran/quran-uthmani")["data"]["surahs"]
print("تنزيل التفسير الميسر...")
tafsir = get("https://api.alquran.cloud/v1/quran/ar.muyassar")["data"]["surahs"]

out = []
for s, t in zip(quran, tafsir):
    n = s["number"]
    try:  # نص بعلامات أحكام التجويد (لتلوين المد بدقة)
        tj = get(f"https://api.quran.com/api/v4/quran/verses/uthmani_tajweed?chapter_number={n}")["verses"]
        tj = [v["text_uthmani_tajweed"] for v in tj]
        if len(tj) != len(s["ayahs"]):
            tj = None
    except Exception as e:
        print("  بدون تجويد لسورة", n, e)
        tj = None
    ayat = []
    for i, (a, b) in enumerate(zip(s["ayahs"], t["ayahs"])):
        txt = a["text"]
        if i == 0 and n not in (1, 9):  # شيل البسملة المدمجة
            txt = " ".join(txt.split(" ")[4:])
        ayat.append([txt, b["text"], tj[i] if tj else None])
    out.append({"n": n, "name": s["name"], "ayat": ayat})
    print("تم", n, s["name"])

os.makedirs("data", exist_ok=True)
with open("data/quran.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
print("خلاص: data/quran.json")
