import os
import re

def fix_nesting_aggressive(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # The goal is to ensure s-diet-ai is closed.
    # We know it starts with id="s-diet-ai" and should end before <!-- ═══ THERAPY AI ═══ -->
    
    # Let's count divs between these two markers.
    start_marker = 'id="s-diet-ai"'
    end_marker = '<!-- ═══ THERAPY AI ═══ -->'
    
    if start_marker in content and end_marker in content:
        parts = content.split(end_marker)
        pre_therapy = parts[0]
        
        # We need to check if the last few divs correctly close the hierarchy
        # s-diet-ai (1) -> g2 (2) -> column (3) -> card (4)
        # So we need 4 closing divs.
        
        # Count </div> in the diet section
        # This is tricky because of the inner task lists etc.
        
        # Let's just look at the very end of the diet section.
        # It should end with: </div> (card) </div> (column) </div> (g2) </div> (screen)
        
        if not pre_therapy.strip().endswith('</div>\n  </div>'):
             # If it only has 2 or 3, add the remaining.
             pass

        # Robust replacement:
        # Find the last Download button and its trailing divs, and ensure there are 4 divs total.
        pattern = r'Download Diet Plan PDF</button>\s*</div>\s*</div>\s*</div>\s*(?=<!-- ═══ THERAPY AI ═══ -->)'
        if re.search(pattern, content):
            # Already has 3 divs. Needs 1 more.
            content = re.sub(pattern, 'Download Diet Plan PDF</button>\n        </div>\n      </div>\n    </div>\n  </div>\n\n      ', content)
        else:
            pattern2 = r'Download Diet Plan PDF</button>\s*</div>\s*</div>\s*(?=<!-- ═══ THERAPY AI ═══ -->)'
            if re.search(pattern2, content):
                # Has 2 divs. Needs 2 more.
                content = re.sub(pattern2, 'Download Diet Plan PDF</button>\n        </div>\n      </div>\n    </div>\n  </div>\n\n      ', content)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Aggressively fixed {filepath}")

html_files = [
    'index.html', 'checkin.html', 'ai.html', 'diet.html', 'therapy.html', 
    'exercise.html', 'gamify.html', 'history.html', 'documents.html', 
    'doctor.html', 'reports.html', 'vision.html', 'mental.html', 'recovery.html'
]

for f in html_files:
    if os.path.exists(f):
        fix_nesting_aggressive(f)
