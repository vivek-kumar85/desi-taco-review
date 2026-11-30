"""Build the published review page from src/.

    python src/build.py

Writes into public/ (what Cloudflare serves at desitaco.arthproductionhouse.com):
  index.html            template.html with gen.js inlined
  logo.avif / .webp / .png  the round logo (AVIF is half the bytes of WebP;
                        phones that can't show it get WebP, old iPhones PNG)
  fonts/*.woff2         the Baloo 2 heading font, served from this site
  favicon.png           browser tab icon
  apple-touch-icon.png  iPhone home-screen icon (logo on navy, no transparency)
"""
import shutil
from pathlib import Path

from PIL import Image

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / "public"
NAVY = (11, 18, 48, 255)


def build_images():
    logo = Image.open(SRC / "logo_source.png").convert("RGBA")
    web = logo.resize((312, 312), Image.LANCZOS)  # sharp at the 128px display size on 2-3x screens
    web.save(OUT / "logo.avif", "AVIF", quality=50, speed=2)  # ~30 KB, looks the same as the WebP
    web.save(OUT / "logo.webp", "WEBP", quality=80, method=6)
    web.save(OUT / "logo.png", "PNG", optimize=True)
    logo.resize((48, 48), Image.LANCZOS).save(OUT / "favicon.png", "PNG", optimize=True)
    # iOS fills transparency with black, so put the logo on the signboard navy
    icon = Image.new("RGBA", (180, 180), NAVY)
    mark = logo.resize((160, 160), Image.LANCZOS)
    icon.alpha_composite(mark, (10, 10))
    icon.convert("RGB").save(OUT / "apple-touch-icon.png", "PNG", optimize=True)


def build_page():
    html = (SRC / "template.html").read_text(encoding="utf-8")
    html = html.replace("{{GEN}}", (SRC / "gen.js").read_text(encoding="utf-8"))
    assert "{{" not in html, "a placeholder was left in the page"
    (OUT / "index.html").write_bytes(html.encode("utf-8"))  # LF line endings
    return len(html.encode("utf-8"))


def copy_fonts():
    # made once from tools/fonts with:
    # python -m fontTools.subset tools/fonts/Baloo2-800.ttf --unicodes="U+0020-007E,U+00A0-00FF,U+2010-2027,U+2030-203A,U+20B9" --layout-features="*" --flavor=woff2 --output-file=src/fonts/baloo2-800-latin.woff2
    (OUT / "fonts").mkdir(exist_ok=True)
    for f in (SRC / "fonts").glob("*.woff2"):
        shutil.copyfile(f, OUT / "fonts" / f.name)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    build_images()
    copy_fonts()
    size = build_page()
    for name in ("index.html", "logo.avif", "logo.webp", "logo.png", "fonts/baloo2-800-latin.woff2", "favicon.png", "apple-touch-icon.png"):
        print(f"{name:22} {(OUT / name).stat().st_size:>7} bytes")
    print("page html", size, "bytes")
