import re

with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Add head tags for mediapipe
head_injection = """
  <!-- MediaPipe Pose -->
  <script src="https://cdn.jsdelivr.net/npm/@mediapipe/camera_utils/camera_utils.js" crossorigin="anonymous"></script>
  <script src="https://cdn.jsdelivr.net/npm/@mediapipe/control_utils/control_utils.js" crossorigin="anonymous"></script>
  <script src="https://cdn.jsdelivr.net/npm/@mediapipe/drawing_utils/drawing_utils.js" crossorigin="anonymous"></script>
  <script src="https://cdn.jsdelivr.net/npm/@mediapipe/pose/pose.js" crossorigin="anonymous"></script>
"""
if "MediaPipe Pose" not in html:
    html = html.replace("</head>", head_injection + "</head>")

# 2. Add Sidebar link
sidebar_link = '<a class="nav-item" href="vision.html"><span class="nav-icon">📷</span>AI PT Clinic<span class="nav-badge" style="background:var(--lav-d)">NEW</span></a>'
if sidebar_link not in html:
    html = html.replace('<div class="nav-sect">Wellness</div>', '<div class="nav-sect">Wellness</div>\n      ' + sidebar_link)

# 3. Add s-vision screen
screen_html = """
      <!-- ═══ AI VISION CLINIC ═══ -->
      <div class="screen" id="s-vision">
        <div class="ph" style="display:flex;align-items:center;justify-content:space-between">
          <div>
            <div class="pt">AI Motion Clinic 📷</div>
            <div class="ps">Real-time Computer Vision Physiotherapy tracking</div>
          </div>
          <span class="tag t-s" id="camStatus">🟢 Camera Ready</span>
        </div>
        
        <div class="g2">
          <div style="display:flex;flex-direction:column;gap:14px">
            <div class="card" style="padding:0; overflow:hidden; position:relative; background:#000; min-height:400px; display:flex; align-items:center; justify-content:center;">
              <!-- Video / Canvas -->
              <video id="input_video" style="display:none;" autoplay playsinline></video>
              <canvas id="output_canvas" style="width:100%; height:100%; object-fit:cover;"></canvas>
              
              <!-- Start Camera Overlay -->
              <div id="startCamOverlay" style="position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; background:rgba(20,20,30,0.8); z-index:10; color:white; padding:20px; text-align:center;">
                <div style="font-size:40px; margin-bottom:12px;">🎥</div>
                <div style="font-weight:600; font-size:18px; margin-bottom:8px;">Enable Camera for AI Tracking</div>
                <div style="font-size:13px; color:#ccc; margin-bottom:20px;">We use on-device edge AI. No video is ever sent to the cloud.</div>
                <button class="btn btn-p" onclick="startVisionAI()">Start AI Tracker</button>
              </div>
            </div>
          </div>
          
          <div style="display:flex;flex-direction:column;gap:14px">
            <div class="card">
              <div class="card-title" style="margin-bottom:12px">🎯 Active Exercise</div>
              <div class="insight ins-b" style="margin-bottom:14px;">
                <span class="ins-icon">💪</span>
                <div class="ins-text"><strong>Seated Arm Flexion</strong>(Elbow range of motion)</div>
              </div>
              
              <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
                <div style="font-size:14px; color:var(--text2); font-weight:600;">Current Angle</div>
                <div style="font-size:24px; font-weight:700; color:var(--lav-d); font-family:var(--fd);" id="angleUI">--°</div>
              </div>
              
              <!-- Progress Bar -->
              <div style="width:100%; height:8px; background:var(--surface2); border-radius:4px; overflow:hidden; margin-bottom:24px;">
                <div id="angleBar" style="height:100%; width:0%; background:linear-gradient(90deg, var(--lav), var(--lav-d)); transition:width 0.1s;"></div>
              </div>
              
              <div style="background:var(--surface2); border-radius:12px; padding:16px; text-align:center;">
                <div style="font-size:13px; color:var(--text3); text-transform:uppercase; letter-spacing:1px; margin-bottom:4px; font-weight:700;">Reps Completed</div>
                <div style="font-size:42px; font-weight:700; color:var(--text1); font-family:var(--fd);" id="repCountUI">0<span style="font-size:18px; color:var(--text3);">/10</span></div>
              </div>
            </div>
            
            <div class="card">
              <div class="card-title" style="margin-bottom:10px">💡 Live AI Feedback</div>
              <div id="aiFeedbackUI" style="font-size:14.5px; line-height:1.6; color:var(--text2); padding-left:14px; border-left:3px solid var(--sage);">
                Position yourself so your upper body is visible to the camera.
              </div>
            </div>
          </div>
        </div>
      </div>
"""
if "id=\"s-vision\"" not in html:
    html = html.replace('<!-- ═══ EXERCISE & SLEEP ═══ -->', screen_html + '\n      <!-- ═══ EXERCISE & SLEEP ═══ -->')

# 4. Add JavaScript logic
js_logic = """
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
        drawConnectors(canvasCtx, results.poseLandmarks, POSE_CONNECTIONS, {color: '#ffffff', lineWidth: 4});
        drawLandmarks(canvasCtx, results.poseLandmarks, {color: '#8B72CC', lineWidth: 2, radius: 4});
        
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
               
               if(repCount === 10) {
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

      poseAI = new Pose({locateFile: (file) => {
        return \`https://cdn.jsdelivr.net/npm/@mediapipe/pose/\${file}\`;
      }});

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
          await poseAI.send({image: videoElement});
        },
        width: 640,
        height: 480
      });

      cameraAI.start().then(() =>{
          document.getElementById('camStatus').textContent = "🟢 Tracker Active";
      }).catch(err => {
          alert('Could not start camera. Please ensure you have granted camera permissions.');
          document.getElementById('startCamOverlay').style.display = 'flex';
      });
    }
"""

if "function startVisionAI(" not in html:
    html = html.replace("</script>\n</body>", js_logic + "\n  </script>\n</body>")

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Injected vision AI clinic into index.html")
