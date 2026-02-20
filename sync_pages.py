import re

pages = {
    'index.html': 'dashboard',
    'ai.html': 'ai',
    'diet.html': 'diet',
    'therapy.html': 'therapy-ai',
    'history.html': 'history',
    'vision.html': 'vision'
}

with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

for filename, active_screen in pages.items():
    page_html = html
    
    # Add the active screen loading logic correctly to the bottom of the script
    inject_str = f"document.addEventListener('DOMContentLoaded', () => {{ go('{active_screen}'); }});"
    
    # Clean up old ones if they somehow exist
    page_html = re.sub(r"document\.addEventListener\('DOMContentLoaded',\s*\(\)\s*=>\s*\{\s*go\('.*?'\);\s*\}\);", "", page_html)
    
    # Inject it directly before the end of the script tag
    page_html = page_html.replace("</script>\n</body>", f"  {inject_str}\n  </script>\n</body>")
                       
    # Clear any active link classes
    page_html = page_html.replace('class="nav-item active"', 'class="nav-item"')
    
    # Set the current link to active
    page_html = page_html.replace(f'class="nav-item" href="{filename}"', f'class="nav-item active" href="{filename}"')
    
    with open(filename, 'w', encoding='utf-8') as out:
         out.write(page_html)

print('Updated all HTML files!')
