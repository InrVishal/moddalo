"""
Extract clean <script> block from index.html and inject it into checkin.html,
then patch the submitCheckIn function to use null-safe dashboard element updates.
"""
import re

# ── Read source (index.html has clean JS) ──────────────────────────────────
with open('index.html', 'r', encoding='utf-8') as f:
    src = f.read()

# ── Read target ─────────────────────────────────────────────────────────────
with open('checkin.html', 'r', encoding='utf-8') as f:
    target = f.read()

# ── Extract the <script> block from index.html ──────────────────────────────
script_match = re.search(r'(<script>)(.*?)(</script>\s*</body>)', src, re.DOTALL)
if not script_match:
    print("ERROR: Could not find <script> block in index.html")
    exit(1)

clean_script_content = script_match.group(2)

# ── Patch 1: In the clean JS, fix the init section so it points to 'checkin' ──
clean_script_content = clean_script_content.replace(
    "window.addEventListener('load', () => { if(typeof go === 'function') go('dashboard'); });",
    "window.addEventListener('load', () => { if(typeof go === 'function') go('checkin'); });"
)
# Also remove any other go() auto-opens that don't match checkin
clean_script_content = re.sub(
    r"window\.addEventListener\('load',\s*\(\)\s*=>\s*\{[^}]*go\('(?!checkin)[^']*'\)[^}]*\}\s*\);",
    "",
    clean_script_content
)

# ── Patch 2: Fix submitCheckIn to null-check dashboard elements ──────────────
old_dash_update = """        const json = await res.json();

        // Update the dashboard AI risk card
        const scoreEl = document.getElementById('dashRiskScore');
        const zoneEl = document.getElementById('dashRiskZone');
        const msgEl = document.getElementById('dashRiskMsg');

        // Set text and basic styling
        zoneEl.textContent = json.zone + " Risk";
        msgEl.innerHTML = `<strong>AI Insight:</strong> ${json.message}`;

        // Apply styling based on zone
        zoneEl.className = 'tag ' + (json.zone === 'High' ? 't-r' : json.zone === 'Medium' ? 't-w' : 't-s');

        // Animate the score counting up
        let startTimestamp = null;
        const duration = 1200; // ms
        const target = json.risk_percentage;

        const step = (timestamp) => {
          if (!startTimestamp) startTimestamp = timestamp;
          const progress = Math.min((timestamp - startTimestamp) / duration, 1);
          // easeOutQuart
          const ease = 1 - Math.pow(1 - progress, 4);
          scoreEl.textContent = Math.floor(ease * target) + '%';
          if (progress < 1) {
            window.requestAnimationFrame(step);
          }
        };
        window.requestAnimationFrame(step);"""

new_dash_update = """        const json = await res.json();

        // Save to localStorage so dashboard can read it when navigated to
        localStorage.setItem('lastRiskResult', JSON.stringify({
          zone: json.zone,
          risk_percentage: json.risk_percentage,
          message: json.message
        }));

        // Update dashboard elements if present (null-safe for other pages)
        const scoreEl = document.getElementById('dashRiskScore');
        const zoneEl = document.getElementById('dashRiskZone');
        const msgEl = document.getElementById('dashRiskMsg');
        if (zoneEl) zoneEl.textContent = json.zone + " Risk";
        if (msgEl) msgEl.innerHTML = `<strong>AI Insight:</strong> ${json.message}`;
        if (zoneEl) zoneEl.className = 'tag ' + (json.zone === 'High' ? 't-r' : json.zone === 'Medium' ? 't-w' : 't-s');
        if (scoreEl) {
          let startTimestamp = null;
          const duration = 1200;
          const target = json.risk_percentage;
          const step = (ts) => {
            if (!startTimestamp) startTimestamp = ts;
            const ease = 1 - Math.pow(1 - Math.min((ts - startTimestamp) / duration, 1), 4);
            scoreEl.textContent = Math.floor(ease * target) + '%';
            if ((ts - startTimestamp) < duration) window.requestAnimationFrame(step);
          };
          window.requestAnimationFrame(step);
        }"""

if old_dash_update in clean_script_content:
    clean_script_content = clean_script_content.replace(old_dash_update, new_dash_update)
    print("Patched submitCheckIn null-safe update.")
else:
    print("WARNING: Could not find exact submitCheckIn block to patch — applying post-hoc.")
    # Try to find and replace just the dangerous null-dereference lines
    clean_script_content = clean_script_content.replace(
        "zoneEl.textContent = json.zone",
        "if (zoneEl) zoneEl.textContent = json.zone"
    ).replace(
        "msgEl.innerHTML = `<strong>AI Insight:</strong>",
        "if (msgEl) msgEl.innerHTML = `<strong>AI Insight:</strong>"
    ).replace(
        "zoneEl.className = 'tag '",
        "if (zoneEl) zoneEl.className = 'tag '"
    )

# ── Replace the <script> block in checkin.html ───────────────────────────────
target_script = re.search(r'(<script>)(.*?)(</script>\s*</body>)', target, re.DOTALL)
if not target_script:
    print("ERROR: Could not find <script> block in checkin.html")
    exit(1)

new_target = (
    target[:target_script.start()] +
    '<script>' + clean_script_content + '</script>\n</body>'
)

# Close the file properly
if '</html>' in target:
    new_target += '\n</html>'

with open('checkin.html', 'w', encoding='utf-8') as f:
    f.write(new_target)

print("checkin.html script block replaced with clean version from index.html.")
print("Done.")
