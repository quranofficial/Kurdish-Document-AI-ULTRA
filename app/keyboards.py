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

def file_actions(ext=None):
    common = [("وەرگێڕان بۆ کوردی", "translate:ku"), ("دەرهێنانی دەق", "extract:text")]
    if ext == ".pdf":
        actions = [
            [("PDF → Word", "convert:pdf_docx"), ("PDF → PowerPoint", "convert:pdf_pptx")],
            [("OCR / خوێندنەوەی وێنە", "extract:ocr"), ("فشاردانی پێکهاتەی PDF", "pdf:compress")],
            [("دابەشکردنی PDF بۆ پەڕە", "pdf:split"), ("زانیاری PDF", "pdf:info")],
            common,
        ]
    elif ext == ".docx":
        actions = [[("Word → PDF", "convert:docx_pdf")], common]
    elif ext == ".pptx":
        actions = [[("PowerPoint → PDF", "convert:pptx_pdf")], common]
    elif ext in {".png", ".jpg", ".jpeg"}:
        actions = [[("OCR / خوێندنەوەی وێنە", "extract:ocr")]]
    else:
        actions = [common]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in actions
    ])

def language_keyboard():
    langs = [("کوردی سۆرانی", "ku"), ("عەرەبی", "ar"), ("English", "en"), ("فارسی", "fa"),
             ("Türkçe", "tr"), ("Deutsch", "de"), ("Français", "fr"), ("Español", "es"),
             ("Русский", "ru"), ("中文", "zh-CN"), ("日本語", "ja"), ("اردو", "ur")]
    rows = []
    for i in range(0, len(langs), 2):
        rows.append([InlineKeyboardButton(text=label, callback_data=f"translate:{code}") for label, code in langs[i:i+2]])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def design_keyboard():
    rows = [
        [InlineKeyboardButton(text="فۆنت: Noto Sans Arabic", callback_data="design:font:Noto Sans Arabic"),
         InlineKeyboardButton(text="فۆنت: Arial", callback_data="design:font:Arial")],
        [InlineKeyboardButton(text="Times New Roman", callback_data="design:font:Times New Roman"),
         InlineKeyboardButton(text="DejaVu Sans", callback_data="design:font:DejaVu Sans")],
        [InlineKeyboardButton(text="قەبارە 10", callback_data="design:size:10"),
         InlineKeyboardButton(text="قەبارە 12", callback_data="design:size:12"),
         InlineKeyboardButton(text="قەبارە 14", callback_data="design:size:14")],
        [InlineKeyboardButton(text="قەبارە 16", callback_data="design:size:16"),
         InlineKeyboardButton(text="قەبارە 18", callback_data="design:size:18"),
         InlineKeyboardButton(text="قەبارە 22", callback_data="design:size:22")],
        [InlineKeyboardButton(text="ڕەش", callback_data="design:color:#202124"),
         InlineKeyboardButton(text="شین", callback_data="design:color:#1A73E8"),
         InlineKeyboardButton(text="سوور", callback_data="design:color:#B3261E")],
        [InlineKeyboardButton(text="سەوز", callback_data="design:color:#137333"),
         InlineKeyboardButton(text="ڕەشەی تەواو", callback_data="design:color:#000000")],
        [InlineKeyboardButton(text="گەڕاندنەوەی بنەڕەت", callback_data="design:reset:default")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)
