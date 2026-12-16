"""Cercetare „ce le place copiilor”: metadate publice de pe YouTube (căutări + canale) și TikTok (conturi),
la scară mare (mii de clipuri), fără logare și fără ocolirea verificărilor. Analiza o face analyze.py."""
import json, re, subprocess, sys, time, unicodedata, concurrent.futures as cf
from pathlib import Path
OUT = Path(__file__).parent
YT = ["yt-dlp", "--js-runtimes", "node", "--flat-playlist", "-J", "--no-warnings"]
LOG = open(OUT / "collect.log", "a", buffering=1)
def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=LOG)

Q = {
 "en": ["nursery rhymes for kids", "kids songs", "baby songs", "cartoons for kids", "kids cartoon shorts", "funny cartoon for kids",
        "learn colors for toddlers", "learn numbers for kids", "abc song for kids", "phonics song", "animal sounds for kids",
        "bedtime stories for kids", "kids animation", "toddler learning video", "baby shark", "wheels on the bus", "kids dance song",
        "brain break for kids", "kids educational cartoon", "dinosaur cartoon for kids", "truck cartoon for kids",
        "monster truck cartoon for kids", "superhero cartoon for kids", "funny animation shorts kids", "cute animation shorts",
        "preschool cartoon", "fruit cartoon for kids", "cocomelon", "bluey", "peppa pig", "ms rachel", "blippi", "pinkfong",
        "super simple songs", "kids shorts", "satisfying animation for kids", "baby sensory video", "lullaby for babies",
        "counting song for kids", "shapes song for kids", "guess the animal for kids", "kids jokes cartoon", "learn english for kids",
        "kids riddles cartoon", "would you rather kids", "spot the difference for kids", "kids story animation", "funny baby cartoon",
        "potty training song", "good habits song for kids", "emotions song for kids", "kids monster cartoon funny", "cat cartoon for kids",
        "dog cartoon for kids", "kids shorts animation funny", "cartoon for toddlers shorts"],
 "ro": ["cântece pentru copii", "cantece pentru copii", "desene animate pentru copii", "povești pentru copii", "desene animate in romana",
        "cântece pentru copii mici", "învățăm culorile", "învățăm cifrele", "alfabetul pentru copii", "gașca zurli",
        "cantece pentru bebelusi", "povesti de adormit copiii", "desene animate dublate in romana", "cântece de grădiniță",
        "cantece pentru copii animate", "desene animate scurte pentru copii"],
 "es": ["canciones infantiles", "dibujos animados para niños", "cuentos infantiles"],
 "pt": ["musica infantil", "desenho animado infantil"],
 "fr": ["comptines pour enfants", "dessin animé pour enfants"],
 "de": ["kinderlieder", "zeichentrick für kinder"],
 "it": ["canzoni per bambini", "cartoni animati per bambini"],
 "hi": ["hindi rhymes for kids", "kids cartoon hindi"],
}

def run_json(cmd, timeout=300):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return json.loads(r.stdout) if r.stdout.strip() else None
    except Exception as e:
        return None

def yt_search(item):
    lang, q = item
    d = run_json(YT + [f"ytsearch60:{q}"])
    es = [e for e in (d or {}).get("entries", []) if e]
    for e in es:
        e["_lang"], e["_query"] = lang, q
    log("yt search", lang, q, len(es))
    return es

# 1) căutări YouTube
items = [(l, q) for l, qs in Q.items() for q in qs]
search = {}
with cf.ThreadPoolExecutor(6) as ex:
    for es in ex.map(yt_search, items):
        for e in es:
            search.setdefault(e["id"], e)
json.dump(list(search.values()), open(OUT / "yt_search.json", "w"), ensure_ascii=False)
log("YT SEARCH TOTAL", len(search))

# 2) canalele cele mai prezente → lista lor de Shorts (pentru „outlieri” față de media canalului)
chans = {}
for e in search.values():
    cid = e.get("channel_id") or e.get("channel_url")
    if not cid:
        continue
    c = chans.setdefault(cid, {"name": e.get("channel") or e.get("uploader") or "", "url": e.get("channel_url") or "", "views": 0, "n": 0, "langs": set()})
    c["views"] += e.get("view_count") or 0
    c["n"] += 1
    c["langs"].add(e["_lang"])
ranked = sorted(chans.items(), key=lambda kv: -kv[1]["views"])
picked = [kv for kv in ranked[:70]]
ro = [kv for kv in ranked if "ro" in kv[1]["langs"]][:20]
for kv in ro:
    if kv not in picked:
        picked.append(kv)
(OUT / "yt_channels").mkdir(exist_ok=True)
def yt_channel(kv):
    cid, c = kv
    url = c["url"] or f"https://www.youtube.com/channel/{cid}"
    d = run_json(YT + ["--playlist-end", "60", url.rstrip("/") + "/shorts"], timeout=240)
    es = [e for e in (d or {}).get("entries", []) if e]
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", cid)[-40:]
    json.dump({"channel": c["name"], "url": url, "langs": sorted(c["langs"]), "entries": es}, open(OUT / "yt_channels" / f"{safe}.json", "w"), ensure_ascii=False)
    log("yt channel", c["name"], len(es))
    return len(es)
with cf.ThreadPoolExecutor(6) as ex:
    tot = sum(ex.map(yt_channel, picked))
log("YT CHANNEL SHORTS TOTAL", tot, "from", len(picked), "channels")

# 3) TikTok: conturi cunoscute de copii/familie + aceleași canale găsite pe YouTube
SEEDS = ["cocomelon", "pinkfong", "pinkfongbabyshark", "bluey", "blueyofficial", "peppapig", "peppapigofficial", "msrachel",
         "msrachelforlittles", "blippi", "supersimple", "supersimplesongs", "littleangel", "littleangelofficial", "bebefinn",
         "chuchutv", "morphle", "heyduggee", "numberblocks", "alphablocks", "sesamestreet", "pawpatrol", "kidsdianashow",
         "vladandniki", "likenastya", "gekkosgarage", "littlebabybum", "babybus", "babybusofficial", "lellobee", "mylittlepony",
         "pocoyo", "pocoyoenglish", "masha", "mashaandthebear", "zigandsharko", "oggyandthecockroaches", "larva", "larvatuba",
         "cartoonnetwork", "nickjr", "disneyjunior", "toonsquad", "talkingtom", "mytalkingtom", "outfit7", "gaskazurli"]
def handles(name, url):
    out = set()
    h = url.rsplit("/", 1)[-1].lstrip("@") if url else ""
    if h and not h.startswith("UC"):
        out.add(h.lower())
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    out.add(re.sub(r"[^a-z0-9._]", "", n))
    return [x for x in out if 3 <= len(x) <= 24]
todo = list(dict.fromkeys(SEEDS + [h for cid, c in picked for h in handles(c["name"], c["url"])]))
(OUT / "tiktok").mkdir(exist_ok=True)
def tiktok(h):
    d = run_json(["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "60", f"https://www.tiktok.com/@{h}"], timeout=180)
    es = [e for e in (d or {}).get("entries", []) if e]
    if len(es) >= 8:
        json.dump(d, open(OUT / "tiktok" / f"{h}.json", "w"), ensure_ascii=False)
    log("tiktok", h, len(es))
    return len(es) if len(es) >= 8 else 0
with cf.ThreadPoolExecutor(8) as ex:
    tot = sum(ex.map(tiktok, todo))
log("TIKTOK TOTAL", tot, "from", len(todo), "handles tried")
log("DONE")
