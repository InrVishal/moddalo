import os
import glob
import re

html_files = glob.glob('*.html')

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove Mental Health
    # <a class="nav-item" href="mental.html"><span class="nav-icon">🧘</span>Mental Health</a>
    content = re.sub(r'<a[^>]*href=["\']mental\.html["\'][^>]*>.*?</a>', '', content, flags=re.DOTALL)
    
    # 2. Inject localStorage dashboard risk loader before closing body tag
    loader_script = """
    <script>
    document.addEventListener('DOMContentLoaded', () => { 
        const history = JSON.parse(localStorage.getItem('checkinHistory') || '[]');
        if (history.length > 0) {
            const latest = history[0]; // first element is newest
            
            const scoreEl = document.getElementById('dashRiskScore');
            const zoneEl = document.getElementById('dashRiskZone');
            const msgEl = document.getElementById('dashRiskMsg');
            
            if (scoreEl && zoneEl && msgEl) {
                scoreEl.textContent = latest.score + '%';
                zoneEl.textContent = latest.zone + ' Risk';
                zoneEl.className = 'tag ' + (latest.zone === 'High' ? 't-r' : latest.zone === 'Medium' ? 't-w' : 't-s');
                msgEl.innerHTML = `<strong>AI Insight:</strong> ${latest.msg}`;
            }
        }
        
        if (typeof renderHistory === 'function') {
            renderHistory();
        }
    });
    </script>
    </body>
    """
    
    # Remove any existing injected script to avoid duplicates
    content = re.sub(r'<script>\s*document\.addEventListener\(\'DOMContentLoaded\', \(\) => \{\s*const history = JSON\.parse.*?</body>', '</body>', content, flags=re.DOTALL)
    
    content = content.replace('</body>', loader_script)

    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

print(f"Applied fixes to {len(html_files)} files.")
