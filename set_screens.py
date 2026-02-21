import glob
import re

# Map each file to the screen it should activate on load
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

for file, screen in file_to_screen.items():
    try:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Skipped (not found): {file}")
        continue

    # Replace the leftover comment stub + add proper inline call (non-DOMContentLoaded to avoid timing issues)
    # Use window.onload which fires after DOM is ready
    init_target = '    // Auto-open specific page\n    '
    init_replacement = f'    // Auto-open: {screen}\n    window.addEventListener(\'load\', () => {{ if(typeof go === \'function\') go(\'{screen}\'); }});\n    '

    if init_target in content:
        content = content.replace(init_target, init_replacement, 1)  # only first occurrence
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Set screen '{screen}' for {file}")
    else:
        # Try to add it after renderMeds();
        add_after = '    renderMeds();\n'
        if add_after in content and f"go('{screen}')" not in content:
            content = content.replace(add_after, add_after + f"    window.addEventListener('load', () => {{ if(typeof go === 'function') go('{screen}'); }});\n", 1)
            with open(file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Injected after renderMeds for {file}")
        else:
            print(f"Already has go or nothing to replace: {file}")

print("Done.")
