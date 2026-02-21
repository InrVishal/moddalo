
    // ─── STATE ───
    let isDark = false;
    let curUser = { name: 'Priya Rao', condition: 'Knee Replacement', day: 12, img: 'https://images.unsplash.com/photo-1531123897727-8f129e1688ce?w=100&h=100&fit=crop&crop=face', initials: 'PR' };
    let medications = [
      { name: 'Amoxicillin 500mg', dose: '1 tab after food', time: '2:00 PM', color: 'var(--blue-d)' },
      { name: 'Ibuprofen 400mg', dose: '1 tab after food', time: '8:00 PM', color: 'var(--blue-d)' },
      { name: 'Calcium 500mg', dose: 'With milk', time: '9:00 PM', color: 'var(--lav-d)' }
    ];
    let breathInterval = null;
    let breathPhaseIdx = 0;
    const breathPhases = ['Breathe In... (4)', 'Hold your breath (7)', 'Exhale slowly... (8)'];

    
    function restoreRisk() {
      try {
        const saved = localStorage.getItem('lastRiskResult');
        if (!saved) return;
        const r = JSON.parse(saved);
        const scoreEl = document.getElementById('dashRiskScore');
        const zoneEl  = document.getElementById('dashRiskZone');
        const msgEl   = document.getElementById('dashRiskMsg');
        if (scoreEl) scoreEl.textContent = r.risk_percentage + '%';
        if (zoneEl)  { 
          zoneEl.textContent = r.zone + ' Risk'; 
          zoneEl.className = 'tag ' + (r.zone === 'High' ? 't-r' : r.zone === 'Medium' ? 't-w' : 't-s'); 
        }
        if (msgEl) msgEl.innerHTML = `<strong>AI Insight:</strong> ${r.message}`;
      } catch(e) { console.error("Error restoring risk:", e); }
    }
    
    // ─── NAVIGATION ───
    function go(screenId, navEl) {
      document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
      const scr = document.getElementById('s-' + screenId);
      if (scr) scr.classList.add('active');
      if (screenId === 'history') renderHistory();
      if (screenId === 'dashboard') restoreRisk();

      document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
      if (navEl) navEl.classList.add('active');
      else {
        document.querySelectorAll('.nav-item').forEach(n => {
          if (n.getAttribute('onclick') && n.getAttribute('onclick').includes("'" + screenId + "'")) n.classList.add('active');
        });
      }

      const noSidebar = ['welcome', 'login', 'onboarding'];
      const sidebar = document.getElementById('sidebar');
      const main = document.getElementById('mainArea');
      if (noSidebar.includes(screenId)) {
        sidebar.style.display = 'none';
        main.style.marginLeft = '0';
      } else {
        sidebar.style.display = 'flex';
        main.style.marginLeft = 'var(--sidebar)';
      }
      window.scrollTo(0, 0);
    }

    // ─── DARK MODE ───
    function toggleDark() {
      isDark = !isDark;
      document.body.classList.toggle('dark', isDark);
      ['dTog', 'sTog'].forEach(id => { const el = document.getElementById(id); if (el) el.classList.toggle('on', isDark); });
    }

    // ─── AUTH ───
    function selectProfile(name, condition, key) {
      document.querySelectorAll('#profileGrid > div').forEach(c => c.style.border = '1px solid var(--border)');
      event.currentTarget.style.border = '2px solid var(--blue-d)';
      curUser = {
        name, condition, day: key === 'priya' ? 12 : 7,
        img: key === 'priya' ? 'https://images.unsplash.com/photo-1531123897727-8f129e1688ce?w=100&h=100&fit=crop&crop=face' : 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop&crop=face',
        initials: key === 'priya' ? 'PR' : 'AS'
      };
    }

    function addNewProfile() {
      // Simple prompt demo
      const name = prompt('Enter your full name:');
      const cond = prompt('Enter your surgery/condition:');
      if (name && cond) { curUser = { name, condition: cond, day: 1, img: '', initials: name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) }; }
    }

    function doLogin() {
      updateUserUI();
      go('dashboard');
    }

    function updateUserUI() {
      document.getElementById('sidebarName').textContent = curUser.name;
      document.getElementById('sidebarStatus').textContent = `Day ${curUser.day} · ${curUser.condition}`;
      document.getElementById('dashGreeting').textContent = `Good morning, ${curUser.name.split(' ')[0]} 🌸`;
      document.getElementById('dashSub').textContent = `Day ${curUser.day} · ${curUser.condition} · You're making steady progress`;
      document.getElementById('drPatName').textContent = curUser.name;
      const avaImg = document.querySelector('.user-card .ava');
      const avaFb = document.getElementById('avaFallback');
      if (curUser.img) { if (avaImg) { avaImg.src = curUser.img; avaImg.style.display = 'block'; } if (avaFb) avaFb.style.display = 'none'; }
      else { if (avaImg) avaImg.style.display = 'none'; if (avaFb) { avaFb.style.display = 'flex'; avaFb.textContent = curUser.initials; } }
    }

    // ─── LANGUAGE ───
    function selectLang(el, lang) {
      document.querySelectorAll('.lc').forEach(c => c.classList.remove('sel'));
      el.classList.add('sel');
      document.getElementById('curLang').textContent = lang;
      applyLang(lang);
    }

    function applyLang(lang) {
      document.getElementById('curLang').textContent = lang;
      // Demo language feedback
      if (lang !== 'English') {
        const msgs = {
          'हिन्दी': 'भाषा हिन्दी में बदल दी गई है', 'বাংলা': 'ভাষা বাংলায় পরিবর্তন করা হয়েছে',
          'తెలుగు': 'భాష తెలుగులో మార్చబడింది', 'தமிழ்': 'மொழி தமிழில் மாற்றப்பட்டது'
        };
        const msg = msgs[lang] || `Language changed to ${lang} (full translation in production)`;
        showToast('🌐 ' + msg);
      }
      closeModal('langModal');
    }

    function openModal(id) { document.getElementById(id).classList.add('open'); }
    function closeModal(id) { document.getElementById(id).classList.remove('open'); }

    // ─── MEDICATIONS ───
    function openMedModal() { openModal('addMedModal'); }
    function closeMedModal() { closeModal('addMedModal'); }

    function addMedication() {
      const name = document.getElementById('med_name').value.trim();
      const dose = document.getElementById('med_dose').value.trim();
      const freq = document.getElementById('med_freq').value;
      const time = document.getElementById('med_time').value;
      const dur = document.getElementById('med_dur').value;
      const note = document.getElementById('med_note').value;
      if (!name) { alert('Please enter medication name'); return; }
      const med = { name: `${name} ${dose}`.trim(), dose: `${freq}${dur ? ' · ' + dur : ''}${note ? ' · ' + note : ''}`, time, color: 'var(--blue-d)' };
      medications.push(med);
      renderMeds();
      closeModal('addMedModal');
      ['med_name', 'med_dose', 'med_dur', 'med_note'].forEach(id => document.getElementById(id).value = '');
      document.getElementById('med_time').value = '08:00';
      showToast('💊 ' + med.name + ' added!');
    }

    function renderMeds() {
      const lists = ['dashMedList', 'onboardMeds'];
      lists.forEach(listId => {
        const el = document.getElementById(listId);
        if (!el) return;
        el.innerHTML = medications.map((m, i) => `
      <div class="med-item" style="border-left-color:${m.color}">
        <span style="font-size:20px">💊</span>
        <div><div class="med-name">${m.name}</div><div class="med-dose">${m.dose}</div></div>
        ${m.time ? `<div class="med-time">${m.time}</div>` : ''}
        <div class="med-chk" onclick="this.classList.toggle('done')">✓</div>
      </div>`).join('');
      });
    }

    // ─── TOAST ───
    function showToast(msg) {
      let toast = document.getElementById('toast');
      if (!toast) { toast = document.createElement('div'); toast.id = 'toast'; toast.style.cssText = 'position:fixed;bottom:24px;right:24px;background:var(--surface);border:1px solid var(--border);border-radius:var(--r1);padding:12px 18px;font-size:13.5px;font-weight:600;box-shadow:var(--sh2);z-index:999;animation:fadeUp .3s ease;max-width:320px;transition:opacity .3s'; document.body.appendChild(toast); }
      toast.textContent = msg;
      toast.style.opacity = '1';
      setTimeout(() => toast.style.opacity = '0', 3000);
    }

    // ─── MOOD ───
    function selectMood(el) {
      document.querySelectorAll('.mood-btn').forEach(b => b.classList.remove('sel'));
      el.classList.add('sel');
    }

    // ─── BREATHING ───
    function toggleBreath(btn) {
      const circle = document.getElementById('breathCirc');
      const label = document.getElementById('breathLbl');
      if (breathInterval) {
        clearInterval(breathInterval);
        breathInterval = null;
        btn.textContent = '▶ Start';
        circle.style.animation = '';
        label.textContent = 'Ready to begin';
      } else {
        btn.textContent = '⏹ Stop';
        circle.style.animation = 'breathe 4s ease-in-out infinite';
        breathPhaseIdx = 0;
        label.textContent = breathPhases[0];
        breathInterval = setInterval(() => {
          breathPhaseIdx = (breathPhaseIdx + 1) % 3;
          label.textContent = breathPhases[breathPhaseIdx];
        }, 4000);
      }
    }

    // ─── CHAT ───
    function sendChat() {
      const input = document.getElementById('chatIn');
      const val = input.value.trim();
      if (!val) return;
      const wrap = document.getElementById('chatWrap');
      const userDiv = document.createElement('div');
      userDiv.style.alignSelf = 'flex-end';
      userDiv.innerHTML = `<div class="bubble b-user">${val}</div>`;
      wrap.appendChild(userDiv);
      input.value = '';

      // YouTube suggestion logic
      const ytQuery = val.toLowerCase().includes('exercise') || val.toLowerCase().includes('walk') || val.toLowerCase().includes('physio')
        ? `https://www.youtube.com/results?search_query=knee+replacement+${encodeURIComponent(val)}`
        : `https://www.youtube.com/results?search_query=post+surgery+recovery+${encodeURIComponent(val)}`;

      setTimeout(() => {
        const aiDiv = document.createElement('div');
        aiDiv.innerHTML = `<div class="b-sender">🌿 Aara</div><div class="bubble b-ai">Thank you for sharing that, ${curUser.name.split(' ')[0]}. Based on your Day ${curUser.day} ${curUser.condition} recovery, I'm here to help. 💙<br><br>I've found some relevant videos for your query. <a href="${ytQuery}" target="_blank" style="color:var(--blue-d);font-weight:600">▶ Watch on YouTube →</a></div>`;
        wrap.appendChild(aiDiv);
        wrap.scrollTop = wrap.scrollHeight;
      }, 800);
      wrap.scrollTop = wrap.scrollHeight;
    }

    function setQ(q) { document.getElementById('chatIn').value = q; }
    function setAIQuery(q) { setTimeout(() => { document.getElementById('chatIn').value = q; }, 200); }

    function searchYT() {
      const q = document.getElementById('ytSearch').value;
      if (!q) return;
      window.open(`https://www.youtube.com/results?search_query=${encodeURIComponent(q)}+recovery+medical`, '_blank');
    }

    function setQDiet(q) { document.getElementById('chatInDiet').value = q; }
    function setQTherapy(q) { document.getElementById('chatInTherapy').value = q; }

    async function sendAppChat(type, endpoint) {
      const inputId = type === 'diet' ? 'chatInDiet' : 'chatInTherapy';
      const wrapId = type === 'diet' ? 'chatWrapDiet' : 'chatWrapTherapy';
      const botName = type === 'diet' ? '🍏 Nutrition Bot' : '🛋️ Therapy Bot';

      const input = document.getElementById(inputId);
      const val = input.value.trim();
      if (!val) return;

      const wrap = document.getElementById(wrapId);
      const userDiv = document.createElement('div');
      userDiv.style.alignSelf = 'flex-end';
      userDiv.innerHTML = `<div class="bubble b-user">${val}</div>`;
      wrap.appendChild(userDiv);
      input.value = '';
      wrap.scrollTop = wrap.scrollHeight;

      // Add a loading indicator
      const loadDiv = document.createElement('div');
      loadDiv.innerHTML = `<div class="b-sender">${botName}</div><div class="bubble b-ai" style="opacity:0.7">Thinking...</div>`;
      wrap.appendChild(loadDiv);
      wrap.scrollTop = wrap.scrollHeight;

      try {
        const res = await fetch(`http://localhost:5000/api/chat/${endpoint}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: val, condition: curUser.condition, day: curUser.day })
        });

        const data = await res.json();
        const reply = data.reply || "Sorry, I'm having trouble connecting to my brain right now. Try again later!";

        // Convert some basic markdown to HTML for bolding/newlines if Gemini returns it
        const formattedReply = reply.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br>');

        wrap.removeChild(loadDiv);
        const aiDiv = document.createElement('div');
        aiDiv.innerHTML = `<div class="b-sender">${botName}</div><div class="bubble b-ai">${formattedReply}</div>`;
        wrap.appendChild(aiDiv);
        wrap.scrollTop = wrap.scrollHeight;
      } catch (err) {
        wrap.removeChild(loadDiv);
        const aiDiv = document.createElement('div');
        aiDiv.innerHTML = `<div class="b-sender">${botName}</div><div class="bubble b-ai" style="color:red">Connection error. Is the Flask backend running?</div>`;
        wrap.appendChild(aiDiv);
        wrap.scrollTop = wrap.scrollHeight;
      }
    }

    function sendDietChat() { sendAppChat('diet', 'diet'); }
    function sendTherapyChat() { sendAppChat('therapy', 'therapy'); }

    // ─── GAMIFICATION ───
    let totalPoints = 1240;
    let taskDoneCount = 3;
    const taskTotal = 5;

    function toggleTask(el, pts) {
      const wasDone = el.classList.contains('done');
      el.classList.toggle('done');
      const chk = el.querySelector('.task-chk');
      const badge = el.querySelector('.tag');
      if (!wasDone) {
        chk.textContent = '✓';
        if (badge) { badge.className = 'tag t-s'; badge.textContent = 'Done'; }
        totalPoints += pts;
        taskDoneCount = Math.min(taskDoneCount + 1, taskTotal);
        showToast(`⭐ +${pts} points earned!`);
      } else {
        chk.textContent = '';
        if (badge) { badge.className = 'tag t-w'; badge.textContent = 'Pending'; }
        totalPoints -= pts;
        taskDoneCount = Math.max(taskDoneCount - 1, 0);
      }
      document.getElementById('taskCompletion').textContent = `${taskDoneCount} / ${taskTotal} tasks done (${Math.round(taskDoneCount / taskTotal * 100)}%)`;
    }

    // ─── LANG MODAL ───
    function openLangModal() { openModal('langModal'); }

    // ─── BREATHING CSS ───
    const breathStyle = document.createElement('style');
    breathStyle.textContent = `@keyframes breathe { 0%,100%{transform:scale(1);opacity:.75} 50%{transform:scale(1.3);opacity:1} }
.stat-pill{display:flex;align-items:center;gap:8px;padding:10px 12px;background:var(--surface2);border-radius:var(--r1);margin-bottom:7px;}`;
    document.head.appendChild(breathStyle);

    // ─── INIT ───
    updateUserUI();
    renderMeds();
    
    // Auto-open screen based on filename
    let pathname = window.location.pathname;
    let pageName = pathname.substring(pathname.lastIndexOf('/') + 1).replace('.html', '');
    
    let pathScreenMap = {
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
    
    // Fallback if that screen doesn't exist for some reason
    if (!document.getElementById('s-' + targetScreen)) {
       targetScreen = 'dashboard';
    }
    
    go(targetScreen);



    // ─── DAILY CHECK-IN API ───
    async function submitCheckIn() {
      // Grab values from the UI where possible, defaulting otherwise
      const pain_level = parseInt(document.getElementById('ci_p').textContent, 10) || 4;
      const sleep_hours = parseFloat(document.getElementById('ci_sl').textContent) || 6.5;
      const energy = parseInt(document.getElementById('ci_e').textContent, 10) || 6;
      let fatigue = 10 - energy; // Inverse of energy

      // Check symptoms visually selected
      const selectedPills = Array.from(document.querySelectorAll('.sel-sym')).map(el => el.textContent.trim());

      const swelling = selectedPills.find(t => t.includes('Swelling')) ? 1 : 0;
      const custSymInput = document.getElementById('custSymptom');
      const custSym = custSymInput ? custSymInput.value : '';

      // Dynamic Vitals based on true visual selection
      let temperature = 98.6;
      if (selectedPills.find(t => t.includes('Fever'))) temperature = 101.5;

      let appetite = 5;
      if (selectedPills.find(t => t.includes('Nausea'))) appetite = 1;

      let sbp = 120;
      if (selectedPills.find(t => t.includes('Dizziness'))) sbp = 85;

      if (selectedPills.find(t => t.includes('Fatigue'))) fatigue = 9;

      // The rest are mocked as they lack exact UI inputs in this mock
      const heart_rate = temperature > 100.0 ? 105 : 72;
      const mobility_score = 7;
      const medication_adherence = 1; // 100%
      const days_since_discharge = curUser.day || 12;

      const data = {
        pain_level,
        temperature,
        heart_rate,
        sbp,
        sleep_hours,
        fatigue,
        appetite,
        mobility_score,
        swelling,
        medication_adherence,
        days_since_discharge
      };

      try {
        const res = await fetch("http://localhost:5000/predict-risk", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(data)
        });

        if (!res.ok) {
          throw new Error("Failed to contact predict service");
        }

        const json = await res.json();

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
        if (zoneEl) if (zoneEl) zoneEl.textContent = json.zone + " Risk";
        if (msgEl) if (msgEl) msgEl.innerHTML = `<strong>AI Insight:</strong> ${json.message}`;
        if (zoneEl) if (zoneEl) zoneEl.className = 'tag ' + (json.zone === 'High' ? 't-r' : json.zone === 'Medium' ? 't-w' : 't-s');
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
        }

        // Save History
        saveHistoryLocally(data, json);

        // Build Premium Modal Result
        const overlay = document.createElement('div');
        overlay.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.5);backdrop-filter:blur(8px);z-index:9999;display:flex;align-items:center;justify-content:center;opacity:0;transition:opacity 0.4s ease;';

        const zoneColor = json.zone === 'High' ? 'var(--peach)' : json.zone === 'Medium' ? '#fde047' : 'var(--sage)';
        const glowColor = json.zone === 'High' ? 'rgba(242, 196, 160, 0.6)' : json.zone === 'Medium' ? 'rgba(253, 224, 71, 0.4)' : 'rgba(168, 197, 160, 0.5)';

        const modal = document.createElement('div');
        modal.style.cssText = `background:var(--surface);width:90%;max-width:380px;border-radius:24px;padding:32px;box-shadow:0 24px 60px rgba(0,0,0,0.15), 0 0 50px ${glowColor};transform:scale(0.85) translateY(30px);transition:all 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275);text-align:center;position:relative;overflow:hidden;`;

        modal.innerHTML = `
          <div style="position:absolute;top:0;left:0;width:100%;height:6px;background:${zoneColor};"></div>
          <div style="font-size:54px;margin-bottom:12px;filter:drop-shadow(0 4px 10px rgba(0,0,0,0.1));">${json.zone === 'High' ? '🚨' : json.zone === 'Medium' ? '⚠️' : '🎉'}</div>
          <h2 style="font-family:var(--fd);font-size:24px;font-weight:600;color:var(--text1);margin-bottom:8px;">Risk Assessment</h2>
          <div style="font-size:13px;color:var(--text3);margin-bottom:28px;">Powered by Revora AI</div>
          
          <div style="display:flex;justify-content:center;gap:24px;margin-bottom:28px;background:var(--surface2);padding:14px;border-radius:20px;">
            <div style="text-align:center;">
              <div style="font-size:38px;font-weight:700;color:var(--text1);line-height:1;">${json.risk_percentage}%</div>
              <div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:var(--text2);margin-top:6px;">Calculated</div>
            </div>
            <div style="width:1px;background:var(--border);"></div>
            <div style="text-align:center;display:flex;flex-direction:column;justify-content:center;">
              <span class="tag" style="background:${zoneColor};color:#000;font-size:14px;font-weight:700;padding:8px 14px;border-radius:12px;box-shadow:0 4px 12px ${glowColor};">${json.zone} Zone</span>
            </div>
          </div>
          
          <div style="background:var(--surface2);padding:16px;border-radius:16px;font-size:14px;color:var(--text2);line-height:1.6;margin-bottom:28px;text-align:left;border-left:4px solid ${zoneColor};">
            <strong>Insight:</strong> ${json.message}
          </div>
          
          <button id="modalOkBtn" style="width:100%;background:linear-gradient(135deg, var(--sui-blue, #5B9FB8), var(--sui-lav, #8B72CC));color:#fff;font-family:var(--fb);font-size:16px;padding:16px;border-radius:16px;border:none;cursor:pointer;font-weight:600;box-shadow:0 8px 20px rgba(91, 159, 184, 0.4);transition:transform 0.2s;">View Dashboard →</button>
        `;

        overlay.appendChild(modal);
        document.body.appendChild(overlay);

        // Trigger animations
        requestAnimationFrame(() => {
          overlay.style.opacity = '1';
          modal.style.transform = 'scale(1) translateY(0)';
        });

        document.getElementById('modalOkBtn').addEventListener('click', () => {
          overlay.style.opacity = '0';
          modal.style.transform = 'scale(0.85) translateY(30px)';
          setTimeout(() => {
            document.body.removeChild(overlay);
            go('dashboard');
            window.scrollTo({ top: 0, behavior: 'smooth' });
            showToast("Check-in saved to ML History!");
          }, 400);
        });
      } catch (e) {
        console.error(e);
        alert("Could not save check-in. Make sure the Flask backend is running on localhost:5000");
      }
    }

    function saveHistoryLocally(data, json) {
      let history = JSON.parse(localStorage.getItem('checkinHistory') || '[]');
      const entry = {
        date: new Date().toLocaleDateString() + ' ' + new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        pain: data.pain_level,
        sleep: data.sleep_hours,
        energy: 10 - data.fatigue,
        score: json.risk_percentage,
        zone: json.zone,
        msg: json.message
      };
      // add to beginning of array
      history.unshift(entry);
      localStorage.setItem('checkinHistory', JSON.stringify(history));
    }

    function renderHistory() {
      const container = document.getElementById('historyContainer');
      if (!container) return; // Not on the history screen

      const history = JSON.parse(localStorage.getItem('checkinHistory') || '[]');
      if (history.length === 0) {
        container.innerHTML = `<div style="color:var(--text3);font-size:14px;text-align:center;padding:40px 0;">No check-ins found. Submit a daily check-in to see your history!</div>`;
        return;
      }

      container.innerHTML = history.map(h => {
        const zoneColor = h.zone === 'High' ? 'var(--peach)' : h.zone === 'Medium' ? '#fde047' : 'var(--sage)';
        return `
          <div style="background:var(--surface2); border: 1px solid var(--border); border-radius:var(--r1); padding:16px;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <div style="font-weight:600;font-size:14.5px;">${h.date}</div>
              <div class="tag" style="background:${zoneColor}; color:#000;">${h.zone} Risk · ${h.score}%</div>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:12px;">
              <div style="font-size:12px;color:var(--text2)"><strong>Pain:</strong> ${h.pain}/10</div>
              <div style="font-size:12px;color:var(--text2)"><strong>Sleep:</strong> ${h.sleep}h</div>
              <div style="font-size:12px;color:var(--text2)"><strong>Energy:</strong> ${h.energy}/10</div>
            </div>
            <div style="font-size:12.5px;color:var(--text2);background:var(--surface);padding:10px;border-radius:6px;border-left:3px solid ${zoneColor};">
              <strong>🤖 AI Insight:</strong> ${h.msg}
            </div>
          </div>
        `;
      }).join('');
    }

    document.addEventListener('DOMContentLoaded', () => {
      renderHistory();
    });


    // ─── AI VISION CLINIC (Mediapipe Pose) ───
    let poseAI = null;
    let cameraAI = null;
    let repCount = 0;
    let stage = "down"; // up or down

    function calculateAngle(a, b, c) {
      const radians = Math.atan2(c.y - b.y, c.x - b.x) - Math.atan2(a.y - b.y, a.x - b.x);
      let angle = Math.abs(radians * 180.0 / Math.PI);
      if (angle > 180.0) angle = 360 - angle;
      return angle;
    }

    function onPoseResults(results) {
      const canvasElement = document.getElementById('output_canvas');
      const canvasCtx = canvasElement.getContext('2d');
      canvasCtx.save();
      canvasCtx.clearRect(0, 0, canvasElement.width, canvasElement.height);

      // Draw video frame
      canvasCtx.drawImage(results.image, 0, 0, canvasElement.width, canvasElement.height);

      if (results.poseLandmarks) {
        // Draw skeleton
        drawConnectors(canvasCtx, results.poseLandmarks, POSE_CONNECTIONS, { color: '#ffffff', lineWidth: 4 });
        drawLandmarks(canvasCtx, results.poseLandmarks, { color: '#8B72CC', lineWidth: 2, radius: 4 });

        // Track Left Elbow (Landmarks 11=Shoulder, 13=Elbow, 15=Wrist)
        const shoulder = results.poseLandmarks[11];
        const elbow = results.poseLandmarks[13];
        const wrist = results.poseLandmarks[15];

        if (shoulder && elbow && wrist && shoulder.visibility > 0.5 && elbow.visibility > 0.5) {
          const angle = calculateAngle(shoulder, elbow, wrist);

          // Update UI
          document.getElementById('angleUI').textContent = Math.round(angle) + "°";
          const barWidth = Math.min(100, Math.max(0, ((180 - angle) / 140) * 100));
          document.getElementById('angleBar').style.width = barWidth + "%";

          // Rep Counting Logic (Flex/Extend)
          if (angle > 150) {
            stage = "down";
            document.getElementById('aiFeedbackUI').innerHTML = "Good extension. Now curl your arm up.";
            document.getElementById('aiFeedbackUI').style.borderColor = "var(--sage)";
          }
          if (angle < 45 && stage === "down") {
            stage = "up";
            repCount++;
            document.getElementById('repCountUI').innerHTML = repCount + '<span style="font-size:18px; color:var(--text3);">/10</span>';
            document.getElementById('aiFeedbackUI').innerHTML = "Great rep! Slowly release.";
            document.getElementById('aiFeedbackUI').style.borderColor = "var(--lav-d)";

            if (repCount === 10) {
              showToast("⭐ +50 XP: Routine Completed!");
            }
          }
        } else {
          document.getElementById('aiFeedbackUI').innerHTML = "⚠️ Please ensure your arm (shoulder to wrist) is visible to the camera.";
          document.getElementById('aiFeedbackUI').style.borderColor = "var(--peach)";
        }
      }
      canvasCtx.restore();
    }

    function startVisionAI() {
      document.getElementById('startCamOverlay').style.display = 'none';
      const videoElement = document.getElementById('input_video');
      const canvasElement = document.getElementById('output_canvas');

      canvasElement.width = 640;
      canvasElement.height = 480;

      poseAI = new Pose({
        locateFile: (file) => {
          return `https://cdn.jsdelivr.net/npm/@mediapipe/pose/${file}`;
        }
      });

      poseAI.setOptions({
        modelComplexity: 1,
        smoothLandmarks: true,
        enableSegmentation: false,
        minDetectionConfidence: 0.5,
        minTrackingConfidence: 0.5
      });

      poseAI.onResults(onPoseResults);

      cameraAI = new Camera(videoElement, {
        onFrame: async () => {
          await poseAI.send({ image: videoElement });
        },
        width: 640,
        height: 480
      });

      cameraAI.start().then(() => {
        document.getElementById('camStatus').textContent = "🟢 Tracker Active";
      }).catch(err => {
        alert('Could not start camera. Please ensure you have granted camera permissions.');
        document.getElementById('startCamOverlay').style.display = 'flex';
      });
    }

    
  