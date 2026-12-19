# The Autograph stay

Guest page for the 2-bedroom flat at The Autograph, JVC, Dubai.

Live at https://nachofuentestalens.github.io/autograph-stay/

- `index.html` is the page. It reads `data.json` (text, rules, photos and price table).
- `media/` holds the photos and video.
- `tools/sync.py` refreshes `data.json` and `media/` from the manager. A scheduled task runs it every few hours, so nothing here needs editing by hand.

Prices shown are estimates; the final price is confirmed on WhatsApp.
