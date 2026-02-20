import sys

try:
    with open('index.html', 'r', encoding='utf-8') as f:
        html = f.read()

    pages = {
        'index.html': 'dashboard',
        'ai.html': 'ai',
        'diet.html': 'diet-ai',
        'therapy.html': 'therapy-ai',
        'history.html': 'history',
        'mental.html': 'mental'
    }

    print('Processing pages...')

    # Modify sidebar to use actual links instead of onclick JS
    sidebar_mapping = {
        "onclick=\"go('dashboard',this)\"": "href=\"index.html\"",
        "onclick=\"go('ai',this)\"": "href=\"ai.html\"",
        "onclick=\"go('mental',this)\"": "href=\"mental.html\"",
        "onclick=\"go('diet',this)\"": "href=\"diet.html\"",
    }
    
    # We replace the div with a tag
    for old, new in sidebar_mapping.items():
        html = html.replace('<div class="nav-item" ' + old, '<a class="nav-item" ' + new)
        html = html.replace('<div class="nav-item active" ' + old, '<a class="nav-item" ' + new)

    # Replace specific closing </div> with </a>
    html = html.replace('Dashboard</div>', 'Dashboard</a>')
    html = html.replace('AI Companion</div>', 'AI Companion</a>')
    html = html.replace('Mental Health</div>', 'Mental Health</a>')
    html = html.replace('Diet Chatbot</div>', 'Diet Chatbot</a>')
    
    # Add a Therapy Chatbot link to the sidebar
    therapy_link = '<a class="nav-item" href="therapy.html"><span class="nav-icon">🛋️</span>Therapy Chatbot</a>'
    html = html.replace('<a class="nav-item" href="diet.html"><span class="nav-icon">🥗</span>Diet Chatbot</a>', 
                        '<a class="nav-item" href="diet.html"><span class="nav-icon">🥗</span>Diet Chatbot</a>\n      ' + therapy_link)
    
    # Fix the floating buttons
    html = html.replace("onclick=\"go('diet-ai')\"", "onclick=\"window.location.href='diet.html'\"")
    html = html.replace("onclick=\"go('therapy-ai')\"", "onclick=\"window.location.href='therapy.html'\"")

    for filename, active_screen in pages.items():
        page_html = html
        
        # Inject auto-open
        inject_js = f"\n    // Auto-open specific page\n    document.addEventListener('DOMContentLoaded', () => {{ go('{active_screen}'); }});\n"
        page_html = page_html.replace('updateUserUI();\n    renderMeds();', 'updateUserUI();\n    renderMeds();' + inject_js)

        # Fix highlighting in sidebar
        active_href = f'href="{filename}"'
        page_html = page_html.replace(f'class="nav-item" {active_href}', f'class="nav-item active" {active_href}')

        with open(filename, 'w', encoding='utf-8') as out:
            out.write(page_html)

    print('Successfully split into separate HTML pages.')
except Exception as e:
    print('Failed:', e)
