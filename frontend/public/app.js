
/* frontend/public/app.js */
(function () {
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  // State
  let currentTab = 'live-tab';
  let isAlertActive = false;
  let isLiveAnalysisActive = false;

  async function fetchJSON(url, opts = {}) {
    const res = await fetch(url, Object.assign({
      headers: { 'Content-Type': 'application/json' }
    }, opts));
    if (!res.ok) {
      const text = await res.text().catch(() => "");
      throw new Error(`HTTP ${res.status}: ${text}`);
    }
    return res.json();
  }

  function fmtTime(iso) {
    try { return new Date(iso).toLocaleString(); } catch (e) { return iso; }
  }

  // -------- Admin Activity Logging --------
  async function logAdminActivity(action, details) {
    try {
      await fetchJSON('/api/admin/activity', {
        method: 'POST',
        body: JSON.stringify({ action, details })
      });
    } catch (e) { /* swallow */ }
  }

  // -------- Tab Management --------
  function wireTabs() {
    const tabBtns = $$('.tab-btn');
    const videoContainer = $('#videoContainer');
    const canvasContainer = $('#image-container');

    tabBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        tabBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentTab = btn.getAttribute('data-tab');
        $$('.tab-content').forEach(c => c.classList.remove('active'));
        $(`#${currentTab}`).classList.add('active');

        // Toggle Views
        if (currentTab === 'live-tab') {
          if (videoContainer) videoContainer.style.display = 'flex';
          if (canvasContainer) canvasContainer.style.display = 'none';
        } else {
          if (videoContainer) videoContainer.style.display = 'none';
          if (canvasContainer) canvasContainer.style.display = 'block';
        }
      });
    });

    // Init state
    if (videoContainer) videoContainer.style.display = 'flex';
    if (canvasContainer) canvasContainer.style.display = 'none';
  }

  // -------- AI Pipeline Visualization --------
  function drawResultImage(b64Data) {
    const canvas = $('#detectionCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!b64Data) {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = "#1a1a1a";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = "#9aa7bd";
      ctx.font = "14px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("No Live Feed", canvas.width / 2, canvas.height / 2);
      return;
    }

    const img = new Image();
    img.onload = () => {
      // Scale image to fit canvas while maintaining aspect ratio
      const scale = Math.min(canvas.width / img.width, canvas.height / img.height);
      const x = (canvas.width / 2) - (img.width / 2) * scale;
      const y = (canvas.height / 2) - (img.height / 2) * scale;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, x, y, img.width * scale, img.height * scale);
    };
    img.src = "data:image/png;base64," + b64Data;
  }

  function renderAIResults(data) {
    const results = $('#aiResults');
    const alertBox = $('#alert-box');
    const alertBtn = $('#alertBtn');
    const stopBtn = $('#stopBtn');

    if (data.error) {
      results.innerHTML = `<div class="error">Error: ${data.error}</div>`;
      return;
    }

    const stagesHtml = (data.pipeline_stages || []).map(s => `<div>• ${s}</div>`).join('');
    const score = data.risk_score || 0;
    const level = data.risk_level || 'Low';

    results.innerHTML = `
      <div class="list-item">
        <div class="row"><strong>Risk Assessment</strong> <span class="status ${score > 70 ? 'warn' : (score > 40 ? 'medium' : 'ok')}" style="font-size:18px; font-weight:bold;">${score}% (${level})</span></div>
        <div class="pipeline-log small-text muted" style="margin-top:8px; border-top:1px solid #333; padding-top:4px;">
          <strong>Analysis Log:</strong>
          ${stagesHtml}
        </div>
      </div>
    `;

    // Draw the image with bounding boxes on canvas
    drawResultImage(data.image_b64);

    // Risk-to-Action Mapping (Stage 6)
    if (level === 'High') {
      alertBox.classList.add('visible');
      alertBtn.style.display = 'inline-block';
      stopBtn.style.display = 'none';
      isAlertActive = false;
    } else {
      alertBox.classList.remove('visible');
    }

    logAdminActivity('ai_scan_complete', { risk: level, score: score });
  }

  // -------- AI Diagnostics Actions --------
  function wireAIDiagnostics() {
    const imgInput = $('#aiImageInput');
    const analyzeBtn = $('#analyzeBtn');
    const liveBtn = $('#liveAnalyzeBtn');
    const loading = $('#aiLoading');

    analyzeBtn?.addEventListener('click', async () => {
      if (!imgInput.files[0]) return alert('Please select an image first.');

      loading.style.display = 'block';
      const fd = new FormData();
      fd.append('image', imgInput.files[0]);

      try {
        const res = await fetch('/api/ai/analyze', { method: 'POST', body: fd });
        const data = await res.json();
        renderAIResults(data);
      } catch (e) {
        $('#aiResults').innerHTML = `<div class="error">Analysis failed: ${e.message}</div>`;
      } finally {
        loading.style.display = 'none';
      }
    });

    // Unified Live Analysis Button Logic is handled in wireCameraControls
    // Removed legacy liveBtn listener to prevent 404/conflicts
  }

  // -------- Camera Control --------
  async function updateCameraStatus() {
    try {
      const status = await fetchJSON('/api/camera/status');
      const statusText = $('#cameraStatusText');
      const startLiveAnalysisBtn = $('#liveAnalyzeBtn');
      const onBtn = $('#cameraOnBtn');
      const offBtn = $('#cameraOffBtn');

      if (status.active) {
        statusText.textContent = '📹 Camera Status: ON';
        statusText.style.color = '#2ecc71';
        if (onBtn) onBtn.disabled = true;
        if (offBtn) offBtn.disabled = false;

        if (startLiveAnalysisBtn && isLiveAnalysisActive) {
          startLiveAnalysisBtn.innerHTML = '<i class="fas fa-stop"></i> STOP LIVE ANALYSIS';
          startLiveAnalysisBtn.classList.add('stop-btn');
        }
      } else {
        statusText.textContent = '📹 Camera Status: OFF';
        statusText.style.color = '#e74c3c';
        if (onBtn) onBtn.disabled = false;
        if (offBtn) offBtn.disabled = true;

        if (startLiveAnalysisBtn) {
          startLiveAnalysisBtn.innerHTML = '<i class="fas fa-video"></i> START LIVE ANALYSIS';
          startLiveAnalysisBtn.classList.remove('stop-btn');
        }
      }
    } catch (e) {
      console.error('Failed to get camera status:', e);
    }
  }

  function wireCameraControls() {
    const startLiveAnalysisBtn = $('#liveAnalyzeBtn');
    const onBtn = $('#cameraOnBtn');
    const offBtn = $('#cameraOffBtn');

    const statusText = $('#cameraStatusText');
    const liveVideoFeed = $('#liveVideoFeed');
    const cameraOfflineMsg = $('#cameraOfflineMsg');

    if (!startLiveAnalysisBtn) return;

    // Camera ON Button
    onBtn?.addEventListener('click', async () => {
      statusText.textContent = "Starting Camera...";
      try {
        const res = await fetchJSON('/api/camera/start', { method: 'POST' });
        if (res.success) {
          await updateCameraStatus();
          logAdminActivity('camera_started', res);
        } else {
          alert('Failed to start camera: ' + res.error);
          updateCameraStatus();
        }
      } catch (e) {
        alert('Error starting camera: ' + e.message);
        updateCameraStatus();
      }
    });

    // Camera OFF Button
    offBtn?.addEventListener('click', async () => {
      // If live analysis is active, stop it too
      if (isLiveAnalysisActive) {
        stopLiveAnalysis();
      }

      statusText.textContent = "Stopping Camera...";
      try {
        const res = await fetchJSON('/api/camera/stop', { method: 'POST' });
        if (res.success) {
          await updateCameraStatus();
          logAdminActivity('camera_stopped', res);
        }
      } catch (e) { console.error(e); }
    });

    // Live Analysis Toggle
    startLiveAnalysisBtn.addEventListener('click', () => {
      if (!isLiveAnalysisActive) {
        // Check if camera is on first? Usually valid to just start if ON.
        // But let's check status first implicitly via flow.
        // Actually, if camera is OFF, we should probably warn or auto-start. 
        // User workflow: Click Camera ON -> Click Start Analysis.

        startLiveAnalysisBtn.disabled = true;

        // We just toggle the UI state and show the feed. The camera must be ON.
        // Let's verify status first.
        fetch('/api/camera/status').then(r => r.json()).then(st => {
          if (!st.active) {
            alert("Please turn on the camera first!");
            startLiveAnalysisBtn.disabled = false;
            return;
          }

          // Start Interface
          isLiveAnalysisActive = true;
          updateCameraStatus();

          startLiveAnalysisBtn.innerHTML = '<i class="fas fa-stop"></i> STOP LIVE ANALYSIS';
          startLiveAnalysisBtn.classList.add('stop-btn');
          statusText.textContent = "System Status: LIVE MONITORING";

          cameraOfflineMsg.style.display = 'none';
          liveVideoFeed.style.display = 'block';
          liveVideoFeed.src = "/video_feed?" + new Date().getTime();

          logAdminActivity('live_analysis_started', {});
          startLiveAnalysisBtn.disabled = false;
        });

      } else {
        stopLiveAnalysis();
      }
    });

    function stopLiveAnalysis() {
      startLiveAnalysisBtn.disabled = true;
      isLiveAnalysisActive = false;

      startLiveAnalysisBtn.innerHTML = '<i class="fas fa-video"></i> START LIVE ANALYSIS';
      startLiveAnalysisBtn.classList.remove('stop-btn');
      statusText.textContent = "System Status: IDLE";

      liveVideoFeed.src = "";
      liveVideoFeed.style.display = 'none';
      cameraOfflineMsg.style.display = 'block';

      logAdminActivity('live_analysis_stopped', {});
      startLiveAnalysisBtn.disabled = false;
      updateCameraStatus();
    }
  }

  // -------- Arduino High-Risk Logic --------
  function wireArduinoAlertFlow() {
    const alertBtn = $('#alertBtn');
    const stopBtn = $('#stopBtn');
    const statusEl = $('#arduinoStatus');
    const alertBox = $('#alert-box');

    alertBtn?.addEventListener('click', async () => {
      try {
        const res = await fetchJSON('/api/arduino/alert', { method: 'POST' });
        statusEl.textContent = res.status;
        alertBtn.style.display = 'none';
        stopBtn.style.display = 'inline-block';
        isAlertActive = true;
        logAdminActivity('arduino_alert_triggered', {});
      } catch (e) {
        statusEl.textContent = 'Error: ' + e.message;
      }
    });

    stopBtn?.addEventListener('click', async () => {
      try {
        const res = await fetchJSON('/api/arduino/stop', { method: 'POST' });
        statusEl.textContent = res.status;
        // Reset UI Flow
        alertBox.classList.remove('visible');
        alertBtn.style.display = 'none';
        stopBtn.style.display = 'none';
        isAlertActive = false;
        // Clear results
        $('#aiResults').innerHTML = '<div class="muted">System reset after emergency stop.</div>';
        drawResultImage(null); // Changed from drawDetection to drawResultImage for consistency
        logAdminActivity('arduino_alert_stopped', {});
      } catch (e) {
        statusEl.textContent = 'Error: ' + e.message;
      }
    });
  }

  // -------- Historical Data --------
  async function loadEvents() {
    const list = $('#eventsList');
    if (!list) return;
    try {
      const data = await fetchJSON('/api/events');
      const events = data.events || [];
      list.innerHTML = events.slice(0, 5).map(ev => `
        <div class="list-item">
          <div class="row">
            <span class="small-text">${fmtTime(ev.timestamp)}</span>
            <span class="badge ${ev.severity.toLowerCase()}">${ev.severity}</span>
          </div>
        </div>
      `).join('');
    } catch (e) { }
  }

  async function loadAdminActivity() {
    const list = $('#activityList');
    if (!list) return;
    try {
      const data = await fetchJSON('/api/admin/activity');
      const items = (data.activities || []).slice(0, 10);
      list.innerHTML = items.map(a => `
        <div class="list-item small-text">
          <strong>${a.action}</strong> - <span class="muted">${fmtTime(a.timestamp)}</span>
        </div>
      `).join('');
    } catch (e) { }
  }

  // -------- Init --------
  document.addEventListener('DOMContentLoaded', () => {
    const canvas = $('#detectionCanvas');
    if (canvas) {
      canvas.width = 640;
      canvas.height = 480;
    }

    wireTabs();
    wireCameraControls();
    wireAIDiagnostics();
    wireArduinoAlertFlow();
    loadEvents();
    loadAdminActivity();

    // Set initial canvas state
    drawResultImage(null);

    // Load camera status on page load
    updateCameraStatus();
  });
})();
