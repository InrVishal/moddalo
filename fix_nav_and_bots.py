import glob
import re

html_files = glob.glob('*.html')

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # ── 1. Remove AI PT Clinic nav link (all variants) ──────────────────────────
    content = re.sub(
        r'\s*<a[^>]*href=["\']vision\.html["\'][^>]*>.*?</a>',
        '',
        content,
        flags=re.DOTALL
    )
    # Also remove active variant
    content = re.sub(
        r'\s*<a[^>]*class=["\'][^"\']*active[^"\']*["\'][^>]*href=["\']vision\.html["\'][^>]*>.*?</a>',
        '',
        content,
        flags=re.DOTALL
    )

    # ── 2. Remove Mental Health nav link ────────────────────────────────────────
    content = re.sub(
        r'\s*<a[^>]*href=["\']mental\.html["\'][^>]*>.*?</a>',
        '',
        content,
        flags=re.DOTALL
    )
    content = re.sub(
        r'\s*<a[^>]*class=["\'][^"\']*["\'][^>]*href=["\']mental\.html["\'][^>]*>.*?</a>',
        '',
        content,
        flags=re.DOTALL
    )

    # ── 3. Remove duplicate old-style DIET CHATBOT screen (s-diet) ─────────────
    # This is the s-diet screen that contains the Nutri bot + meal plan.
    # The NEW proper one is s-diet-ai. We keep s-diet-ai and remove s-diet.
    content = re.sub(
        r'\s*<!-- ═══ DIET CHATBOT ═══ -->\s*<div class="screen" id="s-diet">.*?</div>\s*\n\s*\n',
        '\n',
        content,
        flags=re.DOTALL
    )

    if content != original:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Cleaned nav items: {file}")
    else:
        print(f"No nav change: {file}")

# ── 4. Fix diet.html to open s-diet-ai on load (not s-dashboard) ────────────
with open('diet.html', 'r', encoding='utf-8') as f:
    diet = f.read()

# Make the dashboard NOT active, make s-diet-ai active instead
diet = diet.replace(
    '<div class="screen active" id="s-dashboard">',
    '<div class="screen" id="s-dashboard">'
)
diet = diet.replace(
    '<div class="screen" id="s-diet-ai">',
    '<div class="screen active" id="s-diet-ai">'
)

# Remove duplicate go() listeners if both exist
diet = re.sub(
    r"document\.addEventListener\('DOMContentLoaded',\s*\(\)\s*=>\s*\{[^}]*go\('diet-ai'\)[^}]*\}\s*\);",
    '',
    diet
)
# keep only one window.addEventListener
diet = re.sub(
    r"window\.addEventListener\('load',\s*\(\)\s*=>\s*\{[^}]*go\('diet-ai'\)[^}]*\}\s*\);",
    '',
    diet,
    count=0  # remove all
)
# Add single clean one after renderMeds
if "go('diet-ai')" not in diet:
    diet = diet.replace(
        '    renderMeds();\n',
        "    renderMeds();\n    window.addEventListener('load', () => { if(typeof go === 'function') go('diet-ai'); });\n",
        1
    )

with open('diet.html', 'w', encoding='utf-8') as f:
    f.write(diet)
print("Fixed diet.html → opens diet-ai")

# ── 5. Fix therapy.html to open s-therapy-ai on load ────────────────────────
with open('therapy.html', 'r', encoding='utf-8') as f:
    therapy = f.read()

therapy = therapy.replace(
    '<div class="screen active" id="s-dashboard">',
    '<div class="screen" id="s-dashboard">'
)
therapy = therapy.replace(
    '<div class="screen" id="s-therapy-ai">',
    '<div class="screen active" id="s-therapy-ai">'
)

# Remove duplicate go() listeners
therapy = re.sub(
    r"document\.addEventListener\('DOMContentLoaded',\s*\(\)\s*=>\s*\{[^}]*go\('therapy-ai'\)[^}]*\}\s*\);",
    '',
    therapy
)
therapy = re.sub(
    r"window\.addEventListener\('load',\s*\(\)\s*=>\s*\{[^}]*go\('therapy-ai'\)[^}]*\}\s*\);",
    '',
    therapy
)
if "go('therapy-ai')" not in therapy:
    therapy = therapy.replace(
        '    renderMeds();\n',
        "    renderMeds();\n    window.addEventListener('load', () => { if(typeof go === 'function') go('therapy-ai'); });\n",
        1
    )

# Fix sendTherapyChat / sendDietChat to use correct wrap IDs for therapy page
# chatWrapTherapy already exists, but sendDietChat uses chatWrapDiet which may not exist
# Make sure the function lookup uses the right element ID
# On therapy.html, the diet bot uses id chatWrapDiet - let's check
if 'chatWrapDiet' not in therapy and 'dietChatWrap' in therapy:
    therapy = therapy.replace("type === 'diet' ? 'chatWrapDiet'", "type === 'diet' ? 'dietChatWrap'")

with open('therapy.html', 'w', encoding='utf-8') as f:
    f.write(therapy)
print("Fixed therapy.html → opens therapy-ai")

print("All done.")
