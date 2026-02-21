import os
import re

html_files = [f for f in os.listdir() if f.endswith('.html')]

new_go = """    function go(screenId, navEl) {
      if (!screenId || typeof screenId !== 'string') return;
      
      // Multi-page routing
      var pages = {
        'dashboard': 'index.html',
        'ai': 'ai.html',
        'diet-ai': 'diet.html',
        'therapy-ai': 'therapy.html',
        'history': 'history.html',
        'checkin': 'checkin.html',
        'exercise': 'exercise.html',
        'gamify': 'gamify.html',
        'documents': 'documents.html',
        'doctor': 'doctor.html',
        'reports': 'reports.html'
      };
      
      var currentPath = window.location.pathname;
      var currentFile = currentPath.substring(currentPath.lastIndexOf('/') + 1) || 'index.html';

      // Always allow local toggling of welcome/login/onboarding as they 
      // are part of index.html visually
      if (['welcome', 'login', 'onboarding'].includes(screenId)) {
         if (currentFile !== 'index.html' && currentFile !== '') {
             window.location.href = 'index.html?screen=' + screenId;
             return;
         }
      } else {
         if (pages[screenId] && currentFile !== pages[screenId]) {
             window.location.href = pages[screenId];
             return;
         }
      }

      // If we are already on the correct page (or it's a local screen), just do the standard local DOM toggle:
      var main = document.getElementById('mainArea');
      var screens = main ? main.querySelectorAll('.screen') : document.querySelectorAll('.screen');
      for (var i = 0; i < screens.length; i++) screens[i].classList.remove('active');
      var scr = document.getElementById('s-' + screenId);
      if (scr) {
        scr.classList.add('active');
      } else {
        var dashScr = document.getElementById('s-dashboard');
        if (dashScr) dashScr.classList.add('active');
      }
      var navItems = document.querySelectorAll('.nav-item');
      for (var j = 0; j < navItems.length; j++) navItems[j].classList.remove('active');
      if (navEl && navEl.classList) navEl.classList.add('active');
      else {
        var match = document.querySelector('.nav-item[data-screen="' + screenId + '"]');
        if (match) match.classList.add('active');
      }
      var sidebar = document.getElementById('sidebar');
      if (sidebar && main) {
        if (['welcome', 'login', 'onboarding'].indexOf(screenId) >= 0) {
          sidebar.style.display = 'none';
          main.style.marginLeft = '0';
        } else {
          sidebar.style.display = 'flex';
          main.style.marginLeft = 'var(--sidebar)';
        }
      }
      window.scrollTo(0, 0);
    }"""

old_go_regex = re.compile(r"    function go\(screenId, navEl\) \{.*?\n      window\.scrollTo\(0, 0\);\n    \}", re.DOTALL)

for f in html_files:
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    if old_go_regex.search(content):
        content = old_go_regex.sub(new_go.replace('\\', '\\\\'), content)
        with open(f, 'w', encoding='utf-8') as file:
            file.write(content)
        print(f"Updated {f}")
    else:
        print(f"Could not find go function in {f}")
