"""Build a password-protected Cloudflare Pages directory from a card JSON."""
import colorsys
import hashlib
import html
import io
import json
import re
import secrets
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageOps
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "assets/site"

def themed(image, color):
    if color.lower() == "#d27592":
        return image
    rgb = bytes.fromhex(color[1:])
    hue = colorsys.rgb_to_hsv(*rgb)[0]
    hsv = image.convert("HSV")
    h, s, v = hsv.split()
    # Tint pink ribbons and pink lettering while retaining fruit, foliage and paper.
    mask = h.point(lambda n: 255 if n > 224 or n < 10 else 0)
    return Image.composite(Image.merge("HSV", (h.point(lambda _: round(hue*255)), s, v)).convert("RGB"), image.convert("RGB"), mask)

def build(config, out):
    c = json.loads(config.read_text(encoding="utf-8"))
    blue = c.get("style") == "blue"
    theme = ROOT/"examples/blue/theme" if blue else SITE
    c.setdefault("color","#446FAE" if blue else "#d27592")
    for key in ("recipient","sender","body"):
        if not isinstance(c.get(key),str) or not c[key].strip():
            raise ValueError("缺少 "+key)
    if not re.fullmatch(r"[0-9]{4}",c["birthday"]) or len(c["body"])>1000 or not re.fullmatch(r"#[0-9a-fA-F]{6}",c["color"]):
        raise ValueError("检查四位生日、1000 字正文上限及 #RRGGBB 主色")
    style_dir=config.parent
    photos=c.get("photos",[])
    if not isinstance(photos,list) or len(photos)>6:
        raise ValueError("照片最多六张")
    if not photos:
        config=ROOT/"examples/pink/card.json"
        photos=json.loads(config.read_text(encoding="utf-8"))["photos"]
    out.mkdir(parents=True,exist_ok=False)
    def asset(data,ext):
        name=hashlib.sha256(data).hexdigest()[:16]+"."+ext
        (out/name).write_bytes(data)
        return "/"+name
    pairs=[]
    for photo in photos:
        if not photo["caption"].strip():
            raise ValueError("请先为照片填写配文")
        image=ImageOps.exif_transpose(Image.open(config.parent/photo["path"])).convert("RGB")
        image.thumbnail((1600,1600))
        buf=io.BytesIO()
        image.save(buf,"JPEG",quality=88)
        pairs.append(dict(src=asset(buf.getvalue(),"jpeg"),caption=photo["caption"]))
    story=(theme/"surprise.html").read_text(encoding="utf-8")
    gate=(theme/"index.html").read_text(encoding="utf-8").replace("__NAME__",html.escape(c["recipient"]))
    worker=(SITE/"_worker.js").read_text(encoding="utf-8").replace("__PASSWORD__",c["birthday"]).replace("__SESSION__",secrets.token_hex(32))
    for p in SITE.iterdir():
        if p.suffix in (".mp3",".png",".json"):
            shutil.copyfile(p,out/p.name)
    if blue:
        for p in theme.glob("*.png"):
            if p.name != "frame.png":
                shutil.copyfile(p,out/p.name)
    frame=next(SITE.glob("*.webp"))
    buf=io.BytesIO()
    artwork=Image.open(style_dir/c["frame"]) if c.get("frame") else (Image.open(theme/"frame.png") if blue else themed(Image.open(frame),c["color"]))
    artwork.save(buf,"WEBP",quality=90)
    frame_url=asset(buf.getvalue(),"webp")
    gate,story,worker=[s.replace("/"+frame.name,frame_url) for s in (gate,story,worker)]
    gate=gate.replace("#aa5969",c["color"])
    font=TTFont(ROOT/"assets/birthday-hand.ttf")
    sub=subset.Subsetter()
    sub.populate(text="还有一封信，想亲手交给你点我拆开信件亲爱的："+c["recipient"]+c["body"]+c["sender"]+c.get("greet",""))
    sub.subset(font)
    font.flavor="woff"
    buf=io.BytesIO()
    font.save(buf)
    story=re.sub(r"/[a-f0-9]{16}\.woff",asset(buf.getvalue(),"woff"),story)
    payload={key:c[key] for key in ("recipient","color","sender","body")}
    payload["greet"]=c.get("greet","")
    payload["photos"]=pairs
    for name,data in [("index.html",gate),("_worker.js",worker),("surprise.html",story.replace("__CARD__",json.dumps(payload,ensure_ascii=False).replace("<",r"\u003c")))]:
        (out/name).write_text(data,encoding="utf-8")
    shutil.copyfile(ROOT/"assets/birthday-font-license.txt",out/"font-license.txt")

if __name__=="__main__":
    build(*map(Path,sys.argv[1:]))
