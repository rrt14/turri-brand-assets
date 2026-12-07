"""Builds the brand assets site into _site/.

- Reads assets.json (the cards you've written up by hand).
- Any file in files/ that isn't listed there gets a card automatically,
  in the "New" section. Files that share a name (Logo_X.png + Logo_X.ai)
  share one card.
- Makes a preview image for any PNG/JPG/SVG that doesn't have one yet.
- Works out file sizes and image dimensions.
- Zips every file for the "Download everything" button.
"""
import json, os, re, shutil, subprocess, zipfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
FILES = os.path.join(ROOT, "files")
PREVIEWS = os.path.join(ROOT, "previews")
ZIP_NAME = "Turri-Productions_Brand_Assets_All.zip"
RASTER = (".png", ".jpg", ".jpeg", ".webp")
LABELS = {".png": "PNG", ".jpg": "JPG", ".jpeg": "JPG", ".webp": "WEBP", ".svg": "SVG",
          ".ai": "AI", ".eps": "EPS", ".psd": "PSD", ".pdf": "PDF"}
ORDER = [".png", ".jpg", ".jpeg", ".webp", ".svg", ".pdf", ".ai", ".eps", ".psd"]

def stem(n): return os.path.splitext(n)[0]
def ext(n): return os.path.splitext(n)[1].lower()

def make_preview(src_name, out_path):
    src = os.path.join(FILES, src_name)
    if ext(src_name) == ".svg":
        tmp = out_path + ".png"
        subprocess.run(["rsvg-convert", "-w", "1400", src, "-o", tmp], check=True)
        im = Image.open(tmp); os.remove(tmp)
    else:
        im = Image.open(src)
    im = im.convert("RGBA")
    if ext(src_name) == ".svg" and im.getbbox():
        im = im.crop(im.getbbox())
    im.thumbnail((900, 900))
    im.save(out_path, "WEBP", quality=86)
    return im

def is_transparent(name):
    try:
        im = Image.open(os.path.join(FILES, name)).convert("RGBA")
        w, h = im.size
        return any(im.getpixel(p)[3] < 250 for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)])
    except Exception:
        return False

def mostly_light(name):
    try:
        im = Image.open(os.path.join(FILES, name)).convert("RGBA").resize((64, 64))
        px = [p for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()) if p[3] > 128]
        return bool(px) and sum(sum(p[:3]) / 3 for p in px) / len(px) > 200
    except Exception:
        return False

def nice_title(s):
    s = re.sub(r"^Turri[-_ ]?Productions[-_ ]?", "", s)
    return re.sub(r"[-_]+", " ", s).strip() or s

def main():
    data = json.load(open(os.path.join(ROOT, "assets.json")))
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(os.path.join(OUT, "previews"))
    shutil.copytree(FILES, os.path.join(OUT, "files"))
    shutil.copy(os.path.join(ROOT, "index.html"), OUT)
    for p in os.listdir(PREVIEWS):
        shutil.copy(os.path.join(PREVIEWS, p), os.path.join(OUT, "previews", p))

    on_disk = sorted(f for f in os.listdir(FILES) if not f.startswith("."))
    listed = {f["name"] for c in data["cards"] for f in c["files"]}
    missing = [f["name"] for c in data["cards"] for f in c["files"] if f["name"] not in on_disk]
    if missing:
        raise SystemExit("assets.json lists files that aren't in files/: " + ", ".join(missing))

    # Auto-cards for anything not written up in assets.json
    extra = {}
    for f in on_disk:
        if f not in listed:
            extra.setdefault(stem(f), []).append(f)
    for s, fs in extra.items():
        fs.sort(key=lambda n: ORDER.index(ext(n)) if ext(n) in ORDER else 99)
        data["cards"].append({"group": "new", "title": nice_title(s), "description": "",
                              "files": [{"name": n} for n in fs]})

    cards = []
    for c in data["cards"]:
        names = [f["name"] for f in c["files"]]
        img = next((n for n in names if ext(n) in RASTER + (".svg",)), None)
        prev = c.get("preview") or (stem(img) + ".webp" if img else None)
        if prev and not os.path.exists(os.path.join(OUT, "previews", prev)) and img:
            make_preview(img, os.path.join(OUT, "previews", prev))
        if prev and not os.path.exists(os.path.join(OUT, "previews", prev)):
            prev = None
        dims = c.get("dims")
        if not dims and img and ext(img) in RASTER:
            w, h = Image.open(os.path.join(FILES, img)).size
            dims = f"{w} × {h}"
        elif not dims and img:
            dims = "Vector"
        stage = c.get("stage")
        if not stage:
            if img and ext(img) == ".svg":
                stage = "dark"
            elif img and is_transparent(img):
                stage = "dark" if mostly_light(img) else "check"
            else:
                stage = "fill"
        bg = c.get("background") or ("Transparent" if stage in ("check", "dark") and img else "")
        cards.append({
            "g": c["group"], "t": c["title"], "d": c.get("description", ""),
            "p": f"previews/{prev}" if prev else None, "s": stage,
            "dims": dims or "", "bg": bg,
            "f": [{"n": f["name"], "l": f.get("label") or LABELS.get(ext(f["name"]), ext(f["name"])[1:].upper()),
                   "b": os.path.getsize(os.path.join(FILES, f["name"]))} for f in c["files"]],
        })

    groups = [g for g in data["groups"] if any(c["g"] == g[0] for c in cards)]
    zpath = os.path.join(OUT, "files", ZIP_NAME)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in on_disk:
            z.write(os.path.join(FILES, f), f)
    manifest = {"groups": groups, "cards": cards, "zip": os.path.getsize(zpath)}
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), ensure_ascii=False)
    print(f"Built {len(cards)} cards ({len(extra)} auto-added) into _site/")

if __name__ == "__main__":
    main()
