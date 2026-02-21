import glob
import re

# Each file → the screen ID that should be ACTIVE (shown) on load
file_to_screen = {
    'index.html':    's-dashboard',
    'ai.html':       's-ai',
    'diet.html':     's-diet-ai',
    'therapy.html':  's-therapy-ai',
    'history.html':  's-history',
    'checkin.html':  's-checkin',
    'exercise.html': 's-exercise',
    'gamify.html':   's-gamify',
    'documents.html':'s-documents',
    'doctor.html':   's-doctor',
    'reports.html':  's-reports',
}

for file, active_id in file_to_screen.items():
    try:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"  Skipped (not found): {file}")
        continue

    original = content

    # Step 1: Remove 'active' from ALL screens by replacing 'screen active' → 'screen'
    content = content.replace('class="screen active"', 'class="screen"')

    # Step 2: Add 'active' back to the correct screen only
    target = f'class="screen" id="{active_id}"'
    replacement = f'class="screen active" id="{active_id}"'
    if target in content:
        content = content.replace(target, replacement, 1)
        print(f"  {file} → {active_id} ✓")
    else:
        print(f"  {file} → WARNING: screen id '{active_id}' not found!")

    if content != original:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)

print("\nAll pages fixed.")
