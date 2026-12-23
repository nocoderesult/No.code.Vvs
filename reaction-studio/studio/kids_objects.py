"""Banca de obiecte pentru „Ghicește umbra”: ilustrații 3D Microsoft Fluent Emoji (licență MIT), nume în RO și EN,
categorie și sunetul potrivit. Descarcă doar ce există și scrie remotion/public/kids/obj/bank.json."""
from __future__ import annotations

import json
import subprocess
import concurrent.futures as cf
from pathlib import Path
from urllib.parse import quote

CDN = "https://cdn.jsdelivr.net/gh/microsoft/fluentui-emoji@main/assets/{folder}/3D/{file}_3d.png"
# (nume Fluent, română, engleză, categorie, sunet)
OBJ = [
 ("Fire engine", "mașina de pompieri", "fire truck", "vehicule", "siren"), ("Police car", "mașina de poliție", "police car", "vehicule", "siren"),
 ("Ambulance", "ambulanța", "ambulance", "vehicule", "siren"), ("Automobile", "mașina", "car", "vehicule", "honk"), ("Taxi", "taxiul", "taxi", "vehicule", "honk"),
 ("Bus", "autobuzul", "bus", "vehicule", "honk"), ("Tractor", "tractorul", "tractor", "vehicule", "honk"), ("Delivery truck", "camionul", "truck", "vehicule", "honk"),
 ("Racing car", "mașina de curse", "race car", "vehicule", "vroom"), ("Motorcycle", "motocicleta", "motorcycle", "vehicule", "vroom"),
 ("Bicycle", "bicicleta", "bicycle", "vehicule", "bell"), ("Kick scooter", "trotineta", "scooter", "vehicule", "bell"), ("Locomotive", "locomotiva", "train", "vehicule", "choo"),
 ("Airplane", "avionul", "airplane", "vehicule", "whoosh"), ("Helicopter", "elicopterul", "helicopter", "vehicule", "whoosh"), ("Rocket", "racheta", "rocket", "vehicule", "whoosh"),
 ("Flying saucer", "farfuria zburătoare", "flying saucer", "vehicule", "ufo"), ("Sailboat", "barca cu pânze", "sailboat", "vehicule", "splash"), ("Ship", "vaporul", "ship", "vehicule", "horn"),
 ("Pickup truck", "camioneta", "pickup truck", "vehicule", "honk"), ("Canoe", "canoea", "canoe", "vehicule", "splash"),
 ("Dog", "câinele", "dog", "animale", "woof"), ("Cat", "pisica", "cat", "animale", "meow"), ("Lion", "leul", "lion", "animale", "roar"), ("Tiger", "tigrul", "tiger", "animale", "roar"),
 ("Horse", "calul", "horse", "animale", "neigh"), ("Unicorn", "unicornul", "unicorn", "animale", "sparkle"), ("Cow", "vaca", "cow", "animale", "moo"), ("Pig", "porcul", "pig", "animale", "oink"),
 ("Rabbit", "iepurele", "rabbit", "animale", "boing"), ("Bear", "ursul", "bear", "animale", "roar"), ("Panda", "panda", "panda", "animale", "boing"), ("Koala", "koala", "koala", "animale", "boing"),
 ("Monkey", "maimuța", "monkey", "animale", "boing"), ("Elephant", "elefantul", "elephant", "animale", "trumpet"), ("Giraffe", "girafa", "giraffe", "animale", "boing"),
 ("Zebra", "zebra", "zebra", "animale", "neigh"), ("Camel", "cămila", "camel", "animale", "boing"), ("Kangaroo", "cangurul", "kangaroo", "animale", "boing"),
 ("Chicken", "găina", "chicken", "animale", "cluck"), ("Penguin", "pinguinul", "penguin", "animale", "boing"), ("Duck", "rața", "duck", "animale", "quack"), ("Owl", "bufnița", "owl", "animale", "hoot"),
 ("Frog", "broasca", "frog", "animale", "ribbit"), ("Crocodile", "crocodilul", "crocodile", "animale", "chomp"), ("Turtle", "țestoasa", "turtle", "animale", "boing"),
 ("Snake", "șarpele", "snake", "animale", "hiss"), ("T-Rex", "dinozaurul T-Rex", "T-Rex", "animale", "roar"), ("Sauropod", "dinozaurul", "dinosaur", "animale", "roar"),
 ("Spouting whale", "balena", "whale", "animale", "splash"), ("Dolphin", "delfinul", "dolphin", "animale", "splash"), ("Octopus", "caracatița", "octopus", "animale", "splash"),
 ("Crab", "crabul", "crab", "animale", "boing"), ("Butterfly", "fluturele", "butterfly", "animale", "sparkle"), ("Honeybee", "albina", "bee", "animale", "buzz"),
 ("Lady beetle", "buburuza", "ladybug", "animale", "sparkle"), ("Snail", "melcul", "snail", "animale", "boing"), ("Hedgehog", "ariciul", "hedgehog", "animale", "boing"),
 ("Sloth", "leneșul", "sloth", "animale", "boing"), ("Flamingo", "flamingo", "flamingo", "animale", "boing"), ("Parrot", "papagalul", "parrot", "animale", "tweet"),
 ("Shark", "rechinul", "shark", "animale", "chomp"), ("Fox", "vulpea", "fox", "animale", "boing"), ("Hippopotamus", "hipopotamul", "hippo", "animale", "boing"),
 ("Gorilla", "gorila", "gorilla", "animale", "roar"), ("Llama", "lama", "llama", "animale", "boing"), ("Rooster", "cocoșul", "rooster", "animale", "cluck"), ("Dragon", "dragonul", "dragon", "animale", "roar"),
 ("Red apple", "mărul", "apple", "mâncare", "chomp"), ("Banana", "banana", "banana", "mâncare", "chomp"), ("Grapes", "strugurii", "grapes", "mâncare", "chomp"),
 ("Watermelon", "pepenele", "watermelon", "mâncare", "chomp"), ("Strawberry", "căpșuna", "strawberry", "mâncare", "chomp"), ("Cherries", "cireșele", "cherries", "mâncare", "chomp"),
 ("Pineapple", "ananasul", "pineapple", "mâncare", "chomp"), ("Lemon", "lămâia", "lemon", "mâncare", "chomp"), ("Pear", "para", "pear", "mâncare", "chomp"),
 ("Carrot", "morcovul", "carrot", "mâncare", "chomp"), ("Broccoli", "broccoli", "broccoli", "mâncare", "chomp"), ("Ear of corn", "porumbul", "corn", "mâncare", "chomp"),
 ("Pizza", "pizza", "pizza", "mâncare", "chomp"), ("Soft ice cream", "înghețata", "ice cream", "mâncare", "chomp"), ("Birthday cake", "tortul", "birthday cake", "mâncare", "tada"),
 ("Cookie", "biscuitul", "cookie", "mâncare", "chomp"), ("Doughnut", "gogoașa", "donut", "mâncare", "chomp"), ("Lollipop", "acadeaua", "lollipop", "mâncare", "chomp"),
 ("Cupcake", "brioșa", "cupcake", "mâncare", "chomp"), ("Popcorn", "floricelele", "popcorn", "mâncare", "pop"), ("Croissant", "cornul", "croissant", "mâncare", "chomp"),
 ("Hamburger", "hamburgerul", "hamburger", "mâncare", "chomp"), ("Avocado", "avocado", "avocado", "mâncare", "chomp"), ("Mushroom", "ciuperca", "mushroom", "natură", "boing"),
 ("Tomato", "roșia", "tomato", "mâncare", "chomp"), ("Peach", "piersica", "peach", "mâncare", "chomp"), ("Coconut", "nuca de cocos", "coconut", "mâncare", "chomp"),
 ("Soccer ball", "mingea", "soccer ball", "jucării", "boing"), ("Basketball", "mingea de baschet", "basketball", "jucării", "boing"), ("Balloon", "balonul", "balloon", "jucării", "pop"),
 ("Teddy bear", "ursulețul de pluș", "teddy bear", "jucării", "sparkle"), ("Kite", "zmeul", "kite", "jucării", "whoosh"), ("Guitar", "chitara", "guitar", "muzică", "strum"),
 ("Drum", "toba", "drum", "muzică", "drum"), ("Trumpet", "trompeta", "trumpet", "muzică", "trumpet"), ("Violin", "vioara", "violin", "muzică", "strum"),
 ("Umbrella", "umbrela", "umbrella", "obiecte", "pop"), ("House", "casa", "house", "obiecte", "tada"), ("Castle", "castelul", "castle", "obiecte", "tada"),
 ("Rainbow", "curcubeul", "rainbow", "natură", "sparkle"), ("Sun", "soarele", "sun", "natură", "sparkle"), ("Snowman", "omul de zăpadă", "snowman", "natură", "sparkle"),
 ("Christmas tree", "bradul de Crăciun", "Christmas tree", "sărbători", "bells"), ("Wrapped gift", "cadoul", "gift", "sărbători", "tada"), ("Crown", "coroana", "crown", "obiecte", "sparkle"),
 ("Robot", "robotul", "robot", "obiecte", "beep"), ("Ghost", "fantoma", "ghost", "obiecte", "boo"), ("Alien", "extraterestrul", "alien", "obiecte", "ufo"),
 ("Light bulb", "becul", "light bulb", "obiecte", "ding"), ("Alarm clock", "ceasul deșteptător", "alarm clock", "obiecte", "ring"), ("Scissors", "foarfeca", "scissors", "obiecte", "snip"),
 ("Pencil", "creionul", "pencil", "obiecte", "scribble"), ("Trophy", "trofeul", "trophy", "obiecte", "tada"), ("Skateboard", "placa de skate", "skateboard", "jucării", "vroom"),
 ("Sunflower", "floarea-soarelui", "sunflower", "natură", "sparkle"), ("Cactus", "cactusul", "cactus", "natură", "boing"), ("Palm tree", "palmierul", "palm tree", "natură", "whoosh"),
 ("Volcano", "vulcanul", "volcano", "natură", "boom"), ("Ferris wheel", "roata mare", "Ferris wheel", "obiecte", "tada"), ("Tent", "cortul", "tent", "obiecte", "boing"),
 ("Anchor", "ancora", "anchor", "obiecte", "splash"), ("Key", "cheia", "key", "obiecte", "ding"), ("Bell", "clopoțelul", "bell", "obiecte", "bells"),
 ("Microphone", "microfonul", "microphone", "muzică", "tada"), ("Headphone", "căștile", "headphones", "muzică", "tada"), ("Camera", "aparatul foto", "camera", "obiecte", "click"),
]

# Obiecte adăugate după prima versiune (aici adaugă strategul), cu toate câmpurile scrise explicit:
# (nume Fluent, română articulat, engleză, categorie, sunet, ce spune Blup în RO, forma afișată în RO, fundal)
# Numele Fluent e folderul din github.com/microsoft/fluentui-emoji/tree/main/assets (ex. "Hot air balloon").
# Sunetul: o cheie din kids_voice.SOUND (voce: woof, meow, …) sau din kids_voice.SFX_FILE (efect: whoosh, pop, …).
# Fundal (pentru seria veche): city, wild, sea, food, sky, space, xmas.
NEW: list[tuple[str, str, str, str, str, str, str, str]] = [
]
THEMES = {"city", "wild", "sea", "food", "sky", "space", "xmas"}


def url(folder: str) -> str:
    file = folder.lower().replace(" ", "_")
    return CDN.format(folder=quote(folder), file=quote(file))


def fetch(o, out: Path):
    folder = o[0]
    slug = folder.lower().replace(" ", "-")
    dst = out / f"{slug}.png"
    if not dst.exists():
        r = subprocess.run(["curl", "-s", "-f", "-o", str(dst), url(folder)], timeout=60)
        if r.returncode != 0:
            dst.unlink(missing_ok=True)
            return None
    rec = {"slug": slug, "img": f"kids/obj/{slug}.png", "ro": o[1], "en": o[2], "cat": o[3], "sfx": o[4]}
    if len(o) == 8:
        rec.update({"ro_say": o[5], "ro_show": o[6], "theme": o[7]})
    return rec


def color_of(png: Path) -> str:
    """Culoarea dominantă și vie a ilustrației (pentru eticheta cu numele)."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(png).convert("RGBA").resize((64, 64))).reshape(-1, 4).astype(int)
    px = a[a[:, 3] > 200][:, :3]
    if not len(px):
        return "#FFD93B"
    score = (px.max(1) - px.min(1)) * 2 + px.sum(1) / 3
    return "#{:02X}{:02X}{:02X}".format(*px[int(score.argmax())])


def build(out: Path):
    """Adaugă obiectele noi și păstrează neatinse câmpurile celor existente (culoare, ce spune Blup, fundal)."""
    out.mkdir(parents=True, exist_ok=True)
    bank_file = out / "bank.json"
    old = {o["slug"]: o for o in json.loads(bank_file.read_text())} if bank_file.exists() else {}
    with cf.ThreadPoolExecutor(8) as ex:
        got = [r for r in ex.map(lambda o: fetch(o, out), OBJ + NEW) if r]
    res = []
    for r in got:
        rec = {**r, **old.get(r["slug"], {})}  # ce exista deja câștigă: a fost verificat
        if "color" not in rec:
            rec["color"] = color_of(out / f"{r['slug']}.png")
        rec.setdefault("theme", "sky")
        res.append(rec)
    bank_file.write_text(json.dumps(res, ensure_ascii=False, indent=0))
    missing = [o[0] for o in OBJ + NEW if o[0].lower().replace(" ", "-") not in {r["slug"] for r in res}]
    added = [r["slug"] for r in res if r["slug"] not in old]
    print(f"{len(res)} obiecte; noi: {added}; nu există în Fluent (verifică numele): {missing}")


if __name__ == "__main__":
    build(Path(__file__).resolve().parent.parent / "remotion" / "public" / "kids" / "obj")
