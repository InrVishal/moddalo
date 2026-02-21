"""
Final definitive fix - simple and safe approach:
1. For each target file, ensure correct active screen is set in HTML
2. Remove all inline <script>...</script> blocks (keep CDN src= scripts)
3. Copy the clean inline script from checkin.html and customize the auto-open screen
4. Fix therapy.html to only show one chatbot (therapy only)
5. Fix diet.html duplicate extra script
"""
import re

# ── Step 1: Get the clean JS block from checkin.html ─────────────────────────
with open('checkin.html', 'r', encoding='utf-8') as f:
    checkin_content = f.read()

# Find the main inline script block (not CDN src= scripts)
# It starts with <script> and has the // STATE comment
start_marker = '  <script>\n    // \u2500\u2500\u2500 STATE \u2500\u2500\u2500'
if start_marker in checkin_content:
    script_start = checkin_content.find(start_marker)
else:
    # Try finding any inline script with our JS
    script_start = checkin_content.rfind('<script>')

script_end = checkin_content.rfind('</script>')
clean_js_block = checkin_content[script_start:script_end + len('</script>')]
print(f"Extracted JS block: {len(clean_js_block)} chars")


def fix_file(filename, active_screen_id, auto_open_id):
    """Fix a single HTML file."""
    with open(filename, 'r', encoding='utf-8') as f:
        c = f.read()

    # A) Set correct active screen
    c = c.replace('class="screen active"', 'class="screen"')
    c = c.replace(
        f'class="screen" id="{active_screen_id}"',
        f'class="screen active" id="{active_screen_id}"'
    )

    # B) Remove ALL existing inline <script> blocks (no src attribute)
    # Strategy: find all inline scripts and remove them
    # Pattern: <script> (no src attribute) ... </script>
    while True:
        m = re.search(r'<script>.*?</script>', c, re.DOTALL)
        if not m:
            break
        c = c[:m.start()] + c[m.end():]

    # C) Generate the JS for this file from the clean base
    js = clean_js_block

    # Replace the auto-open screen call
    # Replace all occurrences of go('checkin') in the init/autoopen section
    js = re.sub(r"go\('checkin'\)", f"go('{auto_open_id}')", js)
    js = re.sub(r"go\('dashboard'\)", f"go('{auto_open_id}')", js)
    # Update the comment too
    js = js.replace("// Auto-open: checkin", f"// Auto-open: {auto_open_id}")
    js = js.replace("// Auto-open: dashboard", f"// Auto-open: {auto_open_id}")

    # D) Inject before </body>
    c = c.replace('</body>', js + '\n</body>', 1)

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(c)
    print(f"  Fixed {filename}: active={active_screen_id}")


# Map of files to fix
files_to_fix = [
    ('index.html',     's-dashboard',  'dashboard'),
    ('checkin.html',   's-checkin',    'checkin'),
    ('therapy.html',   's-therapy-ai', 'therapy-ai'),
    ('diet.html',      's-diet-ai',    'diet-ai'),
    ('gamify.html',    's-gamify',     'gamify'),
    ('documents.html', 's-documents',  'documents'),
    ('history.html',   's-history',    'history'),
    ('exercise.html',  's-exercise',   'exercise'),
    ('doctor.html',    's-doctor',     'doctor'),
    ('reports.html',   's-reports',    'reports'),
    ('ai.html',        's-ai',         'ai'),
]

for fname, screen_id, auto_id in files_to_fix:
    try:
        fix_file(fname, screen_id, auto_id)
    except FileNotFoundError:
        print(f"  Skipped {fname} (not found)")
    except Exception as e:
        print(f"  ERROR in {fname}: {e}")

# ── Step 2: Add risk restore to index.html ─────────────────────────────────
with open('index.html', 'r', encoding='utf-8') as f:
    idx = f.read()

risk_restore = """\n    // Restore last risk from localStorage
    (function() {
      try {
        var r = JSON.parse(localStorage.getItem('lastRiskResult') || 'null');
        if (!r) return;
        var s = document.getElementById('dashRiskScore');
        var z = document.getElementById('dashRiskZone');
        var m = document.getElementById('dashRiskMsg');
        if (s) s.textContent = r.risk_percentage + '%';
        if (z) { z.textContent = r.zone + ' Risk'; z.className = 'tag ' + (r.zone==='High'?'t-r':r.zone==='Medium'?'t-w':'t-s'); }
        if (m) m.innerHTML = '<strong>AI Insight:</strong> ' + r.message;
      } catch(e) {}
    })();"""

if 'lastRiskResult' not in idx:
    idx = idx.replace('    renderMeds();\n', '    renderMeds();\n' + risk_restore + '\n', 1)
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(idx)
    print("\nAdded risk restore to index.html dashboard")

# ── Step 3: Null-safe submitCheckIn in checkin.html ────────────────────────
with open('checkin.html', 'r', encoding='utf-8') as f:
    ckin = f.read()

ckin = ckin.replace(
    'zoneEl.textContent = json.zone + " Risk"',
    'if (zoneEl) zoneEl.textContent = json.zone + " Risk"'
)
ckin = ckin.replace(
    "zoneEl.className = 'tag '",
    "if (zoneEl) zoneEl.className = 'tag '"
)
ckin = ckin.replace(
    'msgEl.innerHTML = `<strong>AI Insight:</strong>',
    'if (msgEl) msgEl.innerHTML = `<strong>AI Insight:</strong>'
)

# Add localStorage save before the modal
old = '        // Save History'
new = '''        // Save risk to localStorage for dashboard
        localStorage.setItem('lastRiskResult', JSON.stringify({
          zone: json.zone, risk_percentage: json.risk_percentage, message: json.message
        }));

        // Save History'''
if '// Save risk to localStorage' not in ckin:
    ckin = ckin.replace(old, new, 1)

with open('checkin.html', 'w', encoding='utf-8') as f:
    f.write(ckin)
print("Applied null-safe patches to checkin.html")

# ── VERIFY ─────────────────────────────────────────────────────────────────
print("\n=== VERIFICATION ===")
for fname, screen_id, _ in files_to_fix:
    try:
        c = open(fname, encoding='utf-8').read()
        active = re.findall('class="screen active" id="([^"]+)"', c)
        inline = len(re.findall('<script>', c))
        print(f"  {fname}: active={active}, inline_scripts={inline}")
    except FileNotFoundError:
        pass
