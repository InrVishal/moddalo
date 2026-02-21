import os
import re

def fix_nesting_v3(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Pattern 1: 3 divs existing
    pattern1 = r'(Download Diet Plan PDF</button>\s*</div>\s*</div>\s*</div>\s*)(?=\s*<!-- ═══ THERAPY AI ═══ -->)'
    if re.search(pattern1, content):
        content = re.sub(pattern1, r'\1  </div>\n\n      ', content)
        print(f"Fixed v3 (3-div) in {filepath}")
    else:
        # Pattern 2: 2 divs existing
        pattern2 = r'(Download Diet Plan PDF</button>\s*</div>\s*</div>\s*)(?=\s*<!-- ═══ THERAPY AI ═══ -->)'
        if re.search(pattern2, content):
            content = re.sub(pattern2, r'\1    </div>\n  </div>\n\n      ', content)
            print(f"Fixed v3 (2-div) in {filepath}")
        else:
            print(f"Still no match for {filepath}")

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

html_files = [
    'index.html', 'checkin.html', 'ai.html', 'diet.html', 'therapy.html', 
    'exercise.html', 'gamify.html', 'history.html', 'documents.html', 
    'doctor.html', 'reports.html', 'vision.html', 'mental.html', 'recovery.html'
]

for f in html_files:
    if os.path.exists(f):
        fix_nesting_v3(f)
