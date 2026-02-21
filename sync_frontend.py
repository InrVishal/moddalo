import os
import re
import shutil

# Read the fully functioning index.html
with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Fix the duplicate s-history
js_split = html.split('<!-- ═══ SURGERY HISTORY ═══ -->')
part1 = js_split[0]
part2 = js_split[1]

# In part2, replace the first s-history id with s-surgery
part2 = part2.replace('id="s-history"', 'id="s-surgery"', 1)
html = part1 + '<!-- ═══ SURGERY HISTORY ═══ -->' + part2

# Fix the detached Diet Plan Display
# It starts at: <!-- Diet Plan Display -->
# It ends at: <div class="screen" id="s-vision"> (just before it)
start_diet_plan = html.find('<!-- Diet Plan Display -->')
end_diet_plan = html.find('<!-- ═══ AI VISION CLINIC ═══ -->')

diet_plan_html = html[start_diet_plan:end_diet_plan]
html = html[:start_diet_plan] + html[end_diet_plan:]

# Now insert it back inside the s-diet-ai screen, specifically as the second child of the .g2 div
# Find the end of s-diet-ai's first column
insert_point_str = '''                <span class="tag t-l" style="cursor:pointer" onclick="setQDiet('How much protein do I need?')">Protein
                  Needs</span>
              </div>
            </div>
          </div>'''
          
insert_point = html.find(insert_point_str)
if insert_point != -1:
    insert_point += len(insert_point_str)
    # Insert it right there
    html = html[:insert_point] + '\n\n' + diet_plan_html.strip() + '\n' + html[insert_point:]

# Also, add logic to the INIT section to open the correct screen based on the filename!
init_original = '''    // ─── INIT ───
    updateUserUI();
    renderMeds();
    // Auto-open: dashboard'''

init_new = '''    // ─── INIT ───
    updateUserUI();
    renderMeds();
    
    // Auto-open screen based on filename
    let pathname = window.location.pathname;
    let pageName = pathname.substring(pathname.lastIndexOf('/') + 1).replace('.html', '');
    
    let pathScreenMap = {
      'index': 'dashboard',
      'checkin': 'checkin',
      'gamify': 'gamify',
      'history': 'history',
      'ai': 'ai',
      'diet': 'diet-ai',
      'therapy': 'therapy-ai',
      'exercise': 'exercise',
      'documents': 'documents',
      'doctor': 'doctor',
      'reports': 'reports'
    };
    
    let targetScreen = pathScreenMap[pageName] || 'dashboard';
    
    // Fallback if that screen doesn't exist for some reason
    if (!document.getElementById('s-' + targetScreen)) {
       targetScreen = 'dashboard';
    }
    
    go(targetScreen);'''

html = html.replace(init_original, init_new)

# Save the master index.html
with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)

# Now, copy this master index.html over EVERYTHING else so the nav and scripts are identical.
html_files = [f for f in os.listdir('.') if f.endswith('.html') and f != 'index.html']
for hf in html_files:
    shutil.copyfile('index.html', hf)
    print(f"Propagated master structure to {hf}")

print("Done. All frontend files are now fully synced SPAs.")
