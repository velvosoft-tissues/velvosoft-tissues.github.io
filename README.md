# Velvosoft website

Static website for **Velvosoft**, a Bengaluru-based tissue and hygiene product manufacturer.

Live at **https://velvosoft-tissues.github.io/** (GitHub Pages, `main` branch).

## How it works

- All page content (products, FAQs, blog posts, contact details) lives in `build.py`.
- Run `python3 build.py` to regenerate the `.html` files, then commit and push.
- `assets/css/style.css` holds the design, `assets/js/main.js` the behaviour.

## Enquiry flow

Visitors add products to an enquiry list that is saved only in their own browser.
"Send on WhatsApp" opens WhatsApp with the list pre-filled for one of the two sales numbers.
"Send via Gmail" opens the Gmail app (or Gmail in the browser on desktop) with the message
pre-filled to sales@velvosoft.biz. No data is stored on any server.

## Images

All product images in `assets/img/real/` are real Velvosoft photos, processed by
`tools/enhance.py` (Apple Vision cut-out, colour correction, studio background and
shadow). Re-run it after adding new photos to the media folder:

    python3 tools/enhance.py "/Users/motouseg/Documents/Velvosoft media"

The bear mascot (`assets/img/mascot.webp`) was cut out from the Velvosoft
"Buy 3 Get 1 Free" poster.
