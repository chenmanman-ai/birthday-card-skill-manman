"""Render the approved portrait poster with the verified production entry URL."""
import argparse
import sys
from pathlib import Path
from urllib.parse import urlsplit
import qrcode
from PIL import Image, ImageOps, ImageDraw, ImageFont
from build import ROOT, themed

parser=argparse.ArgumentParser()
for arg in ("url","color","output"):
    parser.add_argument(arg)
parser.add_argument("custom", nargs="?", type=Path)
parser.add_argument("--name")
parser.add_argument("--qr-box", nargs=4, type=int, metavar=("LEFT","TOP","RIGHT","BOTTOM"))
args=parser.parse_args()
url,color,output,custom=args.url,args.color,args.output,args.custom
u=urlsplit(url)
if u.scheme!="https" or not u.hostname or u.query or u.fragment or u.username:
    raise SystemExit("请使用不含密码或令牌的稳定 HTTPS 入口")
if args.qr_box or (custom and not args.name):
    if not custom:
        parser.error("--qr-box requires the original poster")
    if custom.resolve()==Path(output).resolve():
        parser.error("请另存为新的 PNG")
    im=Image.open(custom).convert("RGBA")
    if args.qr_box:
        left,top,right,bottom=args.qr_box
    else:
        edge=min(im.size)
        margin=max(1,round(edge*.045))
        size=round(edge*.20)
        right,bottom=im.width-margin,im.height-margin
        left,top=right-size,bottom-size
    if not (0<=left<right<=im.width and 0<=top<bottom<=im.height):
        parser.error("二维码框超出原图")
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q,border=4)
    qr.add_data(url)
    qr.make(fit=True)
    qr.box_size=min(right-left,bottom-top)//(qr.modules_count+8)
    if qr.box_size<1:
        parser.error("预留框太小")
    code=qr.make_image().convert("RGBA")
    im.paste(code,((left+right-code.width)//2,(top+bottom-code.height)//2))
    im.save(output,"PNG")
    sys.exit(0)
if not args.name:
    parser.error("新设计的海报需要 --name")
art=Image.open(custom).convert("RGB") if custom else themed(Image.open(ROOT/"assets/Watercolor Birthday Cake Celebration.png"),color)
im=ImageOps.fit(art,(1080,1920))
draw=ImageDraw.Draw(im)
if not custom:
    # Replace the original baked-in instruction and dashed box together.
    paper=im.getpixel((680,1430))
    draw.rounded_rectangle((212,1430,1006,1736),radius=22,fill=paper)
font_path=str(ROOT/"assets/birthday-hand.ttf")
title=args.name+"，生日快乐！"
size=74
while size>30 and draw.textlength(title,font=ImageFont.truetype(font_path,size))>880:
    size-=2
ink=Image.new("RGB",(1,1),color).getpixel((0,0))
ink=tuple(round(channel*.56) for channel in ink)
draw.text((540,290),title,font=ImageFont.truetype(font_path,size),fill=ink,anchor="mm")
font=ImageFont.truetype(font_path,30)
draw.text((910,1790),"扫二维码，查看惊喜",font=font,fill=ink,anchor="mm")
qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q,border=4)
qr.add_data(url)
qr.make(fit=True)
modules=qr.modules_count+8
qr.box_size=232//modules
if qr.box_size<3:
    raise ValueError("请缩短入口地址，确保二维码清晰")
code=qr.make_image(fill_color="#402333",back_color="white").convert("RGB")
im.paste(code,(794+(232-code.width)//2,1520+(232-code.height)//2))
im.save(Path(output),"PNG")
