from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    rows = [
        [InlineKeyboardButton(text="📄 PDF Tools", callback_data="tools:pdf"),
         InlineKeyboardButton(text="📝 Word Tools", callback_data="tools:word")],
        [InlineKeyboardButton(text="📊 PowerPoint", callback_data="tools:ppt"),
         InlineKeyboardButton(text="🌐 وەرگێڕان", callback_data="tools:translate")],
        [InlineKeyboardButton(text="🎨 دیزاین و فۆنت", callback_data="tools:design"),
         InlineKeyboardButton(text="❓ یارمەتی", callback_data="tools:help")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)

def file_actions():
    actions = [
        [("PDF → Word", "convert:pdf_docx"), ("PDF → PowerPoint", "convert:pdf_pptx")],
        [("Word → PDF", "convert:docx_pdf"), ("PowerPoint → PDF", "convert:pptx_pdf")],
        [("وەرگێڕان بۆ کوردی", "translate:ku"), ("دەرهێنانی دەق", "extract:text")],
        [("OCR / خوێندنەوەی وێنە", "extract:ocr"), ("فشاردانی PDF", "pdf:compress")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in actions
    ])
