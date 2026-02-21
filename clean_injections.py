import glob
import re

html_files = glob.glob('*.html')

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # Remove ALL occurrences of the injected DOMContentLoaded snippet regardless of indentation/context
    # This pattern matches the exact injected block
    content = re.sub(
        r'[ \t]*// Auto-open specific page\s*\n[ \t]*document\.addEventListener\([\'"]DOMContentLoaded[\'"],\s*\(\)\s*=>\s*\{[^}]*\}\s*\);\s*\n',
        '',
        content
    )

    if content != original:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Cleaned: {file}")
    else:
        print(f"No change: {file}")

print("Done.")
