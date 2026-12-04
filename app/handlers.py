import shutil
import uuid
from pathlib import Path
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, FSInputFile
from app.config import WORK_DIR, MAX_FILE_MB, ALLOWED_USER_IDS, DEFAULT_FONT, DEFAULT_FONT_SIZE
from app.keyboards import main_menu, file_actions, language_keyboard
from app import services

router=Router()
pending={}

def allowed(uid): return not ALLOWED_USER_IDS or uid in ALLOWED_USER_IDS

@router.message(Command("start"))
async def start(m: Message):
    if not allowed(m.from_user.id): return await m.answer("دەستڕاگەیشتنت ڕێگەپێدراو نییە.")
    await m.answer("سڵاو! بەخێربێیت بۆ Kurdish Document AI ULTRA. فایلێک بنێرە یان ئامرازێک هەڵبژێرە.", reply_markup=main_menu())

@router.message(Command("help"))
async def help_cmd(m: Message):
    await m.answer("/start — سەرەتا\n/settings — ڕێکخستن\n/newdoc — دروستکردنی Word\n/newppt — دروستکردنی PowerPoint\nفایل بنێرە بۆ گۆڕین و وەرگێڕان.")

@router.message(Command("settings"))
async def settings(m: Message):
    await m.answer(f"فۆنت: {DEFAULT_FONT}\nقەبارە: {DEFAULT_FONT_SIZE}\nقەبارەی پەڕە: A4\nئاڕاستە: RTL بۆ دەقی کوردی و عەرەبی.")

@router.message(Command("newdoc"))
async def newdoc(m: Message):
    pending[m.from_user.id]="newdoc"
    await m.answer("دەقی ڕاپۆرت یان سیمینارەکەت بنێرە؛ فایلێکی Word دروست دەکەم.")

@router.message(Command("newppt"))
async def newppt(m: Message):
    pending[m.from_user.id]="newppt"
    await m.answer("دەقی پێشکەشکردنەکەت بنێرە. بە پارچەی دوو بۆشایی دابەشی سلاید دەکرێت.")

@router.message(F.document)
async def receive_document(m: Message):
    if not allowed(m.from_user.id): return
    doc=m.document
    if doc.file_size and doc.file_size > MAX_FILE_MB*1024*1024:
        return await m.answer(f"قەبارەی فایل زۆرە. سنوور: {MAX_FILE_MB}MB")
    ext=Path(doc.file_name or "upload.bin").suffix.lower()
    if ext not in {".pdf",".docx",".pptx",".png",".jpg",".jpeg",".txt"}:
        return await m.answer("ئەم فۆرماتە پشتگیری ناکرێت. PDF, DOCX, PPTX, PNG, JPG, TXT بنێرە.")
    work=WORK_DIR/uuid.uuid4().hex; work.mkdir(parents=True)
    tgfile=await m.bot.get_file(doc.file_id)
    src=work/(Path(doc.file_name or "upload").name)
    await m.bot.download_file(tgfile.file_path, destination=src)
    pending[m.from_user.id]={"dir":str(work),"src":str(src),"ext":ext}
    await m.answer(f"فایل وەرگیرا: {src.name}\nئێستا کردارێک هەڵبژێرە:", reply_markup=file_actions())

@router.callback_query(F.data.startswith("tools:"))
async def menu_tools(c: CallbackQuery):
    section=c.data.split(":")[1]
    await c.answer()
    descriptions={
      "pdf":"PDF: PDF→Word، PDF→PowerPoint، OCR، دەرهێنانی دەق، فشاردان و دابەشکردن.",
      "word":"Word: DOCX→PDF، دروستکردنی ڕاپۆرت و دەستکاریکردنی فۆنت.",
      "ppt":"PowerPoint: PPTX→PDF و دروستکردنی پێشکەشکردن.",
      "translate":"فایلەکە بنێرە، پاشان وەرگێڕان بۆ کوردی هەڵبژێرە.",
      "design":"ڕێکخستنی بنەڕەتی: فۆنت و قەبارە لە .env.",
      "help":"فایل بنێرە بۆ دەستپێکردن. /newdoc و /newppt بەکاربهێنە."
    }
    await c.message.answer(descriptions.get(section,"ئامراز"), reply_markup=language_keyboard() if section=="translate" else file_actions())

@router.callback_query(F.data.startswith(("convert:","translate:","extract:","pdf:")))
async def process_action(c: CallbackQuery):
    await c.answer("کارکردن دەستی پێکرد…")
    item=pending.get(c.from_user.id)
    if not isinstance(item,dict): return await c.message.answer("سەرەتا فایلێک بنێرە.")
    src=Path(item["src"]); work=Path(item["dir"]); data=c.data
    try:
        if data=="convert:docx_pdf" or data=="convert:pptx_pdf":
            out=services.convert_with_libreoffice(src,work,"pdf")
        elif data=="convert:pdf_docx":
            out=services.convert_with_libreoffice(src,work,"docx")
        elif data=="convert:pdf_pptx":
            text=services.extract_pdf_text(src)
            if not text: raise RuntimeError("دەقی PDF نەدۆزرایەوە؛ OCR بەکاربهێنە.")
            out=services.make_pptx(text,work/f"{src.stem}.pptx")
        elif data=="translate:ku":
            text=services.extract_pdf_text(src) if src.suffix.lower()==".pdf" else ""
            if src.suffix.lower()==".docx":
                from docx import Document
                text="\n".join(p.text for p in Document(src).paragraphs)
            if src.suffix.lower()==".pptx":
                from pptx import Presentation
                text="\n\n".join(sh.text for sl in Presentation(src).slides for sh in sl.shapes if sh.has_text_frame)
            if not text.strip(): raise RuntimeError("دەقی فایل نەخوێندرایەوە.")
            translated=services.translate_text(text,"ku")
            out=services.make_docx(translated,work/f"{src.stem}_ku.docx",title="وەرگێڕانی کوردی")
        elif data=="extract:text":
            if src.suffix.lower()==".pdf": text=services.extract_pdf_text(src)
            elif src.suffix.lower()==".docx":
                from docx import Document
                text="\n".join(p.text for p in Document(src).paragraphs)
            elif src.suffix.lower()==".pptx":
                from pptx import Presentation
                text="\n".join(sh.text for sl in Presentation(src).slides for sh in sl.shapes if sh.has_text_frame)
            else: text=src.read_text(errors="ignore")
            out=work/"extracted.txt"; out.write_text(text,encoding="utf-8")
        elif data=="extract:ocr":
            text=services.ocr_pdf(src) if src.suffix.lower()==".pdf" else services.ocr_image(src)
            out=services.make_docx(text,work/"ocr_result.docx",title="OCR Result")
        elif data=="pdf:compress":
            out=services.compress_pdf(src,work)
        else: raise RuntimeError("ئەم کردارە هێشتا بەردەست نییە.")
        await c.message.answer_document(FSInputFile(out))
    except Exception as e:
        await c.message.answer(f"هەڵە لە پرۆسەکردن: {str(e)[:900]}")
    finally:
        # Keep the source available for follow-up actions during this chat.
        pass

@router.message(F.text)
async def text_input(m: Message):
    mode=pending.get(m.from_user.id)
    if mode=="newdoc":
        work=WORK_DIR/uuid.uuid4().hex; work.mkdir(parents=True)
        out=services.make_docx(m.text,work/"report.docx",title="ڕاپۆرت / سیمینار")
        await m.answer_document(FSInputFile(out)); pending.pop(m.from_user.id,None)
    elif mode=="newppt":
        work=WORK_DIR/uuid.uuid4().hex; work.mkdir(parents=True)
        out=services.make_pptx(m.text,work/"presentation.pptx")
        await m.answer_document(FSInputFile(out)); pending.pop(m.from_user.id,None)
