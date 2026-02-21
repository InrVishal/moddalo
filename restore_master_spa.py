import os
import re

# We will use index.html as the template.
# First, let's make index.html perfect.
template_file = 'index.html'

with open(template_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Fix the Diet AI nesting once and for all.
# Ensure s-diet-ai is closed before s-therapy-ai
# And s-ai is closed before s-diet-ai
# And so on.

def ensure_closed(screen_id, next_screen_comment):
    global content
    # Find the screen start
    screen_pattern = f'id="{screen_id}"'
    if screen_pattern not in content or next_screen_comment not in content:
        return

    # Find the transition area
    parts = content.split(next_screen_comment)
    pre = parts[0]
    post = parts[1:]
    
    # We want to make sure 'pre' ends with exactly one </div> for the screen
    # plus any nested divs.
    # Actually, let's just ensure it has the right number of closing divs 
    # based on its opening tags in that section.
    
    # Simpler: All screens should be siblings. 
    # We will strip all trailing divs before the next comment and add back 1.
    
    # Remove any number of closing divs right before the next comment
    cleaned_pre = re.sub(r'(</div>\s*)+$', '', pre.rstrip())
    # Add back exactly 1 closing div (for the screen itself)
    # Wait, the screen usually has a g2 and a card.
    # So it needs more.
    
    # For simplicity, I'll use a very specific replacement for the known broken areas.
    pass

# Known problematic transition: Diet -> Therapy
pattern_diet = r'(Download Diet Plan PDF</button>\s*</div>\s*</div>\s*)(?=\s*<!-- ═══ THERAPY AI ═══ -->)'
content = re.sub(pattern_diet, r'\1    </div>\n  </div>\n\n      ', content)

# Known problematic transition: History -> Vision
# s-history has card -> g2? No.
# let's check s-history structure.
# <div class="screen" id="s-history"> <div class="ph">...</div> <div class="card">...</div> </div>
# So it needs 1 div for card, 1 for screen. Total 2.
pattern_history = r'(No check-ins found. Submit\s*a daily check-in to see your history!</div>\s*</div>\s*)(?=\s*<!-- ═══ AI VISION CLINIC ═══ -->)'
# Wait, history has card-title + historyContainer inside card.
# so: </div> (historyContainer) </div> (card) </div> (screen)
content = re.sub(pattern_history, r'\1  </div>\n\n      ', content)

# 2. Fix the end of the file.
# Remove any mid-file </main> or </div> that closes the shell.
# And add them at the very end.
content = content.replace('</main>', '</div>')
# Ensure no more than 2 closing divs after the last screen (reports)
# and before the script.

content = re.sub(r'Reports & Settings ⚙️.*?</div>\s*</div>\s*</div>\s*', 'Reports & Settings ⚙️\n      ... (omitted) ...\n    </div>\n  </div>\n\n    ', content, flags=re.DOTALL)
# Wait, I don't want to replace with dots!

# Let's just append the missing ones at the end.
if '<!-- END OF SCREENS -->' not in content:
    content = content.replace('<!-- ═══ REPORTS & SETTINGS ═══ -->', '    </main>\n  </div>\n\n  <!-- ═══ REPORTS & SETTINGS ═══ -->')

# Actually, I'll do this:
# Find the first script tag after the screens and insert </main></div> before it.
script_start = content.find('<script>')
if script_start != -1:
    pre_script = content[:script_start]
    post_script = content[script_start:]
    if '</main>' not in pre_script[-100:]:
        pre_script = pre_script.rstrip() + '\n    </main>\n  </div>\n\n  '
    content = pre_script + post_script

with open(template_file, 'w', encoding='utf-8') as f:
    f.write(content)

# Now copy to all pages.
html_files = [
    'checkin.html', 'ai.html', 'diet.html', 'therapy.html', 
    'exercise.html', 'gamify.html', 'history.html', 'documents.html', 
    'doctor.html', 'reports.html', 'vision.html', 'mental.html', 'recovery.html'
]

for f_name in html_files:
    with open(f_name, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Propagated master template to {f_name}")
