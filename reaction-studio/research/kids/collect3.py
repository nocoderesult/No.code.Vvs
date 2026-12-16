"""Pasul 3: mai multe conturi TikTok iubite de copii (animație, branduri, creatori, „brainrot”, RO)."""
import json, time, subprocess, concurrent.futures as cf
from pathlib import Path
OUT = Path(__file__).parent
LOG = open(OUT / "collect.log", "a", buffering=1)
H = ["pbskids", "cbeebies", "disneyjunior", "disneychannel", "nickelodeon", "gabbysdollhouse", "thewiggles", "moonbugkids", "superwings",
     "robocarpoli", "tayothelittlebus", "pinkfong.official", "pinkfongbabysharkofficial", "talkingtomandfriends", "minions", "illumination",
     "shrek", "sonicthehedgehog", "pokemon", "minecraft", "roblox", "nintendo", "spongebob", "scoobydoo", "tomandjerry", "looneytunes",
     "garfield", "alanbecker", "zachking", "mrbeast", "lankybox", "aphmau", "itsfunneh", "unspeakable", "prestonplayz", "sml",
     "fgteev", "ninjakidztv", "ryanskidsworld", "stokestwins", "salishmatter", "jordanmatter", "dafuqboom", "glitchproductions",
     "gooseworx", "mobentertainment", "jaidenanimations", "theodd1sout", "domics", "illymation", "mrsbench", "italianbrainrot",
     "brainrotitaliano", "tungtungtungsahur", "tralalerotralala", "gascazurli", "zurli", "cantecepentrucopii", "desenepentrucopii",
     "boboiboy", "larvaofficial", "babybus.official", "babybusenglish", "cocomelonlane", "hellokitty", "sanrio", "bluey.official",
     "pawpatrolofficial", "barbie", "hotwheels", "lego", "legofriends", "playdoh", "nerf", "transformers", "peppa.pig", "bebefinnofficial",
     "chuchutvofficial", "littlebabybumofficial", "lellobeeofficial", "morphleofficial", "supersimplesongsofficial", "msrachelofficial",
     "noodleandpals", "danieltigerpbs", "sesame", "elmo", "cookiemonster", "kidsdiana", "vladniki", "skibidi", "amazingdigitalcircus",
     "poppyplaytime", "huggywuggy", "sprunki", "incredibox", "labubu", "popmart", "smilingcritters", "catnap"]
(OUT / "tiktok").mkdir(exist_ok=True)
def tiktok(h):
    if (OUT / "tiktok" / f"{h}.json").exists():
        return 0
    try:
        r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "60", f"https://www.tiktok.com/@{h}"], capture_output=True, text=True, timeout=180)
        d = json.loads(r.stdout) if r.stdout.strip() else {}
    except Exception:
        d = {}
    es = [e for e in d.get("entries", []) if e]
    if len(es) >= 8:
        json.dump(d, open(OUT / "tiktok" / f"{h}.json", "w"), ensure_ascii=False)
    print(time.strftime("%H:%M:%S"), "tiktok", h, len(es), file=LOG)
    return len(es) if len(es) >= 8 else 0
with cf.ThreadPoolExecutor(8) as ex:
    tot = sum(ex.map(tiktok, H))
print(time.strftime("%H:%M:%S"), "TIKTOK2 TOTAL", tot, "from", len(H), file=LOG)
