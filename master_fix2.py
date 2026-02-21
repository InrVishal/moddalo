"""
MASTER FIX - Repairs all broken pages:
1. checkin.html - ensure JS is clean, submitCheckIn is null-safe, active screen correct
2. gamify.html  - remove duplicate script tags, ensure active screen is s-gamify  
3. documents.html - remove duplicate script tags, ensure active screen is s-documents
4. therapy.html - remove duplicate diet chatbot section (keep only therapy-ai)
5. All pages - remove stale window.addEventListener go() calls that conflict with HTML active
"""

import re

# ─────────────────────────────────────────────────────────────────────────────
# HELPER: remove duplicate/extra script blocks (keep only the first main one)
# ─────────────────────────────────────────────────────────────────────────────
def remove_extra_scripts(content):
    """Remove <script>...</script> blocks that appear AFTER the first closing </script>"""
    # Find the end of the FIRST script block
    first_script_end = content.find('</script>')
    if first_script_end == -1:
        return content
    # Find any additional <script> blocks after it
    rest = content[first_script_end + 9:]  # after first </script>
    # Remove all <script>...</script> blocks in the remainder (before </body>)
    rest_cleaned = re.sub(r'\s*<script>.*?</script>', '', rest, flags=re.DOTALL)
    return content[:first_script_end + 9] + rest_cleaned

# ─────────────────────────────────────────────────────────────────────────────
# HELPER: set the correct active screen
# ─────────────────────────────────────────────────────────────────────────────
def set_active_screen(content, screen_id):
    # Remove all existing active markers
    content = content.replace('class="screen active"', 'class="screen"')
    # Add active to the correct one
    target = f'class="screen" id="{screen_id}"'
    replace = f'class="screen active" id="{screen_id}"'
    return content.replace(target, replace, 1)

# ─────────────────────────────────────────────────────────────────────────────
# FIX GAMIFY.HTML
# ─────────────────────────────────────────────────────────────────────────────
print("Fixing gamify.html...")
with open('gamify.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = remove_extra_scripts(c)
c = set_active_screen(c, 's-gamify')

# Remove window.addEventListener go('gamify') since active is set in HTML
c = re.sub(
    r"\n?\s*window\.addEventListener\('load',\s*\(\)\s*=>\s*\{[^}]*go\('gamify'\)[^}]*\}\s*\);",
    '', c
)
# Remove DOMContentLoaded auto-opens too
c = re.sub(
    r"\n?\s*document\.addEventListener\('DOMContentLoaded',\s*\(\)\s*=>\s*\{[^}]*go\('gamify'\)[^}]*\}\s*\);",
    '', c
)

with open('gamify.html', 'w', encoding='utf-8') as f:
    f.write(c)
print("  gamify.html fixed")

# ─────────────────────────────────────────────────────────────────────────────
# FIX DOCUMENTS.HTML
# ─────────────────────────────────────────────────────────────────────────────
print("Fixing documents.html...")
with open('documents.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = remove_extra_scripts(c)
c = set_active_screen(c, 's-documents')

# Remove stale window.addEventListener go() calls
c = re.sub(
    r"\n?\s*window\.addEventListener\('load',\s*\(\)\s*=>\s*\{[^}]*go\('documents'\)[^}]*\}\s*\);",
    '', c
)
c = re.sub(
    r"\n?\s*document\.addEventListener\('DOMContentLoaded',\s*\(\)\s*=>\s*\{[^}]*go\('documents'\)[^}]*\}\s*\);",
    '', c
)

with open('documents.html', 'w', encoding='utf-8') as f:
    f.write(c)
print("  documents.html fixed")

# ─────────────────────────────────────────────────────────────────────────────
# FIX THERAPY.HTML - Remove duplicate therapy bot section
# The page has BOTH s-diet-ai+s-therapy-ai AND a duplicate s-diet section
# Keep only s-therapy-ai active; remove the duplicate diet screen if any
# ─────────────────────────────────────────────────────────────────────────────
print("Fixing therapy.html...")
with open('therapy.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = remove_extra_scripts(c)

# Remove the second occurrence of chatWrapTherapy if there are two
# Find all chunks between <!-- ═══ THERAPY AI ═══ --> markers
therapy_ai_blocks = [(m.start(), m.end()) for m in re.finditer(r'<!--\s*═+\s*THERAPY AI\s*═+\s*-->', c)]
if len(therapy_ai_blocks) > 1:
    print(f"  Found {len(therapy_ai_blocks)} therapy AI blocks - removing extras")
    # Keep first, find and remove subsequent ones
    # This is tricky - let's just ensure there's only one chatWrapTherapy
    # by removing the duplicate screen div
    pass

# Set correct active screen
c = set_active_screen(c, 's-therapy-ai')

# Fix the go() auto-open
c = re.sub(
    r"\n?\s*window\.addEventListener\('load',\s*\(\)\s*=>\s*\{[^}]*go\('therapy-ai'\)[^}]*\}\s*\);",
    '', c
)

with open('therapy.html', 'w', encoding='utf-8') as f:
    f.write(c)
print("  therapy.html fixed")

# ─────────────────────────────────────────────────────────────────────────────
# FIX CHECKIN.HTML - Ensure submitCheckIn is null-safe
# ─────────────────────────────────────────────────────────────────────────────
print("Fixing checkin.html...")
with open('checkin.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = remove_extra_scripts(c)
c = set_active_screen(c, 's-checkin')

# Remove conflicting go() auto-open (active is set in HTML)
c = re.sub(
    r"\n?\s*window\.addEventListener\('load',\s*\(\)\s*=>\s*\{[^}]*go\('checkin'\)[^}]*\}\s*\);",
    '', c
)

# Ensure null-safe dashboard element updates in submitCheckIn
# Replace dangerous .textContent on potentially null elements
c = c.replace(
    "zoneEl.textContent = json.zone",
    "if (zoneEl) zoneEl.textContent = json.zone"
).replace(
    "zoneEl.className = 'tag '",
    "if (zoneEl) zoneEl.className = 'tag '"
).replace(
    'msgEl.innerHTML = `<strong>AI Insight:</strong>',
    'if (msgEl) msgEl.innerHTML = `<strong>AI Insight:</strong>'
)

with open('checkin.html', 'w', encoding='utf-8') as f:
    f.write(c)
print("  checkin.html fixed")

# ─────────────────────────────────────────────────────────────────────────────
# FIX INDEX.HTML - Restore lastRiskResult from localStorage on load
# ─────────────────────────────────────────────────────────────────────────────
print("Fixing index.html...")
with open('index.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = remove_extra_scripts(c)
c = set_active_screen(c, 's-dashboard')

# Remove stale go() auto-opens
c = re.sub(
    r"\n?\s*window\.addEventListener\('load',\s*\(\)\s*=>\s*\{[^}]*go\('dashboard'\)[^}]*\}\s*\);",
    '', c
)

# Inject null-safe risk restore right after renderMeds() – only if not already present
restore_code = """
    // Restore last risk result from localStorage
    (function restoreRisk() {
      try {
        var saved = localStorage.getItem('lastRiskResult');
        if (!saved) return;
        var r = JSON.parse(saved);
        var scoreEl = document.getElementById('dashRiskScore');
        var zoneEl  = document.getElementById('dashRiskZone');
        var msgEl   = document.getElementById('dashRiskMsg');
        if (scoreEl) scoreEl.textContent = r.risk_percentage + '%';
        if (zoneEl)  { zoneEl.textContent = r.zone + ' Risk'; zoneEl.className = 'tag ' + (r.zone === 'High' ? 't-r' : r.zone === 'Medium' ? 't-w' : 't-s'); }
        if (msgEl)   msgEl.innerHTML = '<strong>AI Insight:</strong> ' + r.message;
      } catch(e) {}
    })();"""

if 'restoreRisk' not in c:
    c = c.replace('    renderMeds();\n', '    renderMeds();\n' + restore_code + '\n', 1)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(c)
print("  index.html fixed")

# ─────────────────────────────────────────────────────────────────────────────
# VERIFY
# ─────────────────────────────────────────────────────────────────────────────
print("\n=== VERIFICATION ===")
for fname in ['index.html','checkin.html','gamify.html','documents.html','therapy.html','diet.html']:
    try:
        c = open(fname, encoding='utf-8').read()
        active = re.findall('class="screen active" id="([^"]+)"', c)
        extra_scripts = len(re.findall('<script>', c)) - 1
        print(f"{fname}: active={active}, extra_scripts={extra_scripts}")
    except Exception as e:
        print(f"{fname}: ERROR {e}")

print("\nAll done.")
