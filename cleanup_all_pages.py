import os
import re

def clean_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    new_lines = []
    skip_next_divs = False
    
    # We want to identify the specific lines 2712, 2713 (approx) that are extra
    # These usually appear right before "<!-- ═══ THERAPY AI ═══ -->"
    
    for i, line in enumerate(lines):
        if "<!-- ═══ THERAPY AI ═══ -->" in line:
            # Check if previous non-empty lines were closing divs
            # We want to look back and remove any extras beyond the 2 needed for the diet section
            pass
        new_lines.append(line)

    # Actually, a better way:
    content = "".join(lines)
    
    # Remove the premature closure block
    # Pattern seen in Turn 376:
    #         </div>
    #       </div>
    #   </div>
    #   </div>
    # 
    #         </div>
    #       </div>
    # 
    #       <!-- ═══ THERAPY AI ═══ -->
    
    # I will replace the messy area with a clean transition
    bad_transition_pattern = r'</div>\s*</div>\s*</div>\s*</div>\s*</div>\s*</div>\s*(?=<!-- ═══ THERAPY AI ═══ -->)'
    content = re.sub(bad_transition_pattern, '</div>\n      </div>\n\n      ', content, flags=re.DOTALL)
    
    # Also handle the cases with fewer divs but still too many
    bad_transition_pattern2 = r'</div>\s*</div>\s*</div>\s*</div>\s*(?=<!-- ═══ THERAPY AI ═══ -->)'
    content = re.sub(bad_transition_pattern2, '</div>\n      </div>\n\n      ', content, flags=re.DOTALL)

    # NOW, ensure the mainArea and shell are closed at the end!
    # They should be closed after all screens and before any scripts or body end.
    
    # First, remove any existing attempts at closing them if they are in the middle
    # (The regex above already did part of that)
    
    # Add them at the end if missing
    if '</main>' not in content:
        content = content.replace('</body>', '    </main>\n  </div>\n</body>')
    elif '</div>\s*</main>\s*</div>\s*</body>' not in content:
        # If it's there but maybe not both or in wrong order
        pass

    # Also clean up the MediaPipe script tags that got the double injection
    # Regex to find <script src="...">...injected code...</script> and strip it to <script src="..."></script>
    content = re.sub(r'<script src="([^"]+)"[^>]*>.*?</script>', r'<script src="\1" crossorigin="anonymous"></script>', content, flags=re.DOTALL)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Cleaned up {filepath}")

html_files = [
    'index.html', 'checkin.html', 'ai.html', 'diet.html', 'therapy.html', 
    'exercise.html', 'gamify.html', 'history.html', 'documents.html', 
    'doctor.html', 'reports.html', 'vision.html', 'mental.html', 'recovery.html'
]

for f in html_files:
    if os.path.exists(f):
        clean_file(f)
