# Kullanim (proje kokunde): python3 tv_banner_yap.py
# assets/logo.png'den 640x360 TV afisi uretir -> icons/drawable-xhdpi/tv_banner.png
import pathlib, shutil, sys, time
try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    print('Pillow yok. Once: pkg install python-pillow'); sys.exit(1)
src = pathlib.Path('assets/logo.png')
if not src.exists():
    print('assets/logo.png yok'); sys.exit(1)
W, H = 640, 360
logo = Image.open(src).convert('RGBA')
bbox = logo.getbbox()
if bbox: logo = logo.crop(bbox)
h = 236
logo = logo.resize((max(1, int(logo.width * h / logo.height)), h), Image.LANCZOS)
if logo.width > W - 80:
    w = W - 80
    logo = logo.resize((w, max(1, int(logo.height * w / logo.width))), Image.LANCZOS)
bg = Image.new('RGBA', (W, H), (10, 10, 14, 255))
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(glow)
d.ellipse((W // 2 - 190, H // 2 - 130, W // 2 + 190, H // 2 + 130), fill=(229, 57, 53, 70))
bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(60)))
bg.alpha_composite(logo, ((W - logo.width) // 2, (H - logo.height) // 2))
out = pathlib.Path('icons/drawable-xhdpi/tv_banner.png')
if out.exists():
    shutil.copy(out, f'{out}.yedek_{time.strftime("%H%M%S")}')
bg.convert('RGB').save(out)
shutil.copy(out, 'assets/tv_banner.png')
print('TAMAM', out, bg.size)
