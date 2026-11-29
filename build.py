#!/usr/bin/env python3
"""Generates the Velvosoft static website.

All page content lives in this file. Edit the data below, then run:
    python3 build.py
The generated .html files are what GitHub Pages serves.
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
SITE_URL = "https://velvosoft-tissues.github.io/"

BRAND = {
    "name": "Velvosoft",
    "tagline": "No more mess!",
    "email": "sales@velvosoft.biz",
    "phones": [("+91 91872 03048", "919187203048"), ("+91 76193 47362", "917619347362")],
    "address": "#15 Ayan Enclave, Adde Vishvanathpura, Off Dodda Ballapura Road, Arkere Village, Bengaluru 562157",
    "address_short": "Arkere Village, Bengaluru 562157",
    "youtube": "https://www.youtube.com/@Velvosoft",
    "instagram": "https://www.instagram.com/velvosoft",
    "map_query": "Arkere Village, Dodda Ballapura Road, Bengaluru 562157",
}

# ---------------------------------------------------------------- icons
ICON = {
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
    "brush": '<path d="m9.06 11.9 8.07-8.06a2.85 2.85 0 1 1 4.03 4.03l-8.06 8.08"/><path d="M7.07 14.94c-1.66 0-3 1.35-3 3.02 0 1.33-2.5 1.52-2 2.02 1.08 1.1 2.49 2.02 4 2.02 2.2 0 4-1.8 4-4.04a3.01 3.01 0 0 0-3-3.02z"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "truck": '<path d="M10 17h4V5H2v12h3"/><path d="M20 17h2v-3.34a4 4 0 0 0-1.17-2.83L19 9h-5v8h1"/><circle cx="7.5" cy="17.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
    "box": '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "sparkle": '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "factory": '<path d="M2 20a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8l-7 5V8l-7 5V4a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M17 18h1"/><path d="M12 18h1"/><path d="M7 18h1"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
}


def icon(name):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICON[name] + '</svg>')


WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.47 14.38c-.3-.15-1.75-.86-2.02-.96-.27-.1-.47-.15-.67.15-.2.3-.77.96-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.38-1.47-.88-.79-1.47-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.06 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.48.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.08 1.75-.72 2-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35zM12.05 21.5h-.01a9.4 9.4 0 0 1-4.8-1.32l-.34-.2-3.57.94.95-3.48-.22-.36a9.43 9.43 0 0 1-1.45-5.03c0-5.2 4.24-9.44 9.45-9.44 2.52 0 4.89.99 6.67 2.77a9.37 9.37 0 0 1 2.76 6.68c0 5.2-4.24 9.44-9.44 9.44zm8.04-17.48A11.3 11.3 0 0 0 12.05.69C5.78.69.68 5.79.68 12.05c0 2 .52 3.96 1.52 5.68L.58 23.62l6.03-1.58a11.33 11.33 0 0 0 5.43 1.38h.01c6.26 0 11.36-5.1 11.37-11.36 0-3.04-1.18-5.89-3.33-8.04z"/></svg>')
GMAIL_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M2 6.5V18a1.5 1.5 0 0 0 1.5 1.5H7V11l-5-4.5z"/><path fill="#34A853" d="M17 19.5h3.5A1.5 1.5 0 0 0 22 18V6.5L17 11z"/><path fill="#FBBC04" d="M17 5v6l5-4.5V5.6a1.6 1.6 0 0 0-2.6-1.3z"/><path fill="#EA4335" d="M7 11V5l5 3.8L17 5v6l-5 3.8z"/><path fill="#C5221F" d="M2 5.6v.9L7 11V5L4.6 3.3A1.6 1.6 0 0 0 2 5.6z"/></svg>')
YT_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31.4 31.4 0 0 0 0 12a31.4 31.4 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31.4 31.4 0 0 0 24 12a31.4 31.4 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6z"/></svg>'
IG_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 1.2.1 1.8.2 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.4 1.1.4 2.2.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1.1.4-2.2.4-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-1.2-.1-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1.1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8c.1-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1.1-.4 2.2-.4C8.4 2.2 8.8 2.2 12 2.2M12 0C8.7 0 8.3 0 7.1.1 5.8.1 4.9.3 4.1.6c-.8.3-1.5.7-2.1 1.4C1.3 2.7.9 3.3.6 4.1.3 4.9.1 5.8.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.1 1.3.3 2.2.6 2.9.3.8.7 1.5 1.4 2.1.7.7 1.3 1.1 2.1 1.4.8.3 1.6.5 2.9.6 1.2.1 1.6.1 4.9.1s3.7 0 4.9-.1c1.3-.1 2.2-.3 2.9-.6.8-.3 1.5-.7 2.1-1.4.7-.7 1.1-1.3 1.4-2.1.3-.8.5-1.6.6-2.9.1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.1-1.3-.3-2.2-.6-2.9-.3-.8-.7-1.5-1.4-2.1C21.3 1.3 20.7.9 19.9.6 19.1.3 18.2.1 16.9.1 15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 1 0 0 12.4 6.2 6.2 0 0 0 0-12.4zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.8a1.4 1.4 0 1 0 0 2.9 1.4 1.4 0 0 0 0-2.9z"/></svg>'

# ---------------------------------------------------------------- products
CATEGORIES = [
    ("napkins", "Napkins", "Table, party, cube and custom printed napkins"),
    ("facial", "Facial Tissues", "Ultra-soft boxes and refill packs"),
    ("rolls", "Rolls & Towels", "Toilet rolls, kitchen towels, M-fold and jumbo rolls"),
    ("hygiene", "Home Care", "Dishwash, glass, toilet, bathroom and floor cleaners"),
]
CAT_NAME = {c[0]: c[1] for c in CATEGORIES}

PRODUCTS = [
    dict(id="regular-napkins", name="Regular Soft Table Napkins", cat="napkins", img="real/napkins.jpg", img2="real/napkins-2.jpg",
         desc="Soft and absorbent napkins for everyday use at homes, offices, restaurants and caterers.",
         specs=[("Sizes", "27×27 cm, 30×30 cm (custom sizes on request)"), ("Ply", "Single or double"), ("Material", "Biodegradable, absorbent")],
         unit="packs", featured=True),
    dict(id="party-napkins", name="Snack / Party Napkins", cat="napkins", img="real/napkins-2.jpg",
         desc="Compact and neat napkins for events, snacks, cafés and casual gatherings.",
         specs=[("Size", "22×22 cm"), ("Ply", "Single or double"), ("Finish", "Plain or custom printed")],
         unit="packs", featured=True),
    dict(id="custom-printed-napkins", name="Custom Branded Napkins & Tissue Boxes", cat="napkins", img="real/facial-stack.jpg", img2="real/facial-box-table.jpg",
         desc="Napkins and tissue boxes printed with your logo, brand name or design, so every table and counter carries your brand.",
         specs=[("Sizes", "22×22, 27×27, 30×30 cm"), ("Ply", "Single or double"), ("Print", "Logo, name or artwork on napkins and boxes")],
         unit="packs", featured=True),
    dict(id="cube-napkins", name="Cube Napkins", cat="napkins", img=None,
         desc="Stylish and convenient napkins designed for table use and quick access.",
         specs=[("Use", "Restaurants, cafés, hotels"), ("Finish", "Plain or branded packaging")],
         unit="packs"),
    dict(id="facial-tissue-box", name="Soft Facial Tissue Box", cat="facial", img="real/facial-front.jpg", img2="real/facial-stack.jpg",
         desc="Ultra-gentle facial tissues in a neat box. Brings comfort to the home, office or car.",
         specs=[("Ply", "2 ply"), ("Pulls", "100 pulls (100 × 2 sheets)"), ("Sheet size", "19 × 20 cm"), ("Branding", "Custom box printing available")],
         unit="boxes", featured=True),
    dict(id="facial-tissue-refills", name="Soft Facial Tissue Refills", cat="facial", img=None,
         desc="Soft facial tissue refill packs that are gentle on skin and easy on the budget.",
         specs=[("Ply", "Single or double"), ("Pack", "Soft refill pouch")],
         unit="packs"),
    dict(id="toilet-rolls", name="Toilet Rolls", cat="rolls", img="real/toilet-2.jpg", img2="real/toilet.jpg",
         desc="Gentle, hygienic and safe for daily use, in different weights for personal and commercial needs.",
         specs=[("Ply", "Single or double"), ("Weights", "Multiple options"), ("Use", "Homes, offices, hotels")],
         unit="rolls", featured=True),
    dict(id="kitchen-towels", name="Kitchen Towels", cat="rolls", img="real/kitchen-2.jpg", img2="real/kitchen.jpg",
         desc="Strong, absorbent kitchen rolls for spills, cleaning and food service.",
         specs=[("Use", "Kitchens, restaurants, food service"), ("Pack", "Single and multi-roll packs")],
         unit="rolls"),
    dict(id="m-fold-towels", name="M-Fold Hand Towels", cat="rolls", img=None,
         desc="Hand towels that dispense one sheet at a time, for washrooms in offices, malls and hospitals.",
         specs=[("Fold", "M-fold"), ("Use", "Washroom dispensers")],
         unit="packs"),
    dict(id="jumbo-rolls", name="Jumbo Rolls (JRT / HRT)", cat="rolls", img=None,
         desc="High-capacity jumbo toilet rolls and hand roll towels for commercial and bulk use.",
         specs=[("Types", "JRT (jumbo toilet roll), HRT (hand roll towel)"), ("Use", "High-traffic washrooms")],
         unit="rolls"),
    dict(id="combo-pack", name="Combo Pack", cat="rolls", img="real/combo.jpg",
         desc="A value pack that combines our popular tissue products. Ask us for the current combination.",
         specs=[("Includes", "Mix of tissue products"), ("Ideal for", "Homes and small offices")],
         unit="packs"),
    dict(id="scrubex", name="Scrubex Dishwash Liquid", cat="hygiene", img="real/scrubex.jpg",
         desc="2× stain removal with the extra power of lemon. Cuts through tough grease, removes food odour and leaves utensils sparkling clean.",
         specs=[("Type", "Dishwash liquid"), ("Fragrance", "Lemon"), ("Use", "Utensils, plates, cookware")],
         unit="bottles", featured=True),
    dict(id="shinex", name="Shinex Glass Cleaner", cat="hygiene", img="real/shinex.jpg",
         desc="Glass and multi-surface cleaner in a trigger spray, for a streak-free shine on all glass surfaces.",
         specs=[("Type", "Glass &amp; multi-surface cleaner"), ("Pack", "Trigger spray bottle"), ("Use", "Windows, mirrors, glass tops")],
         unit="bottles"),
    dict(id="sanitex", name="Sanitex Toilet Cleaner", cat="hygiene", img="real/sanitex.jpg",
         desc="Advanced, power-packed formula that removes tough stains, fights germs and leaves a sparkling clean surface.",
         specs=[("Type", "Toilet cleaner"), ("Pack", "Angled-neck bottle"), ("Benefits", "Removes stains, fights germs")],
         unit="bottles"),
    dict(id="proex", name="Proex Bathroom Cleaner", cat="hygiene", img="real/proex.jpg",
         desc="2× more power. Removes stains, germs and odour from toilet bowls, sinks and bathroom surfaces.",
         specs=[("Type", "Bathroom cleaner"), ("Use", "Toilet bowls, sinks, tiles"), ("Benefits", "Removes stains, germs, odour")],
         unit="bottles"),
    dict(id="mopex", name="Mopex Floor Cleaner", cat="hygiene", img="real/mopex.jpg", img2="real/mopex-blue.jpg",
         desc="Disinfectant surface cleaner for everyday mopping, safe for marble, granite and tiles.",
         specs=[("Type", "Disinfectant floor cleaner"), ("Suitable for", "Marble, granite, tiles")],
         unit="bottles"),
]

CAT_IMG = {"napkins": "real/napkins.jpg", "facial": "real/facial-front.jpg", "rolls": "real/kitchen-2.jpg", "hygiene": "real/homecare-lineup.jpg"}

INDUSTRIES = [("🍽️", "Restaurants & cafés"), ("🏨", "Hotels"), ("🏢", "Offices"), ("🏥", "Hospitals & clinics"),
              ("💇", "Salons & spas"), ("🎉", "Events & caterers"), ("🛒", "Retail & supermarkets"), ("🏠", "Homes")]

TESTIMONIALS = [
    ("Great company and products. Their products have a unique texture that is gentle on skin, making it suitable for everyday household and personal care needs.",
     "Dr Amol Gramle", "Founder – Oquii™ Healthcare", "testimonial-amol.jpg"),
    ("I have been working with these guys for years now! With lots of hard work and timely communication, they made sure they delivered the best to me. Highly recommended!",
     "Hasan Lala", "Head of Marketing Strategy, PepsiCo", "testimonial-hasan.jpg"),
]

FAQS = [
    ("Do you supply in bulk to businesses?",
     "Yes. Bulk supply is our core business. We work with restaurants, hotels, offices, hospitals, retailers and distributors. Add the products you need to your enquiry list and send it to us for a quote."),
    ("Can you print our logo on napkins and tissue boxes?",
     "Yes. Napkins can be printed with your logo, brand name or design, and tissue boxes and packaging can be branded too. See our Custom Branding page for how it works."),
    ("What napkin sizes are available?",
     "Our standard napkin sizes are 22×22 cm, 27×27 cm and 30×30 cm. Other sizes can be made on request."),
    ("Do you offer single and double ply?",
     "Yes. Most of our napkins and tissues are available in single or double ply."),
    ("What is the minimum order quantity?",
     "It depends on the product and on whether you need custom printing. Send us an enquiry with the products and quantities you have in mind, and we will confirm."),
    ("How do I place an order?",
     "Add products to your enquiry list, fill in your details and send the list to us on WhatsApp or by email. Our team will reply with pricing, delivery time and next steps."),
    ("Where are you located?",
     "Our facility is at " + BRAND["address"] + "."),
]

# ---------------------------------------------------------------- blog
POSTS = [
    dict(slug="choosing-the-right-tissue-for-your-restaurant", date="2026-11-30", img="real/blog-napkins.jpg",
         title="How to Choose the Right Tissue Products for Your Restaurant",
         excerpt="Napkin size, ply, dispensers and branding: a practical guide to stocking your restaurant with the right tissue products.",
         body="""
<p>Tissue products are a small line on a restaurant's budget, but guests notice them at every table and in every washroom. The right choices keep tables tidy, washrooms hygienic and costs under control.</p>
<h2>1. Match the napkin size to the meal</h2>
<table><tr><th>Size</th><th>Best for</th></tr>
<tr><td>22×22 cm</td><td>Snacks, quick service, cafés, tea and coffee</td></tr>
<tr><td>27×27 cm</td><td>Casual dining and everyday table service</td></tr>
<tr><td>30×30 cm</td><td>Full meals, fine dining and banquets</td></tr></table>
<h2>2. Choose the right ply</h2>
<p><b>Single ply</b> works well for high-volume, quick-service use where guests take several napkins. <b>Double ply</b> is softer and stronger, so guests usually need fewer, which suits sit-down dining.</p>
<h2>3. Do not forget the washroom</h2>
<p>For washrooms, <b>M-fold hand towels</b> dispense one sheet at a time and reduce waste. Busy outlets often move to <b>jumbo rolls (JRT)</b> and <b>hand roll towels (HRT)</b>, which need changing less often.</p>
<h2>4. Keep kitchen towels within reach</h2>
<p>Absorbent kitchen rolls handle spills and surface wiping quickly, and keep cloth towels out of food-prep areas.</p>
<h2>5. Consider custom-printed napkins</h2>
<p>Printing your logo on napkins is an inexpensive way to put your brand in front of every guest, and in their photos. It works well for cafés, cloud kitchens and event caterers.</p>
<div class="note"><b>Tip:</b> Buy in bulk from a manufacturer to get consistent quality and a better price per pack than retail.</div>
"""),
    dict(slug="why-custom-printed-napkins-build-your-brand", date="2026-11-30", img="real/blog-branding.jpg",
         title="Why Custom-Printed Napkins Are Good for Your Brand",
         excerpt="Your logo on a napkin reaches every guest. Here is why businesses choose branded tissues, and how to get started.",
         body="""
<p>Most branding costs a lot and reaches people for a moment. A branded napkin sits in a guest's hand for the whole meal. That makes custom-printed tissues one of the simplest branding tools for hospitality and retail businesses.</p>
<h2>Who uses branded tissues?</h2>
<ul><li><b>Cafés and restaurants</b> that want a consistent look on every table</li>
<li><b>Hotels and salons</b> that want premium touches in rooms and reception areas</li>
<li><b>Event planners and caterers</b> who want napkins that match a theme or a couple's names</li>
<li><b>Corporate offices</b> that want branded facial tissue boxes for meeting rooms and reception</li></ul>
<h2>What can be customised?</h2>
<p>At Velvosoft you can choose the product, size, ply and print. You can also brand the packaging, such as tissue boxes.</p>
<h2>How to get started</h2>
<ol><li>Pick the product and size you need.</li>
<li>Send us your logo or artwork.</li>
<li>Approve the design we share with you.</li>
<li>We manufacture and deliver your order.</li></ol>
<div class="note">Send us your requirement on WhatsApp or by email from our <a href="../customization.html">Custom Branding</a> page and we will help you plan it.</div>
"""),
    dict(slug="tissue-ply-and-types-explained", date="2026-11-30", img="real/blog-types.jpg",
         title="Tissue Types Explained: Napkins, Facial Tissues, Rolls and Towels",
         excerpt="What is the difference between a napkin and a facial tissue, or a JRT and an HRT? A simple guide to tissue products.",
         body="""
<p>Tissue products look similar, but each is made for a different job. Knowing the difference helps you buy the right product and avoid waste.</p>
<h2>Table napkins</h2>
<p>Made to be absorbent and to hold together while wiping hands and mouths. They come in sizes such as 22×22, 27×27 and 30×30 cm, in single or double ply.</p>
<h2>Facial tissues</h2>
<p>Made to be extra soft and gentle on skin. They come in boxes for the home, office or car, and in soft refill packs.</p>
<h2>Toilet rolls</h2>
<p>Made to be soft and to break down easily. They come in different weights and ply for home and commercial use.</p>
<h2>Kitchen towels</h2>
<p>Thicker and more absorbent than napkins, so they can handle spills and cleaning.</p>
<h2>M-fold towels, JRTs and HRTs</h2>
<table><tr><th>Product</th><th>What it is</th><th>Where it is used</th></tr>
<tr><td>M-fold</td><td>Folded hand towels that dispense one at a time</td><td>Office and mall washrooms</td></tr>
<tr><td>JRT</td><td>Jumbo toilet roll with high capacity</td><td>High-traffic washrooms</td></tr>
<tr><td>HRT</td><td>Hand roll towel for roll dispensers</td><td>Commercial washrooms, hospitals</td></tr></table>
<h2>What does "ply" mean?</h2>
<p>Ply is the number of layers. Single ply is lighter and economical. Double ply is softer, stronger and more absorbent.</p>
<div class="note">Not sure what you need? <a href="../contact.html">Contact us</a> and our team will recommend the right products for your space.</div>
"""),
]


# ---------------------------------------------------------------- layout
NAV = [("index.html", "Home"), ("products.html", "Products"), ("customization.html", "Custom Branding"),
       ("about.html", "About"), ("gallery.html", "Gallery"), ("blog/index.html", "Blog"), ("contact.html", "Contact")]

# ---------------------------------------------------------------- languages
LANGS = [("en", "English", ""), ("kn", "ಕನ್ನಡ", "kn/"), ("hi", "हिन्दी", "hi/")]
TRANSLATED = ["index.html", "products.html", "customization.html", "about.html", "contact.html", "enquiry.html", "faq.html", "gallery.html"]
LANG = {"code": "en", "prefix": ""}          # set per build pass
EXTRA_FONTS = {"kn": "&family=Noto+Sans+Kannada:wght@400;500;600;700", "hi": "&family=Noto+Sans+Devanagari:wght@400;500;600;700"}
I18N = {}
MISSING = {}
# Strings used by assets/js/main.js; translated per language and injected as window.VS_T.
JS_STRINGS = ["Added", "to your enquiry list.", "View list →", "Your enquiry list is empty.",
              "Browse our products and tap “Add to enquiry” to build your list.", "Browse products", "Remove",
              "Size, ply, or other notes (optional)", "Decrease", "Increase", "Quantity",
              "Add at least one product, or describe what you need in the message box.", "Please enter your name.",
              "Please enter a valid phone number.", "Remove all products from your enquiry list?",
              "Please fill in your name and message.", "Switch to dark mode", "Switch to light mode", "Close", "Previous", "Next"]


def load_i18n():
    for code, _, _ in LANGS[1:]:
        f = ROOT / "i18n" / f"{code}.json"
        I18N[code] = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def tr(text):
    """Translate one string for the current language (English fallback)."""
    code = LANG["code"]
    if code == "en":
        return text
    key = text.strip()
    if not key or not re.search(r"[A-Za-z]", key):
        return text
    val = I18N.get(code, {}).get(key)
    if val is None and key.startswith("Quantity of "):
        name = I18N.get(code, {}).get(key[12:])
        q = I18N.get(code, {}).get("Quantity")
        if name and q:
            val = f"{q}: {name}"
    if val is None:
        MISSING.setdefault(code, set()).add(key)
        return text
    lead = text[:len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    return lead + val + trail


TRANSLATABLE_ATTRS = re.compile(r'\b(alt|placeholder|aria-label|title|data-caption)="([^"]*)"')
META_CONTENT = re.compile(r'(<meta (?:name="description"|property="og:title"|property="og:description") content=")([^"]*)(")')


def translate_html(html):
    """Swap visible text and accessible attributes; scripts and styles are left alone."""
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", html, flags=re.S)
    out = []
    for part in parts:
        if part.startswith("<script") or part.startswith("<style"):
            out.append(part)
            continue
        part = re.sub(r">([^<>]+)<", lambda m: ">" + tr(m.group(1)) + "<", part)
        part = TRANSLATABLE_ATTRS.sub(lambda m: f'{m.group(1)}="{tr(m.group(2))}"', part)
        part = META_CONTENT.sub(lambda m: m.group(1) + tr(m.group(2)) + m.group(3), part)
        out.append(part)
    html = "".join(out)
    # links to translated pages stay inside this language folder
    pages = "|".join(re.escape(p) for p in TRANSLATED)
    html = re.sub(r'href="\.\./(' + pages + r')', r'href="\1', html)
    return html


def lang_url(base, path, prefix):
    target = path if path in TRANSLATED else "index.html"
    return base + prefix + target


def head(title, desc, base, path, extra_ld=None):
    pre = LANG["prefix"]
    canonical = SITE_URL + pre + ("" if path == "index.html" else path)
    alternates = ""
    if path in TRANSLATED:
        alternates = "".join(f'<link rel="alternate" hreflang="{c}" href="{SITE_URL}{pf}{"" if path == "index.html" else path}">\n' for c, _, pf in LANGS)
        alternates += f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}{"" if path == "index.html" else path}">\n'
    fonts = EXTRA_FONTS.get(LANG["code"], "")
    ld = {
        "@context": "https://schema.org", "@type": "Organization", "name": "Velvosoft",
        "url": SITE_URL, "logo": SITE_URL + "assets/img/logo.jpg", "email": BRAND["email"],
        "telephone": "+" + BRAND["phones"][0][1],
        "address": {"@type": "PostalAddress", "streetAddress": BRAND["address"], "addressLocality": "Bengaluru",
                    "postalCode": "562157", "addressRegion": "Karnataka", "addressCountry": "IN"},
        "sameAs": [BRAND["youtube"], BRAND["instagram"]],
    }
    lds = [ld] + ([extra_ld] if extra_ld else [])
    ld_html = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + "</script>" for x in lds)
    return f"""<!doctype html>
<html lang="{LANG['code']}">
<head>
<meta charset="utf-8">
<script>(function(){{try{{var t=localStorage.getItem("vs-theme");if(t!=="light"&&t!=="dark"){{t=window.matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"}}document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}}})();</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{canonical}">
{alternates}<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}assets/img/real/hero.jpg">
<meta name="theme-color" content="#1d7cc4">
<meta name="color-scheme" content="light dark">
<link rel="icon" type="image/png" sizes="32x32" href="{base}assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="{base}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700{fonts}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{base}assets/css/style.css">
{ld_html}
</head>
"""


def header(base, path):
    links = []
    for href, label in NAV:
        active = ' class="active" aria-current="page"' if href == path or (href == "blog/index.html" and path.startswith("blog/")) else ""
        links.append(f'<a href="{base}{href}"{active}>{label}</a>')
    phone = BRAND["phones"][0]
    lbase = "" if LANG["code"] != "en" and path in TRANSLATED else base
    opts = "".join(f'<option value="{lang_url(base, path, pf)}"{" selected" if c == LANG["code"] else ""} lang="{c}">{name}</option>' for c, name, pf in LANGS)
    tools = f"""<div class="tools">
    <div class="lang"><label class="sr-only" for="lang-select">Language</label><select id="lang-select" data-lang-select aria-label="Choose language">{opts}</select></div>
    <button class="icon-btn" type="button" data-theme-toggle aria-label="Switch to dark mode"><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
  </div>"""
    return f"""<body data-base="{base}" data-lbase="{lbase}">
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="container">
  <span class="tb-hide">Tissue &amp; hygiene product manufacturer · Bengaluru, India</span>
  <span class="tb-links"><a href="tel:+{phone[1]}">{phone[0]}</a><a href="mailto:{BRAND['email']}">{BRAND['email']}</a></span>
</div></div>
<header class="site-header"><div class="container">
  <a class="brand" href="{base}index.html" aria-label="Velvosoft home"><img class="logo-light" src="{base}assets/img/logo.png" alt="Velvosoft – No more mess!" width="150" height="50"><img class="logo-dark" src="{base}assets/img/logo-dark.png" alt="Velvosoft – No more mess!" width="150" height="50"></a>
  <button class="nav-toggle" aria-label="Open menu" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span></button>
  <nav class="nav" id="site-nav" aria-label="Main">
    {''.join(links)}
    <a class="btn btn-primary btn-sm enquiry-link" href="{base}enquiry.html">Enquiry list <span class="badge" data-enquiry-count data-count="0">0</span></a>
  </nav>
  {tools}
</div></header>
<main id="main">
"""


def js_strings():
    if LANG["code"] == "en":
        return ""
    d = {k: I18N.get(LANG["code"], {}).get(k) for k in JS_STRINGS}
    for k, v in d.items():
        if v is None:
            MISSING.setdefault(LANG["code"], set()).add(k)
    d = {k: v for k, v in d.items() if v}
    return '<script>window.VS_T=' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + ';</script>\n'


def footer(base):
    p = BRAND["phones"]
    prod_links = "".join(f'<li><a href="{base}products.html#{c[0]}">{c[1]}</a></li>' for c in CATEGORIES)
    wa_links = "".join(f'<a href="https://wa.me/{n}" data-wa="{n}">Chat on {l}</a>' for l, n in p)
    return f"""</main>
<footer class="site-footer">
  <div class="container footer-grid">
    <div>
      <a class="footer-logo" href="{base}index.html"><img src="{base}assets/img/logo.jpg" alt="Velvosoft" width="132" height="44" loading="lazy"></a>
      <p>Bengaluru-based manufacturer of premium tissue products and hygiene cleaning solutions for homes, businesses and commercial spaces.</p>
      <div class="socials">
        <a href="{BRAND['youtube']}" target="_blank" rel="noopener" aria-label="Velvosoft on YouTube">{YT_SVG}</a>
        <a href="{BRAND['instagram']}" target="_blank" rel="noopener" aria-label="Velvosoft on Instagram">{IG_SVG}</a>
      </div>
    </div>
    <div><h4>Products</h4><ul>{prod_links}<li><a href="{base}customization.html">Custom Branding</a></li></ul></div>
    <div><h4>Company</h4><ul>
      <li><a href="{base}about.html">About Us</a></li><li><a href="{base}gallery.html">Gallery</a></li><li><a href="{base}blog/index.html">Blog</a></li>
      <li><a href="{base}faq.html">FAQs</a></li><li><a href="{base}contact.html">Contact</a></li>
      <li><a href="{base}enquiry.html">Enquiry List</a></li></ul></div>
    <div><h4>Get in touch</h4><ul>
      <li>{BRAND['address']}</li>
      <li><a href="tel:+{p[0][1]}">{p[0][0]}</a><br><a href="tel:+{p[1][1]}">{p[1][0]}</a></li>
      <li><a href="mailto:{BRAND['email']}">{BRAND['email']}</a></li></ul></div>
  </div>
  <div class="container footer-bottom">
    <span>© <span data-year>2026</span> Velvosoft. All rights reserved.</span>
    <span>No more mess!</span>
  </div>
</footer>
<div class="wa-float">
  <div class="wa-menu" id="wa-menu"><p>Chat with our sales team on WhatsApp</p>{wa_links}</div>
  <button class="wa-btn" aria-label="Chat on WhatsApp" aria-expanded="false" aria-controls="wa-menu">{WA_SVG}</button>
</div>
{js_strings()}<script src="{base}assets/js/main.js" defer></script>
</body>
</html>
"""


def page(path, title, desc, body, extra_ld=None):
    if LANG["code"] != "en" and path not in TRANSLATED:
        return None
    out_path = LANG["prefix"] + path
    base = "../" * out_path.count("/")
    html = head(title, desc, base, path, extra_ld) + header(base, path) + body.replace("{base}", base) + footer(base)
    if LANG["code"] != "en":
        html = translate_html(html)
        path = out_path
    out = ROOT / out_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return path


def page_hero(title, text, crumb):
    return f"""<section class="page-hero"><div class="container">
  <div class="crumbs"><a href="{{base}}index.html">Home</a> / {crumb}</div>
  <h1>{title}</h1><p class="lead">{text}</p>
</div></section>"""


def product_card(p):
    specs = "".join(f"<li><b>{k}</b><span>{v}</span></li>" for k, v in p["specs"])
    if p["img"]:
        img = "assets/img/" + p["img"]
        alt_img = f'<img class="alt" src="{{base}}assets/img/{p["img2"]}" alt="" loading="lazy">' if p.get("img2") else ""
        media = f"""<div class="product-img{' has-alt' if alt_img else ''}"><img src="{{base}}{img}" alt="{escape(p['name'])}" loading="lazy" width="1000" height="1000">{alt_img}</div>"""
    else:
        img = "assets/img/mascot-sm.webp"
        media = f"""<div class="product-img placeholder"><img src="{{base}}{img}" alt="" loading="lazy" width="278" height="320"><span>Ask us for product photos and samples</span></div>"""
    return f"""<article class="product reveal" id="{p['id']}" data-product data-cat="{p['cat']}">
  {media}
  <div class="product-body">
    <span class="product-cat">{CAT_NAME[p['cat']]}</span>
    <h3>{p['name']}</h3>
    <p>{p['desc']}</p>
    <ul class="specs">{specs}</ul>
    <div class="add-row">
      <div class="qty"><button type="button" data-step="-" aria-label="Decrease quantity">−</button><input type="number" min="1" value="1" aria-label="Quantity of {escape(p['name'])}"><button type="button" data-step="+" aria-label="Increase quantity">+</button></div>
      <button class="btn btn-primary btn-sm" type="button" data-add="{p['id']}" data-name="{escape(p['name'])}" data-unit="{p['unit']}" data-img="{img}">Add to enquiry</button>
    </div>
  </div>
</article>"""


def testimonials():
    cards = "".join(f"""<figure class="quote reveal"><div class="stars" aria-label="5 stars">★★★★★</div><p>{q}</p>
<figcaption class="who"><img src="{{base}}assets/img/{img}" alt="" width="52" height="52" loading="lazy"><span><b>{n}</b><small>{r}</small></span></figcaption></figure>"""
                    for q, n, r, img in TESTIMONIALS)
    return f"""<section class="section bg-mist"><div class="container">
<div class="section-head"><span class="eyebrow">Testimonials</span><h2>What our customers say</h2></div>
<div class="grid grid-2">{cards}</div></div></section>"""


def clients():
    logos = "".join(f'<img src="{{base}}assets/img/clients/client-{i}.png" alt="Velvosoft client logo" loading="lazy">' for i in range(1, 15))
    return f"""<section class="section tight"><div class="container">
<div class="section-head"><span class="eyebrow">Trusted by leading brands</span><h2>Brands across India choose Velvosoft</h2></div>
<div class="logos">{logos}</div></div></section>"""


def cta(title="Need tissues in bulk?", text="Tell us what you need. We reply with pricing and delivery details, usually within one working day."):
    return f"""<section class="section tight"><div class="container"><div class="cta reveal">
<img class="mascot mascot-cta" src="{{base}}assets/img/mascot-sm.webp" alt="" width="278" height="320" loading="lazy">
<div><h2>{title}</h2><p>{text}</p></div>
<div class="btn-row"><a class="btn btn-light" href="{{base}}products.html">Build your enquiry</a>
<a class="btn btn-whatsapp" href="https://wa.me/{BRAND['phones'][0][1]}" target="_blank" rel="noopener">{WA_SVG} WhatsApp us</a></div>
</div></div></section>"""


def steps(items):
    return '<div class="steps">' + "".join(f'<div class="step reveal"><h3>{t}</h3><p>{d}</p></div>' for t, d in items) + "</div>"


def industries():
    chips = "".join(f'<span class="chip"><span aria-hidden="true">{e}</span>{n}</span>' for e, n in INDUSTRIES)
    return f"""<section class="section bg-sand"><div class="container">
<div class="section-head"><span class="eyebrow">Industries we serve</span><h2>Tissue solutions for every space</h2>
<p class="lead">From a small café to a large hospital, we supply the right products in the right quantities.</p></div>
<div class="chips">{chips}</div></div></section>"""



HOMECARE_IDS = ["scrubex", "shinex", "sanitex", "proex", "mopex"]


def homecare_section():
    rows = []
    for pid in HOMECARE_IDS:
        p = next(x for x in PRODUCTS if x["id"] == pid)
        kind = dict(p["specs"])["Type"]
        rows.append(f"""<a class="hc-item" href="{{base}}products.html#{pid}"><img src="{{base}}assets/img/{p['img']}" alt="" loading="lazy" width="64" height="64">
<span><b>{p['name'].split(' ')[0]}</b><small>{kind}</small></span></a>""")
    return f"""<section class="section bg-navy homecare"><div class="container split">
  <div class="hc-media reveal"><img src="{{base}}assets/img/real/homecare-hero.jpg" alt="Velvosoft Home Care range: Mopex, Proex, Scrubex, Shinex and Sanitex" loading="lazy"></div>
  <div>
    <span class="eyebrow" style="color:var(--sky)">New · Velvosoft Home Care</span>
    <h2>Powerful cleaning for every corner of your home</h2>
    <p>Our Home Care range brings the same Velvosoft quality to cleaning liquids, from the kitchen sink to the bathroom floor.</p>
    <div class="hc-list">{''.join(rows)}</div>
    <div class="btn-row"><a class="btn btn-light" href="{{base}}products.html#hygiene">Shop Home Care</a></div>
  </div>
</div></section>"""


def stores_section():
    return """<section class="section"><div class="container">
  <div class="section-head"><span class="eyebrow">On store shelves</span><h2>Find Velvosoft in stores</h2>
  <p class="lead">Velvosoft tissues are stocked in supermarkets and convenience stores. Ask for us at your nearest store, or order directly for doorstep delivery.</p></div>
  <div class="stores">
    <figure class="store-video reveal"><video autoplay muted loop playsinline preload="metadata" poster="{base}assets/video/shelf-stocking.jpg" aria-label="Velvosoft products being stocked on a supermarket shelf">
      <source src="{base}assets/video/shelf-stocking.mp4" type="video/mp4"></video></figure>
    <img class="reveal" src="{base}assets/img/real/shelf-4.jpg" alt="Velvosoft tissue packs on a supermarket shelf" loading="lazy">
    <img class="reveal" src="{base}assets/img/real/shelf-2.jpg" alt="Velvosoft products in a store aisle" loading="lazy">
    <img class="reveal" src="{base}assets/img/real/shelf-1.jpg" alt="Tissue aisle stocking Velvosoft" loading="lazy">
  </div>
  <p class="center" style="margin-top:32px"><a class="btn btn-outline" href="{base}gallery.html">See our gallery</a></p>
</div></section>"""


GALLERY = [
    ("Tissues", [("real/facial-front.jpg", "Velvosoft soft face tissues, 2 ply, 100 pulls"), ("real/facial-stack.jpg", "Facial tissue boxes"),
                 ("real/facial-box-table.jpg", "Facial tissue box"),
                 ("real/facial-boxes-table.jpg", "Facial tissue box, front"), ("real/napkins.jpg", "Soft napkins, 30 × 30 cm"),
                 ("real/napkins-2.jpg", "Soft napkins pack"), ("real/toilet-2.jpg", "Velvosoft toilet roll"), ("real/toilet.jpg", "Toilet roll packs"),
                 ("real/kitchen-2.jpg", "Velvosoft kitchen towel"), ("real/kitchen.jpg", "Kitchen towel roll"),
                 ("real/toilet-rolls-stack.jpg", "Toilet rolls in bulk"), ("real/kitchen-towel-stack.jpg", "Kitchen towels stacked")]),
    ("Home Care", [("real/homecare-lineup.jpg", "Velvosoft Home Care range"), ("real/scrubex.jpg", "Scrubex dishwash liquid"),
                   ("real/shinex.jpg", "Shinex glass cleaner"), ("real/sanitex.jpg", "Sanitex toilet cleaner"),
                   ("real/proex.jpg", "Proex bathroom cleaner"), ("real/mopex.jpg", "Mopex floor cleaner"),
                   ("real/mopex-blue.jpg", "Mopex floor cleaner, blue"), ("real/homecare-lineup-photo.jpg", "Velvosoft cleaning liquids")]),
    ("In stores", [("real/shelf-4.jpg", "Velvosoft on a supermarket shelf"), ("real/shelf-1.jpg", "Tissue aisle"),
                   ("real/shelf-2.jpg", "Store aisle with Velvosoft"), ("real/shelf-3.jpg", "Velvosoft in a store")]),
]
VIDEOS = [("shelf-stocking", "Stocking Velvosoft on store shelves"), ("shelf-stocking-2", "Velvosoft in the tissue aisle"),
          ("mascot-stall", "Meet the Velvosoft bear at our stall"), ("event-stall", "Velvosoft stall at a community event")]


def build_gallery():
    parts = []
    for title, items in GALLERY:
        tiles = "".join(f'<a class="g-item reveal" href="{{base}}assets/img/{src}" data-lightbox data-caption="{escape(cap)}"><img src="{{base}}assets/img/{src}" alt="{escape(cap)}" loading="lazy"></a>' for src, cap in items)
        parts.append(f'<h2 class="g-title">{title}</h2><div class="gallery">{tiles}</div>')
    vids = "".join(f"""<figure class="g-video reveal"><video controls muted playsinline preload="none" poster="{{base}}assets/video/{v}.jpg"><source src="{{base}}assets/video/{v}.mp4" type="video/mp4"></video><figcaption>{cap}</figcaption></figure>""" for v, cap in VIDEOS)
    body = page_hero("Gallery", "Our tissues, Home Care range, store shelves and events, as they really look.", "Gallery") + f"""
<section class="section"><div class="container">{''.join(parts)}
<h2 class="g-title">Videos</h2><div class="videos">{vids}</div>
</div></section>
{cta()}
"""
    return page("gallery.html", "Gallery – Velvosoft Tissues & Home Care Products",
                "Photos and videos of Velvosoft facial tissues, napkins, toilet rolls, kitchen towels and Home Care cleaning liquids.", body)


# ---------------------------------------------------------------- pages
def build_home():
    cats = "".join(f"""<a class="cat reveal" href="{{base}}products.html#{c}"><img src="{{base}}assets/img/{CAT_IMG[c]}" alt="" loading="lazy">
<div class="cat-body"><h3>{n}</h3><span>{d}</span></div></a>""" for c, n, d in CATEGORIES)
    featured = "".join(product_card(p) for p in PRODUCTS if p.get("featured"))
    posts = "".join(post_card(p, "blog/") for p in POSTS)
    body = f"""
<section class="hero"><div class="container">
  <div>
    <span class="tagline">No more mess!</span>
    <h1>Premium tissue products, made in Bengaluru</h1>
    <p class="lead">Velvosoft manufactures soft, durable and eco-conscious napkins, facial tissues, rolls and Home Care cleaning liquids for homes, businesses and commercial spaces.</p>
    <div class="btn-row"><a class="btn btn-primary" href="{{base}}products.html">Explore products</a><a class="btn btn-outline" href="{{base}}enquiry.html">Get a bulk quote</a></div>
    <ul class="hero-points"><li>Single &amp; double ply</li><li>Custom printing</li><li>Bulk supply</li></ul>
  </div>
  <div class="hero-visual">
    <img class="hero-img" src="{{base}}assets/img/real/hero.jpg" alt="Velvosoft facial tissue boxes, kitchen towel, soft napkins and toilet roll" width="1100" height="1000">
    <img class="mascot mascot-hero" src="{{base}}assets/img/mascot.webp" alt="Velvosoft bear mascot holding a tissue box" width="556" height="640">
  </div>
</div></section>

<section class="section tight"><div class="container strip">
  <div class="strip-item"><div class="icon">{icon('shield')}</div><div><h3>Quality assured</h3><p>Premium materials and checks on every batch</p></div></div>
  <div class="strip-item"><div class="icon">{icon('brush')}</div><div><h3>Fully customisable</h3><p>Your logo, size, ply and packaging</p></div></div>
  <div class="strip-item"><div class="icon">{icon('truck')}</div><div><h3>Bulk solutions</h3><p>Cost-effective supply for businesses</p></div></div>
  <div class="strip-item"><div class="icon">{icon('leaf')}</div><div><h3>Eco-conscious</h3><p>Responsibly sourced, less waste</p></div></div>
</div></section>

<section class="section bg-mist"><div class="container">
  <div class="section-head"><span class="eyebrow">Our range</span><h2>Products for every need</h2><p class="lead">Explore our core product categories. All products are available for bulk and custom orders.</p></div>
  <div class="grid grid-4">{cats}</div>
</div></section>

<section class="section"><div class="container">
  <div class="section-head"><span class="eyebrow">Popular products</span><h2>Bestsellers</h2><p class="lead">Add products to your enquiry list, then send it to us on WhatsApp or by email.</p></div>
  <div class="grid grid-3">{featured}</div>
  <p class="center" style="margin-top:36px"><a class="btn btn-outline" href="{{base}}products.html">View all products</a></p>
</div></section>

{homecare_section()}

<section class="section bg-sand"><div class="container split">
  <img src="{{base}}assets/img/real/facial-stack.jpg" alt="Velvosoft branded facial tissue boxes" loading="lazy">
  <div>
    <span class="eyebrow">Custom branding</span>
    <h2>Your brand on every napkin</h2>
    <p class="lead">Customise tissues in a few simple steps, whether you run a small café, a luxury salon or an event business.</p>
    <ul class="checklist"><li>Print your logo, brand name or design</li><li>Choose size: 22×22, 27×27 or 30×30 cm</li><li>Single or double ply</li><li>Branded boxes and packaging</li></ul>
    <a class="btn btn-primary" href="{{base}}customization.html">How custom branding works</a>
  </div>
</div></section>

<section class="section"><div class="container">
  <div class="section-head"><span class="eyebrow">Why Velvosoft</span><h2>What sets us apart</h2></div>
  <div class="grid grid-3">
    <div class="card reveal"><div class="icon">{icon('sparkle')}</div><h3>Personalisation</h3><p>Personalised packaging and fragrance options that reflect your style and brand.</p></div>
    <div class="card reveal"><div class="icon">{icon('shield')}</div><h3>Quality assurance</h3><p>Premium-quality materials for comfort, cleanliness and durability with every product.</p></div>
    <div class="card reveal"><div class="icon">{icon('box')}</div><h3>Bulk solutions</h3><p>Smart bulk options for businesses, with convenience and value and no compromise on quality.</p></div>
    <div class="card reveal"><div class="icon">{icon('factory')}</div><h3>Direct from the manufacturer</h3><p>We make our own products in Bengaluru, so you get consistent quality and fair prices.</p></div>
    <div class="card reveal"><div class="icon">{icon('users')}</div><h3>Direct communication</h3><p>Talk to our team directly. We stay responsive and deliver what we promise.</p></div>
    <div class="card reveal"><div class="icon">{icon('leaf')}</div><h3>Care for the planet</h3><p>Responsibly sourced materials and eco-conscious manufacturing that minimises waste.</p></div>
  </div>
</div></section>

<section class="section bg-mist"><div class="container">
  <div class="section-head"><span class="eyebrow">Our process</span><h2>How we make premium tissue</h2></div>
  {steps([("Sourcing materials", "We carefully select quality, responsibly sourced materials."),
          ("Crafting products", "Each tissue is made with precision for softness and hygiene."),
          ("Quality testing", "Quality checks make sure every product meets our standards."),
          ("Packing &amp; delivery", "Products are packed in plain or branded packaging and delivered to you.")])}
</div></section>

{stores_section()}
{industries()}
{clients()}
{testimonials()}

<section class="section"><div class="container split">
  <div>
    <span class="eyebrow">We care</span><h2>Environmental sustainability</h2>
    <p>At Velvosoft, we believe in care beyond comfort. Our tissues are made from responsibly sourced materials, with eco-conscious manufacturing that minimises waste.</p>
    <p><b>Less plastic. Less waste. More responsibility.</b> Because clean hands shouldn't come at the planet's cost.</p>
    <a class="btn btn-outline" href="{{base}}about.html">About Velvosoft</a>
  </div>
  <img src="{{base}}assets/img/real/eco-napkins.jpg" alt="Velvosoft biodegradable soft napkins" loading="lazy">
</div></section>

<section class="section bg-sand"><div class="container">
  <div class="section-head"><span class="eyebrow">From our blog</span><h2>Tips &amp; guides</h2></div>
  <div class="grid grid-3">{posts}</div>
</div></section>
{cta()}
"""
    return page("index.html", "Velvosoft | Premium Tissue & Hygiene Product Manufacturer in Bengaluru",
                "Velvosoft manufactures napkins, facial tissues, toilet rolls, kitchen towels and hygiene solutions in Bengaluru. Bulk supply and custom printed tissues for businesses.", body)


def build_products():
    filters = '<button class="filter active" type="button" data-filter="all" aria-pressed="true">All products</button>' + "".join(
        f'<button class="filter" type="button" data-filter="{c}" aria-pressed="false">{n}</button>' for c, n, _ in CATEGORIES)
    cards = "".join(product_card(p) for p in PRODUCTS)
    body = page_hero("Our products", "Napkins, facial tissues, rolls, towels and Home Care cleaning liquids. Choose quantities, add products to your enquiry list, and send it to us for a quote.", "Products") + f"""
<section class="section"><div class="container">
  <div class="filters" role="group" aria-label="Filter products">{filters}</div>
  <div class="grid grid-3">{cards}</div>
  <div class="note" style="margin-top:40px"><b>All products are customisable:</b> sheet count, weight, size, ply, branding and packaging. More tissue products are available on request. <a href="{{base}}contact.html">Contact us</a> to learn more.</div>
</div></section>
{cta("Ready to order?", "Review your enquiry list and send it to us on WhatsApp or by email in one tap.")}
"""
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "Product", "name": p["name"], "description": p["desc"],
                                                         "image": SITE_URL + "assets/img/" + (p["img"] or "mascot.webp"), "brand": {"@type": "Brand", "name": "Velvosoft"}}}
        for i, p in enumerate(PRODUCTS)]}
    return page("products.html", "Products | Napkins, Facial Tissues, Rolls & Hygiene Solutions – Velvosoft",
                "Browse Velvosoft tissue products: table and party napkins, cube napkins, facial tissues, toilet rolls, kitchen towels, M-fold, JRT/HRT and hygiene solutions.", body, ld)


def build_custom():
    body = page_hero("Custom branding", "Building your brand has never been easier. We help cafés, restaurants, hotels, salons, event planners and companies create custom tissues that leave a lasting impression.", "Custom Branding") + f"""
<section class="section"><div class="container split">
  <img src="{{base}}assets/img/real/facial-box-table.jpg" alt="Velvosoft branded facial tissue box" loading="lazy">
  <div>
    <span class="eyebrow">What you can customise</span><h2>Tissues made your way</h2>
    <ul class="checklist">
      <li><b>Print:</b> your logo, brand name or design</li>
      <li><b>Size:</b> 22×22, 27×27, 30×30 cm or a custom size</li>
      <li><b>Ply:</b> single or double</li>
      <li><b>Packaging:</b> branded tissue boxes and packs</li>
      <li><b>Fragrance:</b> options for selected products</li>
      <li><b>Pulls and weight:</b> chosen to suit your needs</li>
    </ul>
    <a class="btn btn-primary" href="#start">Start your custom order</a>
  </div>
</div></section>
<section class="section bg-mist"><div class="container">
  <div class="section-head"><span class="eyebrow">How it works</span><h2>Four simple steps</h2></div>
  {steps([("Choose your product", "Pick napkins, facial tissue boxes or another product, with size and ply."),
          ("Share your artwork", "Send your logo or design on WhatsApp or by email."),
          ("Approve the design", "We share the design with you for approval before production."),
          ("We make &amp; deliver", "Your branded tissues are manufactured and delivered to you.")])}
</div></section>
{industries()}
<section class="section" id="start"><div class="container">
  <div class="section-head"><span class="eyebrow">Get started</span><h2>Tell us about your custom order</h2>
  <p class="lead">Add the products you want branded to your enquiry list and choose "Yes" for custom branding, or message us directly.</p></div>
  <div class="btn-row" style="justify-content:center">
    <a class="btn btn-primary" href="{{base}}products.html#napkins">Choose products</a>
    <a class="btn btn-whatsapp" href="https://wa.me/{BRAND['phones'][0][1]}?text=Hello%20Velvosoft%2C%20I%20am%20interested%20in%20custom%20printed%20tissues." target="_blank" rel="noopener">{WA_SVG} WhatsApp {BRAND['phones'][0][0]}</a>
    <a class="btn btn-whatsapp" href="https://wa.me/{BRAND['phones'][1][1]}?text=Hello%20Velvosoft%2C%20I%20am%20interested%20in%20custom%20printed%20tissues." target="_blank" rel="noopener">{WA_SVG} WhatsApp {BRAND['phones'][1][0]}</a>
  </div>
</div></section>
"""
    return page("customization.html", "Custom Printed Napkins & Branded Tissues – Velvosoft",
                "Get napkins and tissue boxes printed with your logo. Choose size, ply and packaging. Custom branded tissues for cafés, hotels, salons, events and offices.", body)


def build_about():
    body = page_hero("About Velvosoft", "A Bengaluru-based manufacturer of tissue products and hygiene cleaning solutions for cleaner, healthier everyday spaces.", "About") + f"""
<section class="section"><div class="container split">
  <div>
    <span class="eyebrow">Who we are</span><h2>Elevating everyday hygiene with premium softness</h2>
    <p>Velvosoft is a Bengaluru-based hygiene product manufacturer focused on creating tissue products and hygiene cleaning solutions that support cleaner, healthier everyday spaces. Our approach is rooted in quality, consistency and responsible manufacturing.</p>
    <p>From comfort-focused tissue products to effective cleaning solutions, we design our range to deliver reliable performance for homes, businesses and commercial environments.</p>
    <p><b>At Velvosoft, we believe hygiene is not just a product. It is a responsibility we take seriously.</b></p>
  </div>
  <img src="{{base}}assets/img/real/facial-boxes-table.jpg" alt="Velvosoft facial tissue box" loading="lazy">
</div></section>
<section class="section bg-mist"><div class="container">
  <div class="section-head"><span class="eyebrow">Our values</span><h2>What we stand for</h2></div>
  <div class="grid grid-4">
    <div class="card reveal"><div class="icon">{icon('shield')}</div><h3>Quality</h3><p>Premium materials and consistent checks on every product.</p></div>
    <div class="card reveal"><div class="icon">{icon('users')}</div><h3>Trust</h3><p>Our team cares about quality, deadlines and doing the right thing.</p></div>
    <div class="card reveal"><div class="icon">{icon('brush')}</div><h3>Customisation</h3><p>Products shaped around your brand and your needs.</p></div>
    <div class="card reveal"><div class="icon">{icon('leaf')}</div><h3>Responsibility</h3><p>Eco-conscious manufacturing with less plastic and less waste.</p></div>
  </div>
</div></section>
<section class="section"><div class="container split">
  <img src="{{base}}assets/img/real/shelf-1.jpg" alt="Velvosoft products on a supermarket shelf" loading="lazy">
  <div>
    <span class="eyebrow">Built on trust</span><h2>A partner you can rely on</h2>
    <p>Velvosoft is powered by people who care about quality, deadlines and doing the right thing. Our clients stay with us because we stay responsive and deliver what we promise.</p>
    <ul class="checklist"><li>Direct communication with our team</li><li>Consistent quality, order after order</li><li>Flexible bulk and custom orders</li></ul>
    <a class="btn btn-primary" href="{{base}}contact.html">Talk to us</a>
  </div>
</div></section>
<section class="section bg-sand"><div class="container">
  <div class="section-head"><span class="eyebrow">Our process</span><h2>From raw material to your shelf</h2></div>
  {steps([("Sourcing materials", "We carefully select quality, responsibly sourced materials."),
          ("Crafting products", "Each tissue is made with precision for softness and hygiene."),
          ("Quality testing", "Quality checks make sure every product meets our standards."),
          ("Packing &amp; delivery", "Products are packed in plain or branded packaging and delivered to you.")])}
</div></section>
<section class="section bg-mist"><div class="container split">
  <div class="mascot-feature reveal"><img src="{{base}}assets/img/mascot.webp" alt="The Velvosoft blue bear mascot" width="556" height="640" loading="lazy"></div>
  <div>
    <span class="eyebrow">Meet our mascot</span><h2>Say hello to the Velvosoft bear</h2>
    <p>Our friendly blue bear is on every Velvosoft pack, from facial tissue boxes to napkins, toilet rolls and kitchen towels. Soft, gentle and always ready with a tissue, the bear stands for what we make.</p>
    <p>Spot the bear on store shelves, or come and meet it in person at our stalls and community events.</p>
    <a class="btn btn-primary" href="{{base}}gallery.html">See the bear at our events</a>
  </div>
</div></section>
{clients()}
{testimonials()}
{cta()}
"""
    return page("about.html", "About Us – Velvosoft Tissue & Hygiene Products, Bengaluru",
                "Velvosoft is a Bengaluru-based manufacturer of tissue products and hygiene cleaning solutions, focused on quality, consistency and responsible manufacturing.", body)


def build_contact():
    p = BRAND["phones"]
    map_src = "https://www.google.com/maps?q=" + BRAND["map_query"].replace(" ", "+").replace(",", "%2C") + "&output=embed"
    body = page_hero("Contact us", "Questions, quotes or custom orders: get in touch and our team will get back to you.", "Contact") + f"""
<section class="section"><div class="container split" style="align-items:start">
  <div>
    <h2>Get in touch</h2>
    <ul class="contact-list">
      <li><div class="icon">{icon('pin')}</div><div><b>Address</b>{BRAND['address']}</div></li>
      <li><div class="icon">{icon('phone')}</div><div><b>Phone</b><a href="tel:+{p[0][1]}">{p[0][0]}</a><br><a href="tel:+{p[1][1]}">{p[1][0]}</a></div></li>
      <li><div class="icon">{icon('mail')}</div><div><b>Email</b><a href="mailto:{BRAND['email']}">{BRAND['email']}</a></div></li>
    </ul>
    <h3 style="margin-top:32px">Chat on WhatsApp</h3>
    <div class="btn-row">
      <a class="btn btn-whatsapp" href="https://wa.me/{p[0][1]}" target="_blank" rel="noopener">{WA_SVG} {p[0][0]}</a>
      <a class="btn btn-whatsapp" href="https://wa.me/{p[1][1]}" target="_blank" rel="noopener">{WA_SVG} {p[1][0]}</a>
    </div>
    <h3 style="margin-top:32px">Follow us</h3>
    <div class="btn-row">
      <a class="btn btn-outline btn-sm" href="{BRAND['youtube']}" target="_blank" rel="noopener">YouTube</a>
      <a class="btn btn-outline btn-sm" href="{BRAND['instagram']}" target="_blank" rel="noopener">Instagram</a>
    </div>
  </div>
  <div class="card" style="padding:32px">
    <h2 style="font-size:1.5rem">Send us a message</h2>
    <p class="form-note">Tapping "Send via Gmail" opens the Gmail app with your message ready to send to {BRAND['email']}.</p>
    <form class="form" id="contact-form" novalidate>
      <div class="row"><div><label for="c-name">Name <span class="req">*</span></label><input id="c-name" name="name" autocomplete="name" required></div>
      <div><label for="c-company">Company</label><input id="c-company" name="company" autocomplete="organization"></div></div>
      <div class="row"><div><label for="c-phone">Phone</label><input id="c-phone" name="phone" type="tel" autocomplete="tel"></div>
      <div><label for="c-email">Email</label><input id="c-email" name="email" type="email" autocomplete="email"></div></div>
      <div><label for="c-topic">Topic</label><select id="c-topic" name="topic">
        <option>General enquiry</option><option>Bulk order quote</option><option>Custom branding</option><option>Distributor / dealer enquiry</option><option>Other</option></select></div>
      <div><label for="c-msg">Message <span class="req">*</span></label><textarea id="c-msg" name="message" required></textarea></div>
      <p class="error-msg" id="contact-error" role="alert"></p>
      <button class="btn btn-gmail btn-block" type="submit">{GMAIL_SVG} Send via Gmail</button>
    </form>
  </div>
</div></section>
<section class="section tight bg-mist"><div class="container">
  <iframe class="map" title="Velvosoft location map" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="{map_src}"></iframe>
</div></section>
"""
    return page("contact.html", "Contact Velvosoft – Tissue Manufacturer in Bengaluru",
                "Contact Velvosoft for tissue products, bulk quotes and custom branding. Call +91 91872 03048 or +91 76193 47362, or email sales@velvosoft.biz.", body)


def build_enquiry():
    p = BRAND["phones"]
    body = page_hero("Your enquiry list", "Review your products and quantities, add your details, then send the list to us on WhatsApp or Gmail. Your message is prepared for you.", "Enquiry list") + f"""
<section class="section"><div class="container enq-layout">
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
      <h2 style="font-size:1.4rem;margin:0">Selected products</h2>
      <div class="btn-row"><a class="btn btn-outline btn-sm" href="{{base}}products.html">+ Add more products</a><button class="btn btn-sm remove" id="clear-list" type="button">Clear list</button></div>
    </div>
    <div id="enquiry-list" aria-live="polite"></div>
  </div>
  <div class="sticky"><form class="send-box form" id="enquiry-form" novalidate>
    <h3>Your details</h3>
    <div><label for="e-name">Name <span class="req">*</span></label><input id="e-name" name="name" autocomplete="name" required></div>
    <div><label for="e-company">Company / business</label><input id="e-company" name="company" autocomplete="organization"></div>
    <div class="row"><div><label for="e-phone">Phone <span class="req">*</span></label><input id="e-phone" name="phone" type="tel" autocomplete="tel" required></div>
    <div><label for="e-email">Email</label><input id="e-email" name="email" type="email" autocomplete="email"></div></div>
    <div class="row"><div><label for="e-city">Delivery city</label><input id="e-city" name="city" autocomplete="address-level2"></div>
    <div><label for="e-custom">Custom branding?</label><select id="e-custom" name="custom"><option value="">Not needed</option><option>Yes – logo print</option><option>Yes – branded packaging</option><option>Not sure yet</option></select></div></div>
    <div><label for="e-msg">Anything else?</label><textarea id="e-msg" name="message" style="min-height:90px" placeholder="Delivery timeline, frequency of orders, special requirements…"></textarea></div>
    <p class="error-msg" id="enquiry-error" role="alert"></p>
    <div>
      <button class="btn btn-whatsapp btn-block" type="button" data-send-wa="{p[0][1]}">{WA_SVG} Send on WhatsApp ({p[0][0]})</button>
      <button class="btn btn-whatsapp btn-block" type="button" data-send-wa="{p[1][1]}">{WA_SVG} Send on WhatsApp ({p[1][0]})</button>
      <button class="btn btn-gmail btn-block" type="button" data-send-gmail>{GMAIL_SVG} Send via Gmail</button>
    </div>
    <p class="form-note">Your list is saved only in this browser. Nothing is sent until you tap a button above, and you can review the message before sending.</p>
  </form></div>
</div></section>
"""
    return page("enquiry.html", "Enquiry List – Request a Quote | Velvosoft",
                "Send your tissue product enquiry to Velvosoft on WhatsApp or by email.", body)


def build_faq():
    items = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQS)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]}
    body = page_hero("Frequently asked questions", "Answers to common questions about our products, custom branding and ordering.", "FAQs") + f"""
<section class="section"><div class="container article">{items}
<p style="margin-top:28px">Have another question? <a href="{{base}}contact.html">Contact us</a>.</p></div></section>
{cta()}
"""
    return page("faq.html", "FAQs – Velvosoft Tissue Products", "Common questions about Velvosoft tissue products, bulk orders and custom printed napkins.", body, ld)


def post_card(p, prefix):
    return f"""<a class="post-card reveal" href="{{base}}{prefix}{p['slug']}.html"><img src="{{base}}assets/img/{p['img']}" alt="" loading="lazy">
<div class="pc-body"><div class="meta">{fmt_date(p['date'])}</div><h3>{p['title']}</h3><p>{p['excerpt']}</p></div></a>"""


def fmt_date(d):
    import datetime
    return datetime.date.fromisoformat(d).strftime("%-d %B %Y")


def build_blog():
    paths = []
    cards = "".join(post_card(p, "blog/") for p in POSTS)
    body = page_hero("Blog", "Guides and tips on tissue products, hygiene and branding for businesses.", "Blog") + f"""
<section class="section"><div class="container"><div class="grid grid-3">{cards}</div></div></section>
{cta()}
"""
    paths.append(page("blog/index.html", "Blog – Tissue & Hygiene Tips | Velvosoft", "Guides on choosing tissue products, custom printed napkins and hygiene for businesses.", body))
    for p in POSTS:
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "datePublished": p["date"],
              "image": SITE_URL + "assets/img/" + p["img"], "author": {"@type": "Organization", "name": "Velvosoft"},
              "publisher": {"@type": "Organization", "name": "Velvosoft"}}
        body = f"""<section class="page-hero"><div class="container article">
  <div class="crumbs"><a href="{{base}}index.html">Home</a> / <a href="{{base}}blog/index.html">Blog</a></div>
  <h1 style="font-size:clamp(1.8rem,3.6vw,2.6rem)">{p['title']}</h1><div class="meta">{fmt_date(p['date'])} · Velvosoft</div>
</div></section>
<section class="section"><article class="container article">
  <img class="cover" src="{{base}}assets/img/{p['img']}" alt="">
  {p['body']}
  <p style="margin-top:32px"><a href="{{base}}blog/index.html">← Back to all articles</a></p>
</article></section>
{cta()}
"""
        paths.append(page(f"blog/{p['slug']}.html", p["title"] + " | Velvosoft Blog", p["excerpt"], body, ld))
    return paths


def build_404():
    body = f"""<section class="section"><div class="container center">
<img class="mascot" src="/assets/img/mascot-sm.webp" alt="" width="278" height="320" style="margin:0 auto 20px;width:200px">
<h1>Page not found</h1><p class="lead">The page you are looking for does not exist or has moved.</p>
<div class="btn-row" style="justify-content:center"><a class="btn btn-primary" href="/index.html">Go to home</a><a class="btn btn-outline" href="/products.html">View products</a></div>
</div></section>"""
    # 404 is served from any path, so it uses absolute links.
    html = head("Page not found – Velvosoft", "Page not found.", "/", "404.html") + header("/", "404.html") + body + footer("/")
    (ROOT / "404.html").write_text(html, encoding="utf-8")
    return "404.html"


def build_pages():
    paths = [build_home(), build_products(), build_custom(), build_about(), build_contact(), build_enquiry(), build_faq(), build_gallery()]
    if LANG["code"] == "en":
        paths += build_blog()
        build_404()
    return [p for p in paths if p]


def main():
    load_i18n()
    paths = []
    for code, _, prefix in LANGS:
        LANG.update(code=code, prefix=prefix)
        paths += build_pages()
    LANG.update(code="en", prefix="")
    for code, keys in MISSING.items():
        print(f"[{code}] {len(keys)} strings missing a translation (English shown)")
        (ROOT / "i18n").mkdir(exist_ok=True)
        (ROOT / "i18n" / f"missing-{code}.txt").write_text("\n".join(sorted(keys)) + "\n", encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE_URL}{'' if p == 'index.html' else p}</loc></url>" for p in paths if p != "enquiry.html")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print("Built", len(paths) + 1, "pages")


if __name__ == "__main__":
    main()
