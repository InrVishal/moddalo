import os
import re

def fix_nesting(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # The s-diet-ai section is missing its closing </div>
    # It ends with the "Download Diet Plan PDF" button and its parent containers.
    # We need to add a </div> for the screen itself.
    
    # Pattern to find: end of diet section right before Therapy AI
    pattern = r'(<button class="btn btn-o btn-full btn-sm" style="margin-top:10px">📄 Download Diet Plan PDF</button>\s*</div>\s*</div>)(\s*<!-- ═══ THERAPY AI ═══ -->)'
    
    if re.search(pattern, content):
        # Add the missing </div>
        content = re.sub(pattern, r'\1\n  </div>\n\2', content)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed nesting in {filepath}")
    else:
        # Try a more general pattern if the first one fails
        pattern2 = r'(id="s-diet-ai".*?)(<!-- ═══ THERAPY AI ═══ -->)'
        # This is harder to do correctly with regex if we don't know the exact end.
        print(f"Pattern not found in {filepath}")

html_files = [
    'index.html', 'checkin.html', 'ai.html', 'diet.html', 'therapy.html', 
    'exercise.html', 'gamify.html', 'history.html', 'documents.html', 
    'doctor.html', 'reports.html', 'vision.html', 'mental.html', 'recovery.html'
]

for f in html_files:
    if os.path.exists(f):
        fix_nesting(f)
