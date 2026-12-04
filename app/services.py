import subprocess
import zipfile
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from docx import Document
from docx.shared import Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches, Pt as PPTPt
from pptx.dml.color import RGBColor as PPTColor
from app.config import TRANSLATION_PROVIDER, DEFAULT_FONT, DEFAULT_FONT_SIZE, DEFAULT_TEXT_COLOR, DEFAULT_PAGE_SIZE

LANGS = {
    "ku":"ckb", "ckb":"ckb", "en":"en", "ar":"ar", "fa":"fa", "tr":"tr",
    "de":"de", "fr":"fr", "es":"es", "ru":"ru", "zh":"zh-CN", "zh-CN":"zh-CN",
    "ja":"ja", "ko":"ko", "it":"it", "pt":"pt", "nl":"nl", "pl":"pl",
    "uk":"uk", "el":"el", "hi":"hi", "ur":"ur", "bn":"bn", "id":"id",
    "ms":"ms", "th":"th", "vi":"vi", "sv":"sv", "no":"no", "da":"da",
    "fi":"fi", "he":"iw", "ro":"ro", "hu":"hu", "cs":"cs", "sk":"sk",
    "bg":"bg", "sr":"sr", "hr":"hr", "sq":"sq", "hy":"hy", "ka":"ka",
    "az":"az", "uz":"uz", "ps":"ps", "ku-ckb":"ckb"
}

def convert_with_libreoffice(src: Path, outdir: Path, target: str) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = ["libreoffice", "--headless", "--convert-to", target, "--outdir", str(outdir), str(src)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    out = outdir / f"{src.stem}.{target}"
    if p.returncode or not out.exists():
        raise RuntimeError((p.stderr or p.stdout or "LibreOffice conversion failed")[-1200:])
    return out

def pdf_to_docx(path: Path, output: Path) -> Path:
    from pdf2docx import Converter
    converter = Converter(str(path))
    try:
        converter.convert(str(output))
    finally:
        converter.close()
    if not output.exists(): raise RuntimeError("PDF to Word conversion failed")
    return output

def extract_pdf_text(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()

def extract_document_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf": return extract_pdf_text(path)
    if suffix == ".docx":
        doc = Document(path)
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            parts.extend(" | ".join(cell.text for cell in row.cells) for row in table.rows)
        return "\n".join(parts)
    if suffix == ".pptx":
        prs = Presentation(path)
        return "\n\n".join(shape.text for slide in prs.slides for shape in slide.shapes if shape.has_text_frame)
    if suffix == ".txt": return path.read_text(encoding="utf-8", errors="replace")
    raise ValueError("Unsupported document type")

def pdf_info(path: Path) -> str:
    reader = PdfReader(str(path))
    encrypted = reader.is_encrypted
    try:
        if encrypted:
            reader.decrypt("")
        pages = len(reader.pages)
    except Exception:
        pages = "نەخوێندراوە (وشەی نهێنی پێویستە)"
    meta = reader.metadata
    title = (meta.title or "نەناسراو") if meta else "نەناسراو"
    author = (meta.author or "نەناسراو") if meta else "نەناسراو"
    size = path.stat().st_size / (1024 * 1024)
    encrypted_label = "بەڵێ" if encrypted else "نەخێر"
    return f"📑 زانیاری PDF\nناونیشان: {title}\nنووسەر: {author}\nژمارەی پەڕە: {pages}\nقەبارە: {size:.2f} MB\nپارێزراو بە وشەی نهێنی: {encrypted_label}"

def merge_pdfs(paths, output: Path):
    writer = PdfWriter()
    for path in paths: writer.append(str(path))
    with output.open("wb") as f: writer.write(f)
    return output

def split_pdf(path: Path, output_dir: Path):
    reader = PdfReader(str(path))
    results = []
    for i, page in enumerate(reader.pages, 1):
        writer = PdfWriter()
        writer.add_page(page)
        out = output_dir / f"{path.stem}_page_{i}.pdf"
        with out.open("wb") as f: writer.write(f)
        results.append(out)
    return results

def split_pdf_zip(path: Path, output_dir: Path) -> Path:
    files = split_pdf(path, output_dir)
    archive = output_dir / f"{path.stem}_pages.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in files: zf.write(file, arcname=file.name)
    return archive

def compress_pdf(path: Path, output_dir: Path):
    reader = PdfReader(str(path))
    writer = PdfWriter()
    for page in reader.pages: writer.add_page(page)
    out = output_dir / f"{path.stem}_optimized.pdf"
    with out.open("wb") as f: writer.write(f)
    return out

def translate_text(text: str, target: str) -> str:
    if TRANSLATION_PROVIDER == "none": raise RuntimeError("Translation is disabled. Configure TRANSLATION_PROVIDER.")
    if TRANSLATION_PROVIDER != "google": raise RuntimeError("Unsupported translation provider.")
    target_code = LANGS.get(target, target)
    from deep_translator import GoogleTranslator
    chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
    return "\n".join(GoogleTranslator(source="auto", target=target_code).translate(x) or "" for x in chunks)

def make_docx(text: str, output: Path, title="بەڵگەنامە", font=DEFAULT_FONT, size=DEFAULT_FONT_SIZE, color=DEFAULT_TEXT_COLOR):
    doc = Document()
    sec = doc.sections[0]
    if DEFAULT_PAGE_SIZE == "A4":
        sec.page_width = Inches(8.27)
        sec.page_height = Inches(11.69)
    p = doc.add_paragraph()
    p.alignment = 2
    r = p.add_run(title)
    r.bold = True
    r.font.name = font
    r.font.size = Pt(size + 6)
    for line in text.splitlines():
        p = doc.add_paragraph()
        p.alignment = 2
        r = p.add_run(line)
        r.font.name = font
        r.font.size = Pt(size)
        try: r.font.color.rgb = RGBColor.from_string(color.lstrip("#"))
        except (ValueError, AttributeError): pass
    doc.save(output)
    return output

def make_pptx(text: str, output: Path, title="پێشکەشکردن", font=DEFAULT_FONT, size=DEFAULT_FONT_SIZE, color=DEFAULT_TEXT_COLOR):
    prs = Presentation()
    chunks = [x.strip() for x in text.split("\n\n") if x.strip()] or [text]
    for idx, chunk in enumerate(chunks):
        slide = prs.slides.add_slide(prs.slide_layouts[1 if idx else 0])
        slide.shapes.title.text = title if idx == 0 else f"بەشی {idx+1}"
        body = slide.placeholders[1].text_frame
        body.text = chunk[:2500]
        for para in body.paragraphs:
            para.alignment = 2
            for run in para.runs:
                run.font.name = font
                run.font.size = PPTPt(size + 8)
                try: run.font.color.rgb = PPTColor.from_string(color.lstrip("#"))
                except (ValueError, AttributeError): pass
    prs.save(output)
    return output

def ocr_image(path: Path) -> str:
    import pytesseract
    from PIL import Image
    return pytesseract.image_to_string(Image.open(path), lang="ara+eng")

def ocr_pdf(path: Path) -> str:
    from pdf2image import convert_from_path
    import pytesseract
    pages = convert_from_path(str(path), dpi=180)
    return "\n\n".join(pytesseract.image_to_string(p, lang="ara+eng") for p in pages)
