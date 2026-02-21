import os
import re

def fix_file(filepath):
    print(f"Fixing {filepath}...")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove the problematic DOMContentLoaded listener that forces dashboard
    # This one specifically: document.addEventListener('DOMContentLoaded', () => { go('dashboard'); });
    # Using a regex to be more flexible with whitespace
    old_listener = r"document\.addEventListener\('DOMContentLoaded',\s*\(\)\s*=>\s*\{\s*go\('dashboard'\);\s*\}\s*\);"
    content = re.sub(old_listener, "", content)

    # 2. Update the go() function to re-render history whenever the history screen is shown
    # Look for the go function definition
    # function go(screenId, navEl) {
    #   document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
    #   const scr = document.getElementById('s-' + screenId);
    #   if (scr) scr.classList.add('active');
    
    # We want to insert if (screenId === 'history') renderHistory();
    if "function go(screenId" in content:
        if "if (screenId === 'history') renderHistory();" not in content:
            # Insert after the classList.add('active') line
            content = content.replace(
                "if (scr) scr.classList.add('active');",
                "if (scr) scr.classList.add('active');\n      if (screenId === 'history') renderHistory();"
            )

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

# Fix all HTML files in the current directory
for filename in os.listdir('.'):
    if filename.endswith('.html'):
        fix_file(filename)

# Also fix test.js
if os.path.exists('test.js'):
    fix_file('test.js')

print("All files fixed successfully!")
