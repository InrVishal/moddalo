import os
import glob
import re

html_files = glob.glob('*.html')

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    # The previous injection added `style="height:100vh;overflow:hidden;display:flex;flex-direction:column"` 
    # which overrides the `display: none` from .screen. We need to remove `display:flex` from inline 
    # and use a class instead.

    # 1. Clean up inline style on s-ai
    content = content.replace(
        '<div class="screen" id="s-ai" style="height:100vh;overflow:hidden;display:flex;flex-direction:column">',
        '<div class="screen" id="s-ai" style="height:100vh;overflow:hidden;">'
    )
    content = content.replace(
        '<div class="screen active" id="s-ai" style="height:100vh;overflow:hidden;display:flex;flex-direction:column">',
        '<div class="screen active" id="s-ai" style="height:100vh;overflow:hidden;">'
    )

    # 2. Inject CSS rule to make .screen.active#s-ai display as flex
    css_injection = """
    <style>
      .screen.active#s-ai {
        display: flex;
        flex-direction: column;
      }
    </style>
    """
    if "class=\"screen.active#s-ai\"" not in content and css_injection not in content:
        # insert before </head>
        content = content.replace('</head>', css_injection + '\n</head>')

    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

print("Aara display issue fixed.")
