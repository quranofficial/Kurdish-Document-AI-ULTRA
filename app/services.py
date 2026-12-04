import subprocess
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from docx import Document
from docx.shared import Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches, Pt as PPTPt
from pptx.dml.color import RGBColor as PPTRGB
from app.config import TRANSLATION_PROVIDER, DEFAULT_FONT, DEFAULT_FONT_SIZE, DEFAULT_TEXT_COLOR, DEFAULT_PAGE_SIZE

LANGS = {"ku":"ku","en":"en","ar":"ar","fa":"fa","tr":"tr","de":"de","fr":"fr","es":"es","ru":"ru","zh-CN":"zh-CN","ja":"ja"}

def convert_with_libreoffice(src: Path, outdir: Path, target: str) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = ["libreoffice", "--headless", "--convert-to", target, "--outdir", str(outdir), str(src)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    out = outdir / f"{src.stem}.{target}"
    if p.returncode or not out.exists():
        raise RuntimeError((p.stderr or p.stdout or "LibreOffice conversion failed")[-1200:])
    return out

def extract_pdf_text(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()

def merge_pdfs(paths, output: Path):
    writer = PdfWriter()
    for path in paths:
        writer.append(str(path))
    with output.open("wb") as f: writer.write(f)
    return output

def split_pdf(path: Path, output_dir: Path):
    reader = PdfReader(str(path)); results=[]
    for i, page in enumerate(reader.pages, 1):
        writer=PdfWriter(); writer.add_page(page)
        out=output_dir/f"{path.stem}_page_{i}.pdf"
        with out.open("wb") as f: writer.write(f)
        results.append(out)
    return results

def compress_pdf(path: Path, output_dir: Path):
    # Rewrites PDF structure; does not promise image downsampling.
    reader=PdfReader(str(path)); writer=PdfWriter()
    for page in reader.pages: writer.add_page(page)
    out=output_dir/f"{path.stem}_optimized.pdf"
    with out.open("wb") as f: writer.write(f)
    return out

def translate_text(text: str, target: str) -> str:
    if TRANSLATION_PROVIDER == "none": raise RuntimeError("Translation is disabled. Configure TRANSLATION_PROVIDER.")
    if TRANSLATION_PROVIDER != "google": raise RuntimeError("Unsupported translation provider.")
    from deep_translator import GoogleTranslator
    chunks=[text[i:i+4000] for i in range(0, len(text), 4000)]
    return "\n".join(GoogleTranslator(source="auto", target=LANGS.get(target,target)).translate(x) or "" for x in chunks)

def make_docx(text: str, output: Path, title="بەڵگەنامە", font=DEFAULT_FONT, size=DEFAULT_FONT_SIZE, color=DEFAULT_TEXT_COLOR):
    doc=Document(); sec=doc.sections[0]
    sec.page_width= Inches(8.27) if DEFAULT_PAGE_SIZE=="A4" else sec.page_width
    p=doc.add_paragraph()
    p.alignment=2
    r=p.add_run(title); r.bold=True; r.font.name=font; r.font.size=Pt(size+6)
    for line in text.splitlines():
        p=doc.add_paragraph()
        p.alignment=2
        r=p.add_run(line); r.font.name=font; r.font.size=Pt(size)
        try: r.font.color.rgb=RGBColor.from_string(color.lstrip("#"))
        except ValueError: pass
    doc.save(output); return output

def make_pptx(text: str, output: Path, title="پێشکەشکردن"):
    prs=Presentation()
    for idx, chunk in enumerate([x for x in text.split("\n\n") if x.strip()] or [text]):
        slide=prs.slides.add_slide(prs.slide_layouts[1 if idx else 0])
        slide.shapes.title.text = title if idx==0 else f"بەشی {idx+1}"
        body=slide.placeholders[1].text_frame
        body.text=chunk[:2500]
        for para in body.paragraphs:
            para.alignment=2
            for run in para.runs: run.font.name=DEFAULT_FONT; run.font.size=PPTPt(22)
    prs.save(output); return output

def ocr_image(path: Path) -> str:
    import pytesseract
    from PIL import Image
    return pytesseract.image_to_string(Image.open(path), lang="ara+eng")

def ocr_pdf(path: Path) -> str:
    from pdf2image import convert_from_path
    import pytesseract
    pages=convert_from_path(str(path), dpi=180)
    return "\n\n".join(pytesseract.image_to_string(p, lang="ara+eng") for p in pages)
