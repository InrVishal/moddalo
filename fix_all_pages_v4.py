import os
import re

def fix_html_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update the go function
    new_go_func = """
    function go(screenId, navEl) {
      console.log('Navigating to:', screenId);
      document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
      const scr = document.getElementById('s-' + screenId);
      if (scr) {
        scr.classList.add('active');
        console.log('Screen found and activated');
      } else {
        console.error('Screen not found: s-' + screenId);
      }

      if (screenId === 'history') renderHistory();
      if (screenId === 'dashboard') restoreRisk();

      // Update sidebar active state
      document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
      if (navEl) {
        navEl.classList.add('active');
      } else {
        // Try to find the nav item based on screenId
        document.querySelectorAll('.nav-item').forEach(n => {
          const oc = n.getAttribute('onclick');
          const hr = n.getAttribute('href');
          if ((oc && oc.includes("'" + screenId + "'")) || (hr && hr.includes(screenId + '.html')) || (screenId === 'dashboard' && hr && hr.includes('index.html'))) {
            n.classList.add('active');
          }
        });
      }

      const noSidebar = ['welcome', 'login', 'onboarding'];
      const sidebar = document.getElementById('sidebar');
      const main = document.getElementById('mainArea');
      if (noSidebar.includes(screenId)) {
        if (sidebar) sidebar.style.display = 'none';
        if (main) main.style.marginLeft = '0';
      } else {
        if (sidebar) sidebar.style.display = 'flex';
        if (main) main.style.marginLeft = 'var(--sidebar)';
      }
      window.scrollTo(0, 0);
    }
    """
    
    # Replace the existing go function
    content = re.sub(r'function go\(screenId, navEl\)\s*\{.*?\}\s*window\.scrollTo\(0, 0\);?\s*\}', new_go_func, content, flags=re.DOTALL)
    # If the above fails (due to slightly different structure), try a simpler one
    if 'function go(screenId, navEl)' not in content:
         content = re.sub(r'function go\(screenId, navEl\)\s*\{.*?\}', new_go_func, content, flags=re.DOTALL)

    # 2. Update sidebar items to be <a> tags
    # Map of screenId to filename
    nav_map = {
        'dashboard': 'index.html',
        'checkin': 'checkin.html',
        'ai': 'ai.html',
        'diet-ai': 'diet.html',
        'therapy-ai': 'therapy.html',
        'exercise': 'exercise.html',
        'gamify': 'gamify.html',
        'history': 'history.html',
        'documents': 'documents.html',
        'doctor': 'doctor.html',
        'reports': 'reports.html'
    }

    # Regex to find div.nav-item with onclick="go('...')". 
    # Example: <div class="nav-item" onclick="go('checkin',this)"><span class="nav-icon">✏️</span>Daily Check-In<span class="nav-badge">!</span></div>
    def replace_nav(match):
        full_tag = match.group(0)
        screen_id = match.group(1)
        inner_content = match.group(2)
        filename = nav_map.get(screen_id, f"{screen_id}.html")
        return f'<a class="nav-item" href="{filename}">{inner_content}</a>'

    content = re.sub(r'<div class="nav-item" onclick="go\(\'([^\']+)\',this\)">\s*(.*?)\s*</div>', replace_nav, content, flags=re.DOTALL)

    # Special case for Dashboard which usually has href already but might need active class fix
    # <a class="nav-item active" href="index.html">...</a>
    # We'll leave it but the go function handles the active class now.

    # 3. Fix initialization logic
    # Find pathScreenMap and targetScreen logic and wrap it in a function or ensure it's in a listener
    # Actually, let's just make sure it's in a listener at the end.
    
    init_logic = """
    document.addEventListener('DOMContentLoaded', () => {
      let pathname = window.location.pathname;
      let pageName = pathname.substring(pathname.lastIndexOf('/') + 1).replace('.html', '');
      if (!pageName || pageName === '/') pageName = 'index';

      const pathScreenMap = {
        'index': 'dashboard',
        'checkin': 'checkin',
        'gamify': 'gamify',
        'history': 'history',
        'ai': 'ai',
        'diet': 'diet-ai',
        'therapy': 'therapy-ai',
        'exercise': 'exercise',
        'documents': 'documents',
        'doctor': 'doctor',
        'reports': 'reports'
      };

      let targetScreen = pathScreenMap[pageName] || 'dashboard';
      if (!document.getElementById('s-' + targetScreen)) targetScreen = 'dashboard';

      restoreRisk();
      renderHistory();
      go(targetScreen);
    });
    """

    # Remove any existing DOMContentLoaded listeners that call go/renderHistory
    content = re.sub(r'document\.addEventListener\(\'DOMContentLoaded\', \(\) => \{.*?\}\);', '', content, flags=re.DOTALL)
    # Remove any loose go(targetScreen) calls
    content = re.sub(r'go\(targetScreen\);', '', content)
    
    # Add the consolidated init logic before the closing </script>
    content = content.replace('</script>', init_logic + '\n  </script>')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Fixed {filepath}")

html_files = [
    'index.html', 'checkin.html', 'ai.html', 'diet.html', 'therapy.html', 
    'exercise.html', 'gamify.html', 'history.html', 'documents.html', 
    'doctor.html', 'reports.html', 'vision.html', 'mental.html', 'recovery.html'
]

for f in html_files:
    if os.path.exists(f):
        fix_html_file(f)
