import os
import pymupdf
from PIL import Image

def generate_all_favicons():
    static_dir = os.path.join("app", "static")
    img_dir = os.path.join(static_dir, "img")
    os.makedirs(img_dir, exist_ok=True)

    # Pure Vector SVG for Schäfer & SIS Interlogistik (S-Group Gateway)
    # Deep Navy / Ocean Blue (#003366 -> #002244) with Signal Sky (#38BDF8) accent
    # Font-independent geometric paths for 'SIS'
    svg_content = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="sisGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0284C7"/>
      <stop offset="40%" stop-color="#003366"/>
      <stop offset="100%" stop-color="#001A33"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="14" fill="url(#sisGrad)"/>
  
  <!-- Left 'S' Path -->
  <path d="M 23 20 L 15 20 C 13.3 20 12 21.3 12 23 L 12 27 C 12 28.7 13.3 30 15 30 L 20 30 C 21.7 30 23 31.3 23 33 L 23 37 C 23 38.7 21.7 40 20 40 L 12 40 M 12 20 L 12 24 M 23 36 L 23 40" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
  
  <!-- Center 'I' Path -->
  <path d="M 32 20 L 32 40" fill="none" stroke="#38BDF8" stroke-width="3.5" stroke-linecap="round"/>
  
  <!-- Right 'S' Path -->
  <path d="M 52 20 L 44 20 C 42.3 20 41 21.3 41 23 L 41 27 C 41 28.7 42.3 30 44 30 L 49 30 C 50.7 30 52 31.3 52 33 L 52 37 C 52 38.7 50.7 40 49 40 L 41 40 M 41 20 L 41 24 M 52 36 L 52 40" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
  
  <!-- Seaport Gateway Horizon Anchor Indicator -->
  <rect x="15" y="47" width="34" height="2.5" rx="1.25" fill="#38BDF8"/>
</svg>"""

    svg_path = os.path.join(static_dir, "favicon.svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print("Saved pure vector SVG:", svg_path)

    # Render vector SVG to high-res master pixmap (1024x1024) via PyMuPDF
    doc = pymupdf.open(stream=svg_content.encode("utf-8"), filetype="svg")
    zoom_matrix = pymupdf.Matrix(16, 16)
    pix = doc[0].get_pixmap(matrix=zoom_matrix, alpha=True)
    master_im = Image.frombytes("RGBA", [pix.width, pix.height], pix.samples)
    print(f"Master rendered image: {master_im.size}")

    # 512x512 Master icon
    im512 = master_im.resize((512, 512), Image.Resampling.LANCZOS)
    im512.save(os.path.join(img_dir, "sgroup_icon.png"), "PNG")
    im512.save(os.path.join(static_dir, "favicon-512x512.png"), "PNG")

    # 180x180 Apple Touch Icon
    im180 = master_im.resize((180, 180), Image.Resampling.LANCZOS)
    im180.save(os.path.join(static_dir, "apple-touch-icon.png"), "PNG")

    # 32x32 Standard desktop tab favicon
    im32 = master_im.resize((32, 32), Image.Resampling.LANCZOS)
    im32.save(os.path.join(static_dir, "favicon-32x32.png"), "PNG")

    # 16x16 Small tab favicon
    im16 = master_im.resize((16, 16), Image.Resampling.LANCZOS)
    im16.save(os.path.join(static_dir, "favicon-16x16.png"), "PNG")

    # Multi-resolution ICO (16, 32, 48, 64, 128, 256)
    ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    im512.save(os.path.join(static_dir, "favicon.ico"), format="ICO", sizes=ico_sizes)

    print("Successfully generated all S-Group brand favicons and icons!")

if __name__ == "__main__":
    generate_all_favicons()
