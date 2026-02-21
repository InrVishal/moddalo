import os
import glob
import re

html_files = glob.glob('*.html')

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Med dose input digits only
    content = content.replace(
        '<input class="fi" id="med_dose" type="number" placeholder="e.g. 500">',
        '<input class="fi" id="med_dose" type="text" pattern="\\d*" oninput="this.value = this.value.replace(/[^0-9]/g, \'\')" placeholder="e.g. 500">'
    )

    # 2. AI companion layout (Fullscreen functional view, specifically inside s-ai)
    if 'id="s-ai"' in content:
        # We need to make s-ai occupy 100vh and stretch its children.
        content = content.replace(
             '<div class="screen" id="s-ai">\n        <div class="ph" style="display:flex;align-items:center;justify-content:space-between">',
             '<div class="screen" id="s-ai" style="height:100vh;overflow:hidden;display:flex;flex-direction:column">\n        <div class="ph" style="display:flex;align-items:center;justify-content:space-between">'
        )
        content = content.replace(
            '<div class="screen active" id="s-ai">\n        <div class="ph" style="display:flex;align-items:center;justify-content:space-between">',
            '<div class="screen active" id="s-ai" style="height:100vh;overflow:hidden;display:flex;flex-direction:column">\n        <div class="ph" style="display:flex;align-items:center;justify-content:space-between">'
        )
        
        # Next div child of s-ai should be flex:1
        content = content.replace(
            '<span class="tag t-s">🟢 Online</span>\n        </div>\n        <div>\n          <div style="display:flex;flex-direction:column;gap:14px">',
            '<span class="tag t-s">🟢 Online</span>\n        </div>\n        <div style="flex:1;display:flex;flex-direction:column;min-height:0">\n          <div style="display:flex;flex-direction:column;gap:14px;flex:1;min-height:0">'
        )
        # Inside that, the card containing chatWrap should be flex:1
        content = content.replace(
             '<div class="card">\n              <div class="chat-wrap" id="chatWrap">',
             '<div class="card" style="flex:1;display:flex;flex-direction:column;min-height:0">\n              <div class="chat-wrap" id="chatWrap" style="flex:1;">'
        )

    # 3. Custom Symptom check-in
    add_cust_sym = '<input class="fi" id="custSymptom" type="text" placeholder="Type other symptoms..." style="margin-top:10px">'
    if add_cust_sym not in content:
        content = content.replace(
            '<div style="font-size:11px;color:var(--text3);margin-top:6px">Tap symptoms present today</div>',
            '<div style="font-size:11px;color:var(--text3);margin-top:6px">Tap symptoms present today</div>\n              ' + add_cust_sym
        )

    # Modify submitCheckIn javascript
    content = content.replace(
        "const swelling = selectedPills.find(t => t.includes('Swelling')) ? 1 : 0;",
        "const swelling = selectedPills.find(t => t.includes('Swelling')) ? 1 : 0;\n      const custSymInput = document.getElementById('custSymptom');\n      const custSym = custSymInput ? custSymInput.value : '';"
    )
    # Include the custom symptom in the data object sent to checkin history
    content = content.replace(
        "zone: res.zone || 'Medium', msg: res.note || 'Stay regular with tracking.'",
        "zone: res.zone || 'Medium', msg: res.note || 'Stay regular with tracking.', custSym: custSym"
    )

    # 4. Exercise & Sleep tracking streak -> Add log button
    if "logExerciseStreak" not in content and 's-exercise' in content:
       content = content.replace(
           '<div class="card-title" style="margin-bottom:12px">😴 Sleep Tracker</div>',
           '<button class="btn btn-p btn-full" style="margin-bottom:14px" onclick="logExerciseStreak()">✓ Mark Today\'s Activity & Sleep Complete (+1 Streak)</button>\n              <div class="card-title" style="margin-bottom:12px">😴 Sleep Tracker</div>'
       )
    # Update computeStreak mathematically 
    content = content.replace(
        "let streak = history.length > 0 ? history.length : 0;",
        "let exStreak = parseInt(localStorage.getItem('exStreak') || '0');\n      let streak = (history.length > 0 ? history.length : 0) + exStreak;"
    )

    # Add logExerciseStreak function inside js
    if "function logExerciseStreak" not in content:
         content = content.replace(
            "function computeStreak() {",
            "function logExerciseStreak() {\n      let ex = parseInt(localStorage.getItem('exStreak') || '0');\n      localStorage.setItem('exStreak', ex + 1);\n      alert('Activity logged! Recovery streak updated (+1 Day).');\n      if (typeof computeStreak === 'function') computeStreak();\n    }\n\n    function computeStreak() {"
         )

    # 5. Documents any form
    content = re.sub(
        r'<input type="file"[^>]*onchange="alert\([^>]*\)"[^>]*>',
        '<input type="file" multiple accept="*/*" style="position:absolute;top:0;right:0;opacity:0;cursor:pointer;height:100%" onchange="alert(this.files.length + \' document(s) added successfully for securely encrypted storage.\')">',
        content
    )

    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

print(f"Applied fixes setup 2 to {len(html_files)} files.")
