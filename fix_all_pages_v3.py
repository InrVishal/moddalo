import os
import re

def fix_file(filepath):
    print(f"Fixing {filepath}...")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove the problematic DOMContentLoaded listener that forces dashboard
    # This specifically removes: document.addEventListener('DOMContentLoaded', () => { go('dashboard'); });
    # and variations (e.g. at the very end of the file)
    old_listener = r"document\.addEventListener\('DOMContentLoaded',\s*\(\)\s*=>\s*\{\s*go\('dashboard'\);\s*\}\s*\);"
    content = re.sub(old_listener, "", content)

    # 2. Define restoreRisk function if not present
    restore_risk_code = """
    function restoreRisk() {
      try {
        const saved = localStorage.getItem('lastRiskResult');
        if (!saved) return;
        const r = JSON.parse(saved);
        const scoreEl = document.getElementById('dashRiskScore');
        const zoneEl  = document.getElementById('dashRiskZone');
        const msgEl   = document.getElementById('dashRiskMsg');
        if (scoreEl) scoreEl.textContent = r.risk_percentage + '%';
        if (zoneEl)  { 
          zoneEl.textContent = r.zone + ' Risk'; 
          zoneEl.className = 'tag ' + (r.zone === 'High' ? 't-r' : r.zone === 'Medium' ? 't-w' : 't-s'); 
        }
        if (msgEl) msgEl.innerHTML = `<strong>AI Insight:</strong> ${r.message}`;
      } catch(e) { console.error("Error restoring risk:", e); }
    }
    """
    if "function restoreRisk()" not in content:
        # Insert before NAVIGATION section or near go()
        if "// ─── NAVIGATION ───" in content:
            content = content.replace("// ─── NAVIGATION ───", restore_risk_code + "\n    // ─── NAVIGATION ───")
        elif "function go(screenId" in content:
             content = content.replace("function go(screenId", restore_risk_code + "\n    function go(screenId")

    # 3. Update go() function
    if "function go(screenId" in content:
        # Update history refresh
        if "if (screenId === 'history') renderHistory();" not in content:
            content = content.replace(
                "if (scr) scr.classList.add('active');",
                "if (scr) scr.classList.add('active');\n      if (screenId === 'history') renderHistory();\n      if (screenId === 'dashboard') restoreRisk();"
            )
        else:
            # Ensure dashboard refresh is also there
            if "if (screenId === 'dashboard') restoreRisk();" not in content:
                 content = content.replace(
                    "if (screenId === 'history') renderHistory();",
                    "if (screenId === 'history') renderHistory();\n      if (screenId === 'dashboard') restoreRisk();"
                )

    # 4. Call restoreRisk and renderHistory on initial load
    # Use regex to find go(targetScreen); with any indentation
    go_target_regex = r"(\s*)go\(targetScreen\);"
    if "restoreRisk();" not in content:
        content = re.sub(go_target_regex, r"\1restoreRisk();\1renderHistory();\1go(targetScreen);", content)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

# Fix all HTML files in the current directory
for filename in os.listdir('.'):
    if filename.endswith('.html'):
        fix_file(os.path.abspath(filename))

# Also fix test.js
if os.path.exists('test.js'):
    fix_file(os.path.abspath('test.js'))

print("All files fixed successfully!")
