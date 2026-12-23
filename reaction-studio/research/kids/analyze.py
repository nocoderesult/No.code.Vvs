"""Analiza datelor strânse: ce formate, personaje, durate și titluri performează la copii (față de media canalului)."""
import json, glob, re, statistics as st, collections
from pathlib import Path
OUT = Path(__file__).parent
CATS = {
 "cântece": r"\b(song|songs|rhyme|rhymes|sing|singalong|music|cântec|cantec|cântece|cantece|canción|canciones|cancion|música|musica|lied|lieder|comptines?|chansons?|canzon[ei]|baby shark|wheels on the bus|old macdonald|twinkle|lullaby|kinderlieder)\b",
 "învățare": r"\b(learn|learning|colou?rs|numbers|counting|abc|alphabet|phonics|shapes|letters|educational|învățăm|invatam|culori(le)?|cifre(le)?|numere|alfabet(ul)?|aprend[ea]r?|colores|números|apprendre|lernen|imparare)\b",
 "povești": r"\b(story|stories|tales?|bedtime|poveste|povești|povesti|cuentos?|histoires?|geschichten?|storia|fiabe|fairy)\b",
 "amuzant": r"(\b(funny|prank|jokes?|lol|haha|silly|comedy|laugh|amuzant[ea]?|glume|divertido|gracioso|engraçado|drôle|lustig|divertente|fail)\b|😂|🤣|😆)",
 "animale": r"\b(cats?|kittens?|kitty|dogs?|pupp(y|ies)|bears?|pandas?|bunn(y|ies)|rabbits?|ducks?|pigs?|cows?|lions?|tigers?|elephants?|monkeys?|sharks?|fish|frogs?|dino(saur)?s?|t-rex|animals?|pisic[ăa]|c[âa]ine|animale|urs|iepur[ei]|gatos?|perros?|animales|chats?|chiens?|katzen?|hunde?|gatt[oi]|cane|unicorns?|dragons?|penguins?|owls?)\b",
 "vehicule": r"\b(cars?|trucks?|bus|trains?|tractors?|excavators?|fire truck|ambulance|monster trucks?|vehicles?|ma[șs]ini|ma[șs]in[ăa]|camion|tren|autobuz|coche|carro|caminh[ãa]o|voiture|bagger|macchin[ae]|planes?|rockets?)\b",
 "mâncare": r"\b(fruits?|food|ice cream|candy|cake|pizza|banana|apples?|cookies?|chocolate|m[âa]ncare|fructe|[îi]nghe[țt]at[ăa]|comida|helado|frutas?|snacks?)\b",
 "monștri/horror ușor": r"\b(monsters?|zombies?|ghosts?|scary|spooky|halloween|skeleton|vampire|huggy|poppy playtime|skibidi|brainrot|sprunki|catnap|digital circus|smiling critters)\b",
 "bebeluși": r"\b(bab(y|ies)|bebe|bebelu[șs]i?|beb[ée]|newborn|toddlers?)\b",
 "obiceiuri/emoții": r"\b(brush|teeth|potty|bath|sleep|wash hands|healthy|vegetables|emotions|feelings|sharing|manners|sorry|thank you|sick|doctor|boo boo|din[țt]i|somn)\b",
 "ghicitori/provocări": r"\b(guess|quiz|challenge|find|spot|riddles?|would you rather|ghice[șs]te|adivina|devinette)\b",
 "dans/mișcare": r"\b(dance|dancing|freeze|exercise|yoga|workout|brain break|dans|baile|bailar)\b",
 "sărbători": r"\b(christmas|santa|xmas|easter|cr[ăa]ciun|mo[șs]|navidad|no[ëe]l|weihnachten|natale|snow|winter)\b",
 "relaxant/senzorial": r"\b(satisfying|sensory|asmr|slime|relax(ing)?|calm|glow|lullab(y|ies))\b",
 "supereroi": r"\b(superheroe?s?|spider-?man|batman|hulk|superman|avengers)\b",
 "prințese": r"\b(princess(es)?|elsa|frozen|barbie|prin[țt]es[ăa]|princesa)\b",
 "jocuri": r"\b(minecraft|roblox|fortnite|among us|gaming)\b",
}
CRX = {k: re.compile(v, re.I) for k, v in CATS.items()}
def cats(t):
    return [k for k, rx in CRX.items() if rx.search(t or "")]

def per_channel(entries, min_n=10):
    es = [e for e in entries if e and e.get("view_count")]
    if len(es) < min_n:
        return []
    med = st.median([e["view_count"] for e in es]) or 1
    return [dict(id=e["id"], title=(e.get("title") or e.get("description") or "").replace("\n", " "), views=e["view_count"],
                 dur=e.get("duration") or 0, rel=e["view_count"] / med, url=e.get("url") or e.get("webpage_url") or "") for e in es]

yt, tt = [], []
for f in glob.glob(str(OUT / "yt_videos" / "*.json")):
    d = json.load(open(f))
    for r in per_channel(d.get("entries", [])):
        r.update(src="yt", ch=d["channel"], langs=d.get("langs", []))
        yt.append(r)
for f in glob.glob(str(OUT / "tiktok" / "*.json")):
    d = json.load(open(f))
    h = Path(f).stem
    for r in per_channel(d.get("entries", []), 8):
        r.update(src="tt", ch=h)
        tt.append(r)
search = json.load(open(OUT / "yt_search.json"))
shorts_n = sum(1 for f in glob.glob(str(OUT / "yt_channels" / "*.json")) for e in json.load(open(f)).get("entries", []))
print(f"SURSE: YouTube căutări {len(search)} | YouTube Shorts listate {shorts_n} | YouTube clipuri cu vizualizări pe canal {len(yt)} "
      f"({len({r['ch'] for r in yt})} canale) | TikTok {len(tt)} ({len({r['ch'] for r in tt})} conturi)")

def table(rows, name):
    base = sum(1 for r in rows if r["rel"] >= 3) / max(len(rows), 1)
    print(f"\n== {name}: {len(rows)} clipuri, outlieri (≥3x media canalului): {base:.1%}")
    out = []
    for k in CATS:
        rs = [r for r in rows if k in cats(r["title"])]
        if len(rs) < 15:
            continue
        o = sum(1 for r in rs if r["rel"] >= 3) / len(rs)
        out.append((o / max(base, 1e-9), k, len(rs), st.median([r["rel"] for r in rs]), o))
    for lift, k, n, mr, o in sorted(out, reverse=True):
        print(f"  {k:<22} n={n:<5} mediană rel={mr:5.2f}  outlieri={o:5.1%}  lift={lift:4.2f}")
table(yt, "YouTube (clipurile canalelor, față de media canalului)")
table(tt, "TikTok (față de media contului)")

def durs(rows, name, edges):
    print(f"\n== Durate {name}")
    for a, b in zip(edges, edges[1:]):
        rs = [r["rel"] for r in rows if a <= (r["dur"] or 0) < b]
        if len(rs) >= 10:
            print(f"  {a:>4}-{b:<5}s n={len(rs):<5} mediană rel={st.median(rs):5.2f} outlieri={sum(1 for x in rs if x >= 3) / len(rs):5.1%}")
durs(tt, "TikTok", [0, 8, 12, 16, 21, 31, 46, 61, 91, 181, 9999])
durs(yt, "YouTube", [0, 61, 181, 301, 601, 1201, 3601, 99999])

# căutările: cât adună scurtele vs lungi (vizualizări absolute) și pe limbi
print("\n== Căutări YouTube (vizualizări absolute)")
for lang in ["en", "ro", "es", "pt", "fr", "de", "it", "hi"]:
    vs = [e.get("view_count") or 0 for e in search if e.get("_lang") == lang]
    if vs:
        print(f"  {lang}: n={len(vs):<5} mediană={st.median(vs):>12,.0f}")
sh = [e for e in search if (e.get("duration") or 0) and e["duration"] <= 180]
lo = [e for e in search if (e.get("duration") or 0) > 180]
print(f"  scurte ≤3 min: n={len(sh)} mediană={st.median([e.get('view_count') or 0 for e in sh]):,.0f} | lungi: n={len(lo)} mediană={st.median([e.get('view_count') or 0 for e in lo]):,.0f}")

def feats(rows, name):
    out = [r for r in rows if r["rel"] >= 3]
    rest = [r for r in rows if r["rel"] < 1]
    q = lambda rs, pat: sum(1 for r in rs if re.search(pat, r["title"])) / max(len(rs), 1)
    print(f"\n== Titluri {name} (outlieri vs restul)")
    for lab, pat in [("emoji", r"[\U0001F300-\U0001FAFF]"), ("întrebare ?", r"\?"), ("cifre", r"\d"), ("MAJUSCULE", r"\b[A-Z]{4,}\b"),
                     ("#shorts", r"(?i)#shorts"), ("POV/when", r"(?i)\bpov\b|\bwhen\b"), ("nume personaj @", r"@")]:
        print(f"  {lab:<16} outlieri {q(out, pat):5.1%}  rest {q(rest, pat):5.1%}")
    def words(t):
        return set(w.lower().strip("#.,!?…\"'()|:") for w in t.split() if len(w) > 2)
    co = collections.Counter(w for r in out for w in words(r["title"]))
    cr = collections.Counter(w for r in rest for w in words(r["title"]))
    lift = [(w, c, cr.get(w, 0)) for w, c in co.items() if c >= 4]
    lift.sort(key=lambda x: -(x[1] / max(len(out), 1)) / ((x[2] + 1) / max(len(rest), 1)))
    print("  cuvinte supra-reprezentate la outlieri:", ", ".join(w for w, _, _ in lift[:40]))
feats(yt, "YouTube")
feats(tt, "TikTok")

print("\n== TOP 40 outlieri TikTok")
for r in sorted(tt, key=lambda r: -r["rel"])[:40]:
    print(f"  {r['rel']:6.1f}x {r['views']:>11,} {r['dur'] or 0:>4}s @{r['ch']:<22} {r['title'][:80]}")
print("\n== TOP 30 outlieri YouTube")
for r in sorted(yt, key=lambda r: -r["rel"])[:30]:
    print(f"  {r['rel']:6.1f}x {r['views']:>13,} {r['dur'] or 0:>6}s {r['ch'][:24]:<24} {r['title'][:70]}")
print("\n== TOP 25 România (căutări în română, vizualizări absolute)")
for e in sorted([e for e in search if e.get("_lang") == "ro"], key=lambda e: -(e.get("view_count") or 0))[:25]:
    print(f"  {e.get('view_count') or 0:>12,} {e.get('duration') or 0:>6}s {(e.get('channel') or '')[:26]:<26} {(e.get('title') or '')[:70]}")
json.dump(sorted(tt, key=lambda r: -r["rel"]), open(OUT / "tiktok_ranked.json", "w"), ensure_ascii=False)
json.dump(sorted(yt, key=lambda r: -r["rel"]), open(OUT / "youtube_ranked.json", "w"), ensure_ascii=False)
