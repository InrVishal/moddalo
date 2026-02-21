import os
import glob
import re

html_files = glob.glob('*.html')

# Map each file to the screen it should open on load
file_to_screen = {
    'index.html': 'dashboard',
    'ai.html': 'ai',
    'diet.html': 'diet-ai',
    'therapy.html': 'therapy-ai',
    'history.html': 'history',
    'checkin.html': 'checkin',
    'exercise.html': 'exercise',
    'gamify.html': 'gamify',
    'documents.html': 'documents',
    'doctor.html': 'doctor',
    'reports.html': 'reports',
}

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # ── FIX 1: Remove ALL misplaced DOMContentLoaded injections inside JS functions ──
    # These were erroneously added inside addMedication() and at init time
    # Pattern: any DOMContentLoaded go() call that was injected
    content = re.sub(
        r'\s*// Auto-open specific page\s*\ndocument\.addEventListener\(\'DOMContentLoaded\',.*?\}\);\s*\n',
        '\n',
        content,
        flags=re.DOTALL
    )

    # ── FIX 2: Remove the injected .screen.active#s-ai CSS block added by fix_aara_display.py ──
    content = re.sub(
        r'\s*<style>\s*\.screen\.active#s-ai\s*\{[^}]*\}\s*</style>\s*',
        '\n',
        content,
        flags=re.DOTALL
    )

    # ── FIX 3: Remove any lingering inline height/overflow style on s-ai ──
    content = content.replace(
        'id="s-ai" style="height:100vh;overflow:hidden;"',
        'id="s-ai"'
    )
    content = content.replace(
        'id="s-ai" style="height:100vh;overflow:hidden;display:flex;flex-direction:column"',
        'id="s-ai"'
    )

    # ── FIX 4: Remove duplicate/extra closing div tags that appeared after apply_fixes_2.py ──
    # Clean up extra closing divs after the s-ai screen block ends  
    # (The two extra </div></div> that were added)
    content = content.replace(
        '            </div>\n          </div>\n          </div>\n        </div>\n      </div>\n\n      <!-- ═══ CHECK-IN HISTORY ═══ -->',
        '            </div>\n          </div>\n        </div>\n      </div>\n\n      <!-- ═══ CHECK-IN HISTORY ═══ -->'
    )
    
    # ── FIX 5: Put the correct single DOMContentLoaded at // ─── INIT ─── ──
    # Remove any existing auto-open that exists near renderMeds/updateUserUI
    content = re.sub(
        r'(// ─── INIT ───\s*\n\s*updateUserUI\(\);\s*\n\s*renderMeds\(\);)\s*\n\s*// Auto-open specific page.*?\}\);\s*\n',
        r'\1\n',
        content,
        flags=re.DOTALL
    )

    # ── FIX 6: Add ONE correct DOMContentLoaded after renderMeds/updateUserUI ──
    screen = file_to_screen.get(file)
    if screen:
        init_block = f"    // ─── INIT ───\n    updateUserUI();\n    renderMeds();"
        replacement = f"    // ─── INIT ───\n    updateUserUI();\n    renderMeds();\n    document.addEventListener('DOMContentLoaded', () => {{ if(typeof go === 'function') go('{screen}'); }});"
        if init_block in content and f"go('{screen}')" not in content:
            content = content.replace(init_block, replacement)

    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"Fixed: {file}")

print("All fixes applied.")
