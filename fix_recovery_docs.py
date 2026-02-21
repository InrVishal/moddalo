import glob
import re

# ── Fix 1: Set correct active screen in gamify.html ──────────────────────────
with open('gamify.html', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace(
    '<div class="screen active" id="s-dashboard">',
    '<div class="screen" id="s-dashboard">'
)
content = content.replace(
    '<div class="screen" id="s-gamify">',
    '<div class="screen active" id="s-gamify">'
)
with open('gamify.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Fixed gamify.html → s-gamify active")

# ── Fix 2: Set correct active screen in documents.html ───────────────────────
with open('documents.html', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace(
    '<div class="screen active" id="s-dashboard">',
    '<div class="screen" id="s-dashboard">'
)
content = content.replace(
    '<div class="screen" id="s-documents">',
    '<div class="screen active" id="s-documents">'
)
with open('documents.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Fixed documents.html → s-documents active")

# ── Fix 3: In all HTML files, convert onclick go('gamify') and go('documents')
# div nav items to proper <a href> links so external navigation works ──────────
html_files = glob.glob('*.html')

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    original = content

    # Convert Recovery Progress div nav item → <a href>
    content = re.sub(
        r'<div class="nav-item"([^>]*)onclick="go\(\'gamify\'[^)]*\)"([^>]*)><span class="nav-icon">🎮</span>Recovery Progress</div>',
        '<a class="nav-item" href="gamify.html"><span class="nav-icon">🎮</span>Recovery Progress</a>',
        content
    )

    # Convert Documents div nav item → <a href>
    content = re.sub(
        r'<div class="nav-item"([^>]*)onclick="go\(\'documents\'[^)]*\)"([^>]*)><span class="nav-icon">📁</span>Documents[^<]*</div>',
        '<a class="nav-item" href="documents.html"><span class="nav-icon">📁</span>Documents</a>',
        content
    )

    # Also fix Check-In History if it's a div
    content = re.sub(
        r'<div class="nav-item"([^>]*)onclick="go\(\'history\'[^)]*\)"([^>]*)><span class="nav-icon">([^<]*)</span>Check-In History</div>',
        r'<a class="nav-item" href="history.html"><span class="nav-icon">\3</span>Check-In History</a>',
        content
    )

    # Fix gamify.html's own nav link to show as active
    if file == 'gamify.html':
        content = content.replace(
            '<a class="nav-item" href="gamify.html">',
            '<a class="nav-item active" href="gamify.html">'
        )
    if file == 'documents.html':
        content = content.replace(
            '<a class="nav-item" href="documents.html">',
            '<a class="nav-item active" href="documents.html">'
        )

    if content != original:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Updated nav links: {file}")

print("Done.")
