"""Print a source-preserving inventory for a text-bearing PDF. Requires pdfplumber."""
import hashlib
import json
import sys
from pathlib import Path

import pdfplumber


def inventory(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    fields = ("text", "fontname", "size", "x0", "top", "x1", "bottom",
              "non_stroking_color", "stroking_color", "matrix")
    pages = []
    with pdfplumber.open(path) as document:
        for page in document.pages:
            glyphs = [{key: char.get(key) for key in fields} for char in page.chars]
            pages.append({
                "page": page.page_number, "width": page.width, "height": page.height,
                "rotation": page.rotation, "image_count": len(page.images),
                "text_estimate": page.extract_text() or "",
                "fonts": sorted({g["fontname"] for g in glyphs if g["fontname"]}),
                "needs_visual_transcription": not any((g["text"] or "").strip() for g in glyphs),
                "glyphs": glyphs,
            })
    return {"file": path.name, "sha256": digest, "units": "PDF user space", "pages": pages}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 pdf_inventory.py design.pdf")
    print(json.dumps(inventory(Path(sys.argv[1])), default=str, ensure_ascii=False, indent=2))
