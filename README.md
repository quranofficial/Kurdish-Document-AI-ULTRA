# Kurdish Document AI ULTRA

Telegram document office focused on Sorani Kurdish, with PDF, Word, PowerPoint, OCR, conversion, translation and document styling tools.

## Features
- PDF text extraction, metadata inspection, PDF→DOCX, PDF→Powerpoint text reconstruction, page-by-page PDF splitting into a ZIP, OCR and structural PDF rewrite.
- DOCX and PPTX to PDF through LibreOffice.
- Create editable Word reports and PowerPoint presentations from Telegram text.
- Translate extracted document text to a selected language, including Sorani Kurdish (`ckb`).
- Per-user document styling controls: font family, font size and text color. Settings currently live in bot memory and reset when the process restarts.
- Right-to-left paragraph alignment for generated Word documents and slide text.
- Telegram inline menus, optional user allow-list and configurable upload-size limit.
- Docker Compose restart policy and GitHub Actions syntax validation.

> Important limitations: conversion and translation rebuild content and cannot guarantee exact reproduction of complex layouts, charts, handwriting, embedded objects or page breaks. PDF “optimization” currently rewrites the PDF structure; it does not promise image downsampling or a smaller file. OCR currently uses Arabic and English Tesseract models; Sorani OCR accuracy is not guaranteed. Translation uses an unofficial Google Translate endpoint and may be rate-limited.

## Start
1. Create a bot with Telegram's BotFather.
2. Copy `.env.example` to `.env` and set `BOT_TOKEN`. Optionally set `ADMIN_IDS`, `ALLOWED_USER_IDS` and document defaults.
3. Start: `docker compose up --build -d`.

Or install LibreOffice and Tesseract on the host, then run:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app
```

## Bot commands
- `/start` — main menu
- `/help` — help
- `/settings` — interactive font, size and text-color settings
- `/newdoc` — create a Word report from text
- `/newppt` — create a PowerPoint from text
- `/pdfinfo` — show metadata for the current PDF

Send a PDF, DOCX, PPTX, image or TXT file and choose an action. The available actions depend on the uploaded file type.

## Translation provider
`TRANSLATION_PROVIDER=google` uses the unofficial Google Translate endpoint through deep-translator and may be rate-limited. Set it to `none` to disable translation. For dependable commercial use, integrate an official translation API and store its API key only in environment variables.

## Hosting
GitHub Actions validates the code; it is not a reliable 24/7 Telegram polling host. Use a persistent Docker host or VPS with restart policy.

## Security and operations
Never commit `.env` or bot/API secrets. Temporary files are written under `WORK_DIR`. Restrict access with `ALLOWED_USER_IDS` for private deployments. Temporary document files should be cleaned periodically. Use a private repository if uploaded documents may contain sensitive information.
