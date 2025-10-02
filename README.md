# WhatsApp Automation Tool

Modern desktop GUI application (PyQt5 + Selenium) for semi-automated bulk messaging, number validation, and media sending on WhatsApp Web with persistent session support.

## Key Features
- Persistent WhatsApp Web login (Chrome user-data profile) – no need to scan QR every run.
- Bulk text message sending.
- Bulk image (with optional caption) sending.
- Number list analyzer: distinguishes WhatsApp-registered vs invalid/not-on-WhatsApp numbers.
- Invalid number filtering (skips and logs numbers that return the WhatsApp "invalid / incorrect" state).
- Customizable random delay (rate limiting) between sends (min/max ranges) to emulate human behavior.
- Clipboard + direct input fallback strategy for reliable message entry.
- Robust compose box detection (multi-heuristic + JS DOM scoring) to avoid mistaking the search bar for the chat box.
- Session export / restore (IndexedDB extraction path retained) – current primary method uses persistent Chrome profile directory.
- Logging panel with real‑time status (sent, invalid, reviewed counts) and structured internal debug logs.
- Simple account (single-session) management with logout capability.
- Excel number list import (supports `.xlsx` splits) and range-based number generation utility.
- Dark themed rebranded UI with clickable GitHub profile link.

## Technology Stack
- Language: Python 3.x
- GUI: PyQt5
- Automation: Selenium WebDriver (Chrome) + chromedriver-autoinstaller (auto-matching driver)
- Auxiliary: pyperclip (clipboard), xlrd (Excel reading), requests (misc utilities), jdatetime/pytz (time/date handling), python-json-logger (structured logs)

(No Puppeteer / Playwright; the project uses Selenium exclusively.)

## Project Structure (Simplified)
- `main.py` – Application entry / GUI wiring.
- `browserCtrl.py` – Core automation thread (`Web` class) handling navigation, sending, analysis, session persistence.
- `wasender.py` – Generated PyQt5 UI code (rebranded).
- `importNumber.py`, `generate.py` – Number import & generation helpers.
- `appLog.py` – Logging helpers.
- `dataset/` – Example Excel number list splits.
- `temp/` – Runtime data (Chrome profile, cache, session artifacts).
- `ui/` – Qt Designer `.ui` sources.
- `src/` – Misc assets (logging config, dpi adjustments).

## Session Persistence
Primary persistence is achieved via launching Chrome with a dedicated `--user-data-dir` inside `temp/chrome_profile`. After the first successful QR login, future runs reuse cookies, localStorage, and IndexedDB so no new QR scan is needed.

Legacy path for IndexedDB extraction (`_persist_session_once`) is retained as a secondary approach; JSON session artifacts may be stored in `temp/cache/`.

## Invalid Number Filtering
When a navigation to `https://web.whatsapp.com/send?phone=<number>` yields markup or text tokens indicating an invalid / non-WhatsApp number ("invalid" / "incorrect"), the tool flags and logs it, increments the invalid counter, and skips attempting to send.

## Custom Rate Limitation
For each successful send, a random sleep within user‑configured min/max bounds is applied (both for text and image modes) to reduce automated signature and mimic natural pauses.

## Compose Box Detection (Reliability Enhancements)
The application employs a layered strategy:
1. Heuristic XPath scan excluding search bar attributes (`data-tab=3`, aria-label/placeholder containing 'search').
2. JS DOM scoring of all `div[contenteditable=true][role=textbox]` elements (prefers lower-on-page, message-labeled nodes).
3. Fallback to deepest editable descendant of `<footer>`.
This mitigates WhatsApp Web UI changes and avoids misdirected keystrokes.

## Installation
Create / activate a virtual environment (recommended), then install dependencies:
```bash
pip install -r requirements.txt
```

## Running
```bash
python main.py
```
On first launch, a Chrome window opens to WhatsApp Web. Scan the QR. Future launches reuse the session automatically.

## Usage Workflow
1. Import or generate number list.
2. (Optional) Run the Check tab to filter valid WhatsApp numbers.
3. Enter message text (or choose image & caption).
4. Set min/max delay.
5. Start sending.
6. Monitor progress in the log pane; review counts for Sent / Invalid / Total.

## Troubleshooting
- If compose box isn’t found: DOM changes may have occurred; open an issue with logs.
- If session seems lost: delete `temp/chrome_profile` and re-login.
- Excel read errors: ensure files are `.xlsx` and not locked by another program.

## Roadmap (Potential Enhancements)
- Multi-account profile switching.
- CSV export of results (sent / invalid separation).
- Proxy & user-agent rotation.
- Rate strategy presets (slow/normal/aggressive).
- Optional Playwright backend (experimental).

## Safety & Responsibility
Use this tool responsibly. Respect WhatsApp’s Terms of Service and anti-spam policies. Excessive automation can lead to temporary or permanent account restrictions.

## Author / Branding
Developed & rebranded by Syed Bilal – GitHub: [@syedbilalalam1](https://github.com/syedbilalalam1)

## License
(Add your chosen license here, e.g., MIT, or specify if private.)

---
Feel free to open issues or feature requests via GitHub once the repository is published.
