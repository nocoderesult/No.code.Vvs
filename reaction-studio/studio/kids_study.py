"""Studiul conturilor care cresc repede, prin API-urile oficiale (nu prin scraping):

- Instagram: Business Discovery (Graph API) — datele publice ale altui cont Business/Creator, văzute din contul
  nostru Business: descrierea, urmăritorii, postările cu textul lor, ora postării, like-uri, comentarii și adresa
  clipului (pentru analiza cadrelor). Merge doar pentru conturi Business/Creator.
- Instagram: Hashtag Search (top_media) — postările de top de la un hashtag (fără numele contului).
- YouTube: Data API v3 (căutare, statistici de canal și de clip, titluri, descrieri, etichete, plus ultimele
  clipuri ale celor mai mari canale găsite, pentru ritmul și orele de postare), cu autorizarea „youtube.readonly”.

Rulează pe GitHub Actions (acolo sunt token-urile): .github/workflows/blup-studiu.yml. Rezultatul (JSON + câteva
clipuri, pentru analiza cadrelor) se criptează cu cheia publică a strategului înainte să devină artifact, fiindcă
repo-ul e public: clipurile altor creatori nu ajung la nimeni altcineva. În jurnale (publice) se scriu doar cifre,
iar numele conturilor sunt mascate.

Studiul mare (regula: când se cere studiu, minim 300 de conturi și clipurile lor): peste 30 de conturi într-o
pornire, fiecare cont se ia cu o singură cerere (profil + ultimele 50 de postări), mai multe deodată, cu pauze
singure când API-ul spune că ne apropiem de limită. Pentru fiecare cont rămân: grila ultimelor 12 postări (cum arată
profilul), coperțile clipurilor fără adresă (muzică cu drepturi) și, pentru clipurile cu cele mai multe like-uri:
o foaie cu 8 cadre, primul cadru mare (cârligul), cifrele pe cadre (lumină, saturație, cald/rece, mișcare, tăieturi)
și volumul (LUFS); clipul cu cele mai multe like-uri rămâne și ca o copie mică. Un cont poate avea variante
(„a_b|a.b”): se ia prima care există.

  python -m studio.kids_study cheie DIR            # perechea de chei; afișează cheia publică pentru workflow
  python -m studio.kids_study deschide ART CHEIE OUT  # decriptează artifactul descărcat (ART = dosarul lui)
  IG_STUDY=cont1,cont2 IG_TAGS=tag1,tag2 YT_STUDY="interogare 1|interogare 2" python -m studio.kids_study
"""
from __future__ import annotations

import base64
import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import requests

from .publish.meta import G

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("STUDY_OUT") or ROOT / "data" / "study")

MEDIA_FULL = ("id,caption,timestamp,like_count,comments_count,media_type,media_product_type,media_url,thumbnail_url,"
              "permalink")
MEDIA_MIN = "id,caption,timestamp,like_count,comments_count,media_type,media_url,permalink"
PROFILE = "username,name,biography,website,followers_count,follows_count,media_count,profile_picture_url"


# Limitele Graph API: la aceste coduri aștept și reîncerc (4 aplicație, 17 utilizator, 32 pagină, 613 apeluri pe oră,
# 80001/80002/80008 limitele pe cont Instagram); antetele „usage” spun cât am consumat, în procente.
RATE_CODES = {4, 17, 32, 613, 80001, 80002, 80008}
# Limita pe oră a aplicației: studiul se oprește la PLAFON la sută, iar paginile vechi la LOC_PAGINI, ca să încapă toate conturile. Cifrele
# postărilor noastre par să aibă altă limită (pe 25 decembrie s-au citit toate cu asta plină), dar rezerva rămâne.
PLAFON, LOC_PAGINI = 90, 75
_LOCK = threading.Lock()
_STOP = threading.Event()
_STATE = {"pause_until": 0.0, "calls": 0, "throttled": 0, "usage_max": 0, "strikes": 0, "deadline": 1e18,
          "cap": 101, "capped": False}


def _usage(r: requests.Response) -> int:
    """Consumul din antete, în procente (aplicația + Instagram); ultimele valori rămân în _STATE["uz"] pentru jurnal."""
    vals: list = []
    comp: dict = {}
    try:
        for h, tag in (("x-app-usage", "app"), ("x-business-use-case-usage", "ig"), ("x-ad-account-usage", "ad")):
            raw = r.headers.get(h)
            if not raw:
                continue
            d = json.loads(raw)
            if tag == "ig":
                for lst in d.values():
                    for u in lst:
                        for k in ("call_count", "total_cputime", "total_time"):
                            comp[f"ig_{k.split('_')[-1]}"] = max(comp.get(f"ig_{k.split('_')[-1]}", 0), u.get(k, 0))
                        if u.get("estimated_time_to_regain_access"):
                            comp["ig_wait_min"] = u["estimated_time_to_regain_access"]
            else:
                for k, v in d.items():
                    if isinstance(v, (int, float)):
                        comp[f"{tag}_{k.split('_')[-1]}"] = v
            vals += [v for k, v in comp.items() if not k.endswith("wait_min")]
    except (ValueError, AttributeError, TypeError):
        pass
    if comp:
        _STATE["uz"] = comp
    return int(max(vals)) if vals else 0


def _get(url: str, params: dict) -> requests.Response | None:
    """GET cu pauze la limite; None dacă rețeaua cade de tot. Nu scrie niciodată adresa (are numele și cheia)."""
    r = None
    for attempt in range(4):
        if _STOP.is_set() or time.time() > _STATE["deadline"] + 60:
            return r
        wait = _STATE["pause_until"] - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            r = requests.get(url, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(4 * (attempt + 1))
            continue
        u = _usage(r)
        code = None
        if r.status_code != 200:
            try:
                code = r.json().get("error", {}).get("code")
            except ValueError:
                pass
        with _LOCK:
            _STATE["calls"] += 1
            _STATE["usage_max"] = max(_STATE["usage_max"], u)
            if _STATE["calls"] % 20 == 0 and _STATE.get("uz"):
                print("consum: " + ", ".join(f"{k} {v}" for k, v in sorted(_STATE["uz"].items())), flush=True)
            if u >= _STATE["cap"]:  # lăsăm loc postărilor automate (aceeași aplicație): mă opresc, reiau peste o oră
                _STATE["capped"] = True
                _STOP.set()
            elif u >= 85:
                _STATE["pause_until"] = max(_STATE["pause_until"], time.time() + 90)
            if code in RATE_CODES or r.status_code in (429, 500, 502, 503):
                _STATE["throttled"] += 1
                _STATE["strikes"] += 1
                _STATE["pause_until"] = max(_STATE["pause_until"], time.time() + 45 * (attempt + 1))
                if _STATE["strikes"] >= 8:  # limita nu trece: opresc cererile noi, păstrez ce am
                    _STOP.set()
                retry = True
            else:
                _STATE["strikes"] = 0
                retry = False
        if not retry:
            return r
    return r


def _bd(username: str, media: str, after: str | None = None) -> requests.Response | None:
    uid, tok = os.environ["IG_EN_USER_ID"], os.environ["IG_EN_TOKEN"]
    edge = f"media.after({after}).limit(50){{{media}}}" if after else f"media.limit(50){{{media}}}"
    head = "" if after else PROFILE + ","
    return _get(f"{G}/{uid}", {"fields": f"business_discovery.username({username}){{{head}{edge}}}",
                               "access_token": tok})


def _err(r: requests.Response | None) -> str:
    if r is None:
        return "rețea"
    try:
        return r.json().get("error", {}).get("message", r.text[:200])
    except ValueError:
        return r.text[:200]


def _pagina(username: str, prof: dict, media: str) -> bool:
    """Încă 50 de postări, mai vechi, la un profil deja citit; False când nu mai sunt sau când Meta nu mai răspunde."""
    r = _bd(username, media, prof["after"]) if prof.get("after") else None
    if r is None or r.status_code != 200:
        return False
    m = r.json()["business_discovery"].get("media", {})
    prof["media"] += m.get("data", [])
    prof["after"] = m.get("paging", {}).get("cursors", {}).get("after")
    return True


def _one(username: str, pages: int) -> dict:
    media = MEDIA_FULL
    r = _bd(username, media)
    if r is not None and r.status_code != 200 and "nonexisting field" in _err(r).lower():
        media = MEDIA_MIN  # unele câmpuri nu există la toate versiunile: reîncerc cu setul minim
        r = _bd(username, media)
    if r is None or r.status_code != 200:
        return {"username": username, "error": _err(r)}
    bd = r.json()["business_discovery"]
    m = bd.get("media", {})
    bd["media"], bd["after"], bd["campuri"] = m.get("data", []), m.get("paging", {}).get("cursors", {}).get("after"), media
    for _ in range(pages - 1):
        if not _pagina(username, bd, media):
            break
    return bd


def ig_discovery(entry: str, pages: int = 3) -> dict:
    """Profilul public + până la pages×50 postări (cele mai noi întâi). „a|b” = variante ale aceluiași cont."""
    prof: dict = {"username": entry, "error": "gol"}
    tried = []
    for u in [x.strip().lstrip("@") for x in entry.split("|") if x.strip()]:
        tried.append(u)
        prof = _one(u, pages)
        if "error" not in prof or _STOP.is_set():
            break
    prof["entry"], prof["tried"] = entry, tried
    return prof


def pe_rand(ig: list[str], pages: int) -> list[dict]:
    """Prima pagină la toate conturile, abia apoi postările mai vechi, întâi la conturile cu lecții (de la ele vin urmăritorii) și numai cât
    consumul stă sub LOC_PAGINI. Pe 25 decembrie se citeau câte trei pagini la rând și ultimele zece conturi rămâneau pe dinafară."""
    from . import kids_creators as kc
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        prof = list(ex.map(lambda e: {"username": e, "entry": e, "error": "neprocesat"} if _STOP.is_set() else ig_discovery(e, 1), ig))
    cu = [p for p in prof if "error" not in p]
    for p in sorted(cu, key=lambda p: kc.fel(p["media"]) != "lectii"):
        for _ in range(pages - 1):
            if _STOP.is_set() or _STATE["usage_max"] >= LOC_PAGINI or not _pagina(p["username"], p, p["campuri"]):
                break
    return prof


def ig_hashtags(tags: list[str]) -> dict:
    """Postările de top de la fiecare hashtag (Instagram nu dă numele contului aici, doar textul și cifrele)."""
    uid, tok = os.environ["IG_EN_USER_ID"], os.environ["IG_EN_TOKEN"]
    out: dict = {}
    for t in tags:
        r = _get(f"{G}/ig_hashtag_search", {"user_id": uid, "q": t, "access_token": tok})
        if r is None or r.status_code != 200 or not r.json().get("data"):
            out[t] = {"error": _err(r) if r is None or r.status_code != 200 else "negăsit"}
            continue
        hid = r.json()["data"][0]["id"]
        got: list = []
        url, params = f"{G}/{hid}/top_media", {"user_id": uid, "fields": MEDIA_MIN, "limit": 50, "access_token": tok}
        for _ in range(2):
            r = _get(url, params or {})
            if r is None or r.status_code != 200:
                if not got:
                    got = [{"error": _err(r)}]
                break
            got += r.json().get("data", [])
            url, params = r.json().get("paging", {}).get("next"), None
            if not url:
                break
        out[t] = {"id": hid, "top": got}
    return out


def tag_videos(res: dict, per_tag: int, deadline: float) -> dict:
    """Clipurile de top de la hashtaguri: foaia de cadre, primul cadru și cifrele (copie mică la primele 30)."""
    d = OUT / "tags"
    d.mkdir(parents=True, exist_ok=True)
    pick: dict = {}
    for t, v in res.items():
        for m in sorted(_videos(v.get("top", [])), key=lambda m: -_likes(m))[:per_tag]:
            pick[m["id"]] = m
    order = sorted(pick.values(), key=lambda m: -_likes(m))
    small = {m["id"] for m in order[:30]}

    def one(m: dict) -> tuple[str, dict]:
        if time.time() > deadline - 60:
            return m["id"], {"error": "timp"}
        f = d / f"{m['id']}.mp4"
        if not _fetch(m.get("media_url"), f):
            return m["id"], {"error": "descărcare"}
        try:
            return m["id"], analyse(f, d / m["id"], small=m["id"] in small)
        finally:
            f.unlink(missing_ok=True)

    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        return dict(ex.map(one, order))


def _fetch(url: str | None, f: Path, limit_mb: int = 80) -> bool:
    if not url:
        return False
    try:
        with requests.get(url, timeout=120, stream=True) as r:
            r.raise_for_status()
            n = 0
            with open(f, "wb") as fh:
                for chunk in r.iter_content(1 << 16):
                    n += len(chunk)
                    if n > limit_mb << 20:
                        raise requests.RequestException("prea mare")
                    fh.write(chunk)
        return True
    except (requests.RequestException, OSError):
        f.unlink(missing_ok=True)
        return False


def _videos(items: list[dict]) -> list[dict]:
    return [m for m in items if m.get("media_type") == "VIDEO" and m.get("media_url")]


def _measured(prof: dict) -> int:
    """Câte clipuri ale contului au fost chiar măsurate (fără cele cu eroare)."""
    return sum(1 for v in prof.get("analysed", {}).values() if "error" not in v)


def _likes(m: dict) -> int:
    try:
        return int(m.get("like_count") or 0)
    except (TypeError, ValueError):
        return 0


def _sarite(media: list[dict], zile: float = 5, de_ori: float = 3, cate: int = 3) -> list[dict]:
    """Clipurile din ultimele zile care au trecut mult peste mediana contului: pe ele le citim în fiecare zi."""
    now = dt.datetime.now(dt.timezone.utc)

    def ore(m: dict) -> float:
        try:
            return (now - dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")).total_seconds() / 3600
        except (KeyError, TypeError, ValueError):
            return 1e9

    vechi = sorted(_likes(m) for m in media if m.get("media_type") == "VIDEO" and ore(m) > 24)
    if len(vechi) < 8:
        return []
    med = max(20, vechi[len(vechi) // 2])
    return sorted((m for m in media if m.get("media_type") == "VIDEO" and ore(m) < 24 * zile and _likes(m) >= de_ori * med),
                  key=lambda m: -_likes(m))[:cate]


_FF: dict = {}
_FF_LOCK = threading.Lock()


def ffmpeg() -> str | None:
    """ffmpeg din sistem sau, dacă lipsește din runner, binarul static din pachetul imageio-ffmpeg. Se caută o
    singură dată, sub lacăt (firele de lucru îl cer deodată)."""
    with _FF_LOCK:
        if "exe" not in _FF:
            _FF["exe"] = shutil.which("ffmpeg") or _static_ffmpeg()
        return _FF["exe"]


def _static_ffmpeg() -> str | None:
    """Trei încercări, cu proba binarului; motivul eșecului ajunge în jurnal (un lot întreg s-a pierdut fără el)."""
    why = "?"
    for attempt in range(3):
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "imageio-ffmpeg"],
                           check=True, capture_output=True, text=True, timeout=300)
            # într-un proces nou: cel curent poate ține minte dosarul de pachete dinainte de instalare
            exe = subprocess.run([sys.executable, "-c", "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"],
                                 check=True, capture_output=True, text=True, timeout=60).stdout.strip()
            if subprocess.run([exe, "-version"], capture_output=True, timeout=30).returncode == 0:
                return exe
            why = "binarul nu pornește"
        except (subprocess.SubprocessError, OSError) as e:
            why = ((getattr(e, "stderr", None) or str(e)).strip().splitlines() or ["?"])[-1][:200]
        time.sleep(4 * (attempt + 1))
    print(f"ffmpeg lipsește: {why}", flush=True)
    return None


def _probe(ff: str, f: Path) -> dict:
    p = subprocess.run([ff, "-hide_banner", "-i", str(f)], capture_output=True, text=True, timeout=120)
    e = p.stderr
    out: dict = {"audio": " Audio: " in e}
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e)
    if m:
        out["dur"] = round(int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]), 2)
    m = re.search(r"Video: [^\n]*?, (\d{2,5})x(\d{2,5})", e)
    if m:
        out["w"], out["h"] = int(m[1]), int(m[2])
    m = re.search(r"([\d.]+) fps", e)
    if m:
        out["fps"] = float(m[1])
    return out


def _series(stats: Path) -> list[list[float]]:
    """Cadrele la 5/s: [t, lumină Y, saturație, U, V, diferența față de cadrul dinainte, scorul de tăietură]."""
    rows: list = []
    cur: dict = {}
    keys = ("YAVG", "SATAVG", "UAVG", "VAVG", "YDIF", "score")
    for line in stats.read_text(errors="ignore").splitlines():
        if line.startswith("frame:"):
            if cur:
                rows.append(cur)
            m = re.search(r"pts_time:([\d.]+)", line)
            cur = {"t": float(m[1]) if m else 0.0}
        elif "=" in line:
            k, _, v = line.strip().partition("=")
            try:
                cur[k.rsplit(".", 1)[-1]] = float(v)
            except ValueError:
                pass
    if cur:
        rows.append(cur)
    return [[round(r.get("t", 0), 2)] + [round(r.get(k, 0.0), 1) for k in keys] for r in rows]


def analyse(f: Path, stem: Path, small: bool = False) -> dict:
    """Foaia cu 8 cadre, cifrele pe cadre și volumul (o trecere), primul cadru; opțional o copie mică."""
    ff = ffmpeg()
    if not ff:
        return {"error": "fără ffmpeg"}
    info = _probe(ff, f)
    dur = info.get("dur") or 0
    if dur <= 0.3:
        return {**info, "error": "durată"}
    stats = stem.with_name(stem.name + ".stats.txt")
    rate = 8 / max(dur * 0.9, 0.3)
    # plăcile foii au laturi pare (yuv420p nu acceptă înălțimi impare la pad)
    fc = (f"[0:v]split=2[a][b];"
          f"[a]fps=5,scale=96:-2,scdet=threshold=100,signalstats,metadata=print:file={stats.as_posix()}[a1];"
          f"[b]fps={rate:.5f},scale=126:224:force_original_aspect_ratio=decrease,"
          f"pad=126:224:(ow-iw)/2:(oh-ih)/2,tile=8x1[sheet]")
    cmd = [ff, "-hide_banner", "-nostats", "-y", "-threads", "2", "-i", str(f), "-filter_complex", fc, "-map", "[a1]"]
    if info.get("audio"):
        cmd += ["-map", "0:a:0", "-af", "ebur128=framelog=quiet"]
    cmd += ["-f", "null", "-", "-map", "[sheet]", "-frames:v", "1", "-q:v", "4", str(stem) + ".sheet.jpg"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        subprocess.run([ff, "-hide_banner", "-nostats", "-y", "-i", str(f), "-vf", "scale=270:-2", "-frames:v", "1",
                        "-q:v", "3", str(stem) + ".first.jpg"], capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return {**info, "error": "timp"}
    m = re.search(r"I:\s+(-?[\d.]+) LUFS", p.stderr)
    if m:
        info["lufs"] = float(m[1])
    m = re.search(r"LRA:\s+([\d.]+) LU", p.stderr)
    if m:
        info["lra"] = float(m[1])
    if stats.exists():
        info["series"] = _series(stats)
        stats.unlink()
    if small:
        try:
            subprocess.run([ff, "-hide_banner", "-nostats", "-y", "-i", str(f), "-vf", "scale=216:-2", "-c:v", "libx264",
                            "-preset", "veryfast", "-crf", "32", "-c:a", "aac", "-b:a", "32k", "-ac", "1",
                            "-movflags", "+faststart", str(stem) + ".mic.mp4"], capture_output=True, timeout=240)
        except subprocess.TimeoutExpired:
            pass
    return info


def grid(items: list[dict], out: Path) -> int:
    """Grila profilului (ultimele 12 postări, 3×4, plăci 3:4 ca în aplicație)."""
    ff = ffmpeg()
    if not ff:
        return 0
    tmp = out.parent / "_grid"
    tmp.mkdir(exist_ok=True)
    files = []
    for k, m in enumerate(items[:12]):
        url = m.get("thumbnail_url") if m.get("media_type") == "VIDEO" else m.get("media_url")
        f = tmp / f"t{k:02d}"
        if _fetch(url, f, limit_mb=15):
            files.append(f)
    if files:
        args: list = []
        for f in files:
            args += ["-i", str(f)]
        n = len(files)
        chains = "".join(f"[{i}:v]scale=150:200:force_original_aspect_ratio=increase,crop=150:200,setsar=1,format=yuv420p[v{i}];"
                         for i in range(n))
        pad = "".join(f"color=c=white:s=150x200:d=1,format=yuv420p[p{i}];" for i in range(n, 12))
        lay = "|".join(f"{(i % 3) * 150}_{(i // 3) * 200}" for i in range(12))
        ins = "".join(f"[v{i}]" if i < n else f"[p{i}]" for i in range(12))
        fc = chains + pad + f"{ins}xstack=inputs=12:layout={lay}[g]"
        try:
            subprocess.run([ff, "-hide_banner", "-nostats", "-y", *args, "-filter_complex", fc, "-map", "[g]",
                            "-frames:v", "1", "-q:v", "4", str(out)], capture_output=True, timeout=180)
        except subprocess.TimeoutExpired:
            pass
    shutil.rmtree(tmp, ignore_errors=True)
    return len(files) if out.exists() else 0


def study_account(entry: str, pages: int, n_vid: int, bulk: bool, deadline: float, prof: dict | None = None) -> dict:
    """Un cont: profilul + postările (sau `prof`, dacă le-a citit deja `pe_rand`), grila, coperțile și analiza clipurilor cu cele mai multe
    like-uri. Clipurile se descarcă de pe serverele de fișiere: nu consumă din limita aplicației."""
    if prof is None:
        if _STOP.is_set() or time.time() > deadline:
            return {"username": entry, "entry": entry, "error": "neprocesat"}
        prof = ig_discovery(entry, pages)
    if "error" in prof:
        return prof
    u = prof.get("username") or entry.split("|")[0]
    d = OUT / "ig" / u
    d.mkdir(parents=True, exist_ok=True)
    media = prof.get("media", [])
    if time.time() > deadline - 120:
        prof["note"] = "fără media (timp)"
        return prof
    prof["grid"] = grid(media, d / "grid.jpg")
    vids = _videos(media)
    best = sorted(vids, key=lambda m: -_likes(m))[:n_vid]
    sarite = [] if bulk else _sarite(media)
    best += [m for m in _videos(sarite) if m not in best]
    recent = [m for m in vids[:1 if bulk else 4] if m not in best]
    prof["analysed"], prof["downloaded"] = {}, []
    for k, m in enumerate(best + recent):
        if time.time() > deadline - 60:
            break
        f = d / f"{m['id']}.mp4"
        if not _fetch(m.get("media_url"), f):
            continue
        prof["analysed"][m["id"]] = analyse(f, d / m["id"], small=bulk and k == 0)
        if bulk:
            f.unlink(missing_ok=True)
        else:
            prof["downloaded"].append(f.name)
    # clipurile fără adresă (muzică cu drepturi): măcar coperta, la cele mai apreciate
    fara = sorted([m for m in media if m.get("media_type") == "VIDEO" and not m.get("media_url")
                   and m.get("thumbnail_url")], key=lambda m: -_likes(m))
    covers = fara[:n_vid] + [m for m in fara[n_vid:] if m in sarite]
    prof["covers"] = [m["id"] for m in covers if _fetch(m["thumbnail_url"], d / f"{m['id']}.cover.jpg", 15)]
    return prof


def _yt_token() -> str:
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_EN_CLIENT_ID"], "client_secret": os.environ["YT_EN_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_EN_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]


def _video_rows(api: str, h: dict, ids: list[str]) -> dict:
    out = {}
    for i in range(0, len(ids), 50):
        v = requests.get(f"{api}/videos", headers=h, params={"part": "snippet,statistics,contentDetails,status",
                                                              "id": ",".join(ids[i:i + 50])}, timeout=60).json()
        for it in v.get("items", []):
            s = it["snippet"]
            out[it["id"]] = {"title": s.get("title"), "description": (s.get("description") or "")[:1500],
                             "tags": s.get("tags", []), "published": s.get("publishedAt"),
                             "channel": s.get("channelId"), "channel_title": s.get("channelTitle"),
                             "lang": s.get("defaultAudioLanguage") or s.get("defaultLanguage"),
                             "duration": it.get("contentDetails", {}).get("duration"),
                             "kids": it.get("status", {}).get("madeForKids"),
                             "thumb": (s.get("thumbnails", {}).get("high") or {}).get("url"),
                             **{k: int(x) for k, x in it.get("statistics", {}).items() if str(x).isdigit()}}
    return out


def yt_study(queries: list[str], per_query: int = 50, top_channels: int = 10) -> dict:
    """Pentru fiecare căutare: Shorts-urile cu cele mai multe vizualizări (ultimul an), cu statistici; apoi canalele
    lor și ultimele 50 de clipuri ale celor mai mari (ritmul și orele de postare)."""
    h = {"Authorization": f"Bearer {_yt_token()}"}
    api = "https://www.googleapis.com/youtube/v3"
    out: dict = {"queries": {}, "videos": {}, "channels": {}, "uploads": {}}
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for q in queries:
        r = requests.get(f"{api}/search", headers=h, params={"part": "snippet", "q": q, "type": "video", "videoDuration": "short",
                                                             "order": "viewCount", "maxResults": per_query, "publishedAfter": since,
                                                             "safeSearch": "strict"}, timeout=60)
        if r.status_code != 200:
            out["queries"][q] = {"error": r.text[:300]}
            continue
        ids = [it["id"]["videoId"] for it in r.json().get("items", [])]
        out["queries"][q] = ids
        out["videos"].update(_video_rows(api, h, [i for i in ids if i not in out["videos"]]))
    chans = sorted({v["channel"] for v in out["videos"].values()})
    for i in range(0, len(chans), 50):
        c = requests.get(f"{api}/channels", headers=h, params={"part": "snippet,statistics,contentDetails",
                                                               "id": ",".join(chans[i:i + 50])}, timeout=60).json()
        for it in c.get("items", []):
            out["channels"][it["id"]] = {"title": it["snippet"].get("title"), "description": it["snippet"].get("description", "")[:800],
                                         "country": it["snippet"].get("country"), "created": it["snippet"].get("publishedAt"),
                                         "uploads": it.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads"),
                                         **{k: int(x) for k, x in it.get("statistics", {}).items() if str(x).isdigit()}}
    # canalele cu cele mai multe vizualizări în topuri: ultimele lor 50 de clipuri
    hits: dict = {}
    for v in out["videos"].values():
        hits[v["channel"]] = hits.get(v["channel"], 0) + v.get("viewCount", 0)
    best = sorted(out["channels"], key=lambda c: -hits.get(c, 0))[:top_channels]
    for cid in best:
        pl = out["channels"][cid].get("uploads")
        if not pl:
            continue
        r = requests.get(f"{api}/playlistItems", headers=h, params={"part": "contentDetails", "playlistId": pl,
                                                                    "maxResults": 50}, timeout=60)
        if r.status_code != 200:
            continue
        ids = [it["contentDetails"]["videoId"] for it in r.json().get("items", [])]
        rows = _video_rows(api, h, ids)
        out["uploads"][cid] = [{"id": k, **{x: v.get(x) for x in ("title", "published", "duration", "viewCount",
                                                                    "likeCount", "commentCount", "kids")}}
                               for k, v in rows.items()]
    return out


def run() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ig = [u.strip().lstrip("@") for u in os.environ.get("IG_STUDY", "").split(",") if u.strip()]
    tags = [t.strip().lstrip("#") for t in os.environ.get("IG_TAGS", "").split(",") if t.strip()]
    yt = [q.strip() for q in os.environ.get("YT_STUDY", "").split("|") if q.strip()]
    n_vid = int(os.environ.get("STUDY_VIDEOS") or "8")
    bulk = len(ig) > 30 or len(tags) > 8
    pages = 1 if bulk else 3
    t0 = time.time()
    deadline = t0 + 60 * float(os.environ.get("STUDY_MINUTES") or "23")
    _STATE["deadline"] = deadline
    _STATE["cap"] = PLAFON
    if bulk:
        _STATE["cap"] = 65
        if not ffmpeg():  # primul lucru, în firul principal: fără el clipurile nu se măsoară, deci nu consum din limită
            (OUT / "rezumat.json").write_text(json.dumps({"conturi": len(ig), "gasite": 0, "eroare": "fără ffmpeg"},
                                                         ensure_ascii=False))
            print("studiul se oprește înainte de orice cerere: fără ffmpeg nu pot măsura clipurile")
            return 0
    if tags:  # întâi hashtagurile: câte ~3 cereri aduc zeci de clipuri de top de la conturi diferite
        res = ig_hashtags(tags)
        res["_analysed"] = tag_videos(res, 20 if bulk else n_vid, deadline)
        (OUT / "hashtags.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        ok = sum(1 for t in tags if "top" in res.get(t, {}))
        nv = len({m["id"] for t in tags for m in _videos(res.get(t, {}).get("top", []))})
        print(f"hashtaguri: {ok}/{len(tags)} găsite, {nv} clipuri, "
              f"{sum(1 for v in res['_analysed'].values() if 'error' not in v)} analizate")
    if ig:
        for e in ig:  # numele nu apar niciodată în jurnal (repo public): le mai maschez o dată, cu tot cu variante
            for u in e.split("|"):
                if u.strip():
                    print(f"::add-mask::{u.strip()}")
        print(f"ffmpeg: {'da' if ffmpeg() else 'nu'}; conturi: {len(ig)}; pagini: {pages}; clipuri/cont: {n_vid}")
    done: dict = {}
    cititi: list = [None] * len(ig) if bulk else pe_rand(ig, pages)
    with cf.ThreadPoolExecutor(max_workers=6 if bulk else 2) as ex:
        futs = {ex.submit(study_account, e, pages, n_vid, bulk, deadline, cititi[i]): i for i, e in enumerate(ig)}
        for fut in cf.as_completed(futs):
            i = futs[fut]
            try:
                prof = fut.result()
            except Exception:  # noqa: BLE001 — un cont stricat nu oprește studiul; fără detalii în jurnal
                prof = {"username": ig[i], "entry": ig[i], "error": "excepție"}
            done[i] = prof
            name = prof.get("username") if "error" not in prof else ig[i].split("|")[0]
            (OUT / f"ig_{name}.json").write_text(json.dumps(prof, ensure_ascii=False, indent=1))
            if "error" in prof:
                print(f"instagram #{i + 1}: {'neprocesat' if prof['error'] == 'neprocesat' else 'eroare'}")
            else:
                print(f"instagram #{i + 1}: {len(prof.get('media', []))} postări, {_measured(prof)} "
                      f"clipuri măsurate, {len(prof.get('covers', []))} coperți, grilă {prof.get('grid', 0)}")
    if ig:
        ok = [p for p in done.values() if "error" not in p]
        summary = {"conturi": len(ig), "gasite": len(ok),
                   "erori": sum(1 for p in done.values() if p.get("error") not in (None, "neprocesat")),
                   "neprocesate": sum(1 for p in done.values() if p.get("error") == "neprocesat"),
                   "conturi_cu_clipuri": sum(1 for p in ok if _measured(p)),
                   "clipuri_masurate": sum(_measured(p) for p in ok),
                   "coperti": sum(len(p.get("covers", [])) for p in ok),
                   "apeluri": _STATE["calls"], "limitari": _STATE["throttled"], "consum_max_pct": _STATE["usage_max"],
                   "oprit_la_prag": _STATE["capped"], "minute": round((time.time() - t0) / 60, 1)}
        (OUT / "rezumat.json").write_text(json.dumps({**summary, "intrari": {str(i): {
            "entry": p.get("entry"), "username": p.get("username"), "error": p.get("error")} for i, p in done.items()}},
            ensure_ascii=False, indent=1))
        print("rezumat instagram: " + ", ".join(f"{k} {v}" for k, v in summary.items()))
    if yt:
        res = yt_study(yt)
        (OUT / "youtube.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        print(f"youtube: {len(yt)} căutări, {len(res['videos'])} clipuri, {len(res['channels'])} canale, "
              f"{len(res['uploads'])} canale cu ultimele postări")
    return 0


def keygen(d: Path) -> int:
    """Perechea de chei: privata rămâne la strateg, publica (base64, un rând) se dă workflow-ului."""
    d.mkdir(parents=True, exist_ok=True)
    priv, pub = d / "studiu_privat.pem", d / "studiu_public.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072", "-out", str(priv)],
                   check=True, capture_output=True)
    os.chmod(priv, 0o600)
    subprocess.run(["openssl", "pkey", "-in", str(priv), "-pubout", "-out", str(pub)], check=True, capture_output=True)
    print(base64.b64encode(pub.read_bytes()).decode())
    return 0


def open_artifact(art: Path, priv: Path, out: Path) -> int:
    """Decriptează studiu.tgz.enc cu cheie.enc (RSA-OAEP) și îl despachetează în out (un dosar nou, gol)."""
    out.mkdir(parents=True, exist_ok=False)
    k = out.parent / (out.name + ".k")
    tgz = out.parent / (out.name + ".tgz")
    try:
        subprocess.run(["openssl", "pkeyutl", "-decrypt", "-inkey", str(priv), "-pkeyopt", "rsa_padding_mode:oaep",
                        "-pkeyopt", "rsa_oaep_md:sha256", "-in", str(art / "cheie.enc"), "-out", str(k)], check=True)
        subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-pass", f"file:{k}",
                        "-in", str(art / "studiu.tgz.enc"), "-out", str(tgz)], check=True)
        subprocess.run(["tar", "xzf", str(tgz), "-C", str(out), "--no-same-owner", "--no-same-permissions"], check=True)
    finally:
        k.unlink(missing_ok=True)
        tgz.unlink(missing_ok=True)
    print(f"deschis în {out}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["cheie"] and len(argv) == 2:
        return keygen(Path(argv[1]))
    if argv[:1] == ["deschide"] and len(argv) == 4:
        return open_artifact(Path(argv[1]), Path(argv[2]), Path(argv[3]))
    if argv:
        print(__doc__)
        return 2
    return run()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
