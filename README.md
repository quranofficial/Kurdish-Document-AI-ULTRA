# Kurdish Document AI ULTRA

Telegram document office for Kurdish Sorani: PDF, DOCX, PPTX, OCR, conversion, translation and document styling.

## Included
- PDF text extraction, PDF→DOCX, PDF→Powerpoint reconstruction, OCR, merge/split helper functions and PDF rewrite/optimization.
- DOCX and PPTX to PDF using LibreOffice.
- Create editable Word reports/seminars and PowerPoint presentations from Telegram text.
- Translate extracted document text to Sorani and generate a Kurdish DOCX.
- RTL paragraph alignment and configurable default font, size, text color and page size.
- Telegram inline menus, allow-list support and configurable upload size.
- Docker Compose deployment and GitHub Actions Python validation.

> Conversion and translation rebuild content and cannot guarantee exact reproduction of complex layouts, charts, handwriting, embedded objects or page breaks.

## Start
1. Create a bot with Telegram's BotFather.
2. Copy `.env.example` to `.env`, set `BOT_TOKEN`, and optionally set `ADMIN_IDS` / `ALLOWED_USER_IDS`.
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
- `/settings` — formatting defaults
- `/newdoc` — create a Word report from text
- `/newppt` — create a PowerPoint from text

Send a PDF, DOCX, PPTX, image or TXT file and choose an action.

## Translation provider
`TRANSLATION_PROVIDER=google` uses the unofficial Google Translate endpoint through deep-translator and may be rate-limited. Set it to `none` to disable translation. For dependable commercial use, integrate an official translation API and store its API key only in environment variables.

## Hosting
GitHub Actions validates the code; it is not a reliable 24/7 Telegram polling host. Use a persistent Docker host or VPS with restart policy.

## Security
Never commit `.env` or bot/API secrets. Temporary files are written under `WORK_DIR`. Restrict access with `ALLOWED_USER_IDS` for private deployments and periodically clean temporary data.
