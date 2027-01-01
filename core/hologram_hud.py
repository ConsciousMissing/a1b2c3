HOLOGRAM_HTML = """<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Auren 3D Hologram HUD</title>
<style>
  html, body {
    margin: 0; padding: 0; width: 100%; height: 100%;
    background: #000000; overflow: hidden; font-family: monospace; color: #00d4ff;
  }
  canvas { display: block; width: 100vw; height: 100vh; }
  #controls {
    position: fixed; bottom: 10px; left: 10px; right: 10px;
    display: flex; justify-content: space-between; align-items: center;
    background: rgba(11, 15, 20, 0.75); border: 1px solid #1f2937;
    padding: 6px 10px; border-radius: 8px; font-size: 11px; z-index: 10;
  }
  button {
    background: #f0b90b; color: #000; border: none; padding: 5px 10px;
    font-weight: bold; border-radius: 4px;
  }
</style>
</head>
<body>
<canvas id="holo"></canvas>
<div id="controls">
  <span id="hudStat">AUREN HOLO-CORE // SYNCING...</span>
  <div>
    <button onclick="toggleMode()">Mode: 4-Way Prism</button>
    <button onclick="triggerPulse()" style="background:#00d4ff;">Pulse</button>
  </div>
</div>

<script>
const canvas = document.getElementById('holo');
const ctx = canvas.getContext('2d');
let W = canvas.width = window.innerWidth;
let H = canvas.height = window.innerHeight;
window.addEventListener('resize', () => {
  W = canvas.width = window.innerWidth;
  H = canvas.height = window.innerHeight;
});

let prismMode = true;
let angle = 0;
let pulseBoost = 0;
let coreColor = '#00d4ff';
let ringColor = '#f0b90b';
let telemetryLabel = 'NOMINAL';
let nodeCount = 18;

function toggleMode() {
  prismMode = !prismMode;
  event.target.textContent = prismMode ? 'Mode: 4-Way Prism' : 'Mode: Single 3D';
}

function triggerPulse() {
  pulseBoost = 1.0;
}

// Generate 3D geodesic sphere vertices
const vertices = [];
for (let i = 0; i < nodeCount; i++) {
  const phi = Math.acos(-1 + (2 * i) / nodeCount);
  const theta = Math.sqrt(nodeCount * Math.PI) * phi;
  vertices.push([
    Math.cos(theta) * Math.sin(phi),
    Math.sin(theta) * Math.sin(phi),
    Math.cos(phi)
  ]);
}

function drawViewport(cx, cy, radius, rotAngle) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(rotAngle);

  const scale = radius * (0.72 + pulseBoost * 0.18);
  const cosA = Math.cos(angle);
  const sinA = Math.sin(angle);
  const cosB = Math.cos(angle * 0.6);
  const sinB = Math.sin(angle * 0.6);

  // Outer orbital telemetry ring
  ctx.strokeStyle = ringColor;
  ctx.lineWidth = 1.4;
  ctx.beginPath();
  ctx.arc(0, 0, radius * 0.92, 0, Math.PI * 2);
  ctx.stroke();

  // Inner dashed reticle
  ctx.setLineDash([4, 6]);
  ctx.strokeStyle = coreColor;
  ctx.beginPath();
  ctx.arc(0, 0, radius * 0.55, -angle, -angle + Math.PI * 1.5);
  ctx.stroke();
  ctx.setLineDash([]);

  // Project 3D vertices
  const proj = vertices.map(([x, y, z]) => {
    const x1 = x * cosA - z * sinA;
    const z1 = z * cosA + x * sinA;
    const y2 = y * cosB - z1 * sinB;
    const z2 = z1 * cosB + y * sinB;
    const fov = 2.4 / (2.4 + z2);
    return [x1 * scale * fov, y2 * scale * fov, z2];
  });

  // Connect nearby nodes
  ctx.strokeStyle = coreColor;
  ctx.lineWidth = 1.1;
  for (let i = 0; i < proj.length; i++) {
    for (let j = i + 1; j < proj.length; j++) {
      const dx = proj[i][0] - proj[j][0];
      const dy = proj[i][1] - proj[j][1];
      if (dx * dx + dy * dy < (scale * 0.95) * (scale * 0.95)) {
        ctx.globalAlpha = 0.45;
        ctx.beginPath();
        ctx.moveTo(proj[i][0], proj[i][1]);
        ctx.lineTo(proj[j][0], proj[j][1]);
        ctx.stroke();
      }
    }
  }

  // Draw glowing vertices
  ctx.globalAlpha = 1.0;
  for (const [px, py] of proj) {
    ctx.fillStyle = ringColor;
    ctx.beginPath();
    ctx.arc(px, py, 2.5, 0, Math.PI * 2);
    ctx.fill();
  }

  // Status text below core
  ctx.fillStyle = coreColor;
  ctx.font = 'bold 10px monospace';
  ctx.textAlign = 'center';
  ctx.fillText(telemetryLabel, 0, radius * 1.08);

  ctx.restore();
}

function render() {
  ctx.fillStyle = 'rgba(0, 0, 0, 0.28)';
  ctx.fillRect(0, 0, W, H);

  angle += 0.02 + pulseBoost * 0.05;
  pulseBoost *= 0.94;

  const cx = W / 2;
  const cy = (H - 40) / 2;
  const minDim = Math.min(W, H - 40);

  if (prismMode) {
    const offset = minDim * 0.27;
    const r = minDim * 0.17;
    // Top (inverted for pyramid reflection), Bottom, Left, Right
    drawViewport(cx, cy - offset, r, Math.PI);
    drawViewport(cx, cy + offset, r, 0);
    drawViewport(cx - offset, cy, r, Math.PI / 2);
    drawViewport(cx + offset, cy, r, -Math.PI / 2);

    // Center alignment crosshair
    ctx.strokeStyle = '#1f2937';
    ctx.beginPath();
    ctx.moveTo(cx - 10, cy); ctx.lineTo(cx + 10, cy);
    ctx.moveTo(cx, cy - 10); ctx.lineTo(cx, cy + 10);
    ctx.stroke();
  } else {
    drawViewport(cx, cy, minDim * 0.34, 0);
  }

  requestAnimationFrame(render);
}

async function pollAurenTelemetry() {
  try {
    const tok = new URLSearchParams(window.location.search).get('token') || '';
    const qs = tok ? '?token=' + encodeURIComponent(tok) : '';
    const [stRes, discRes] = await Promise.all([
      fetch('/api/v29/status' + qs),
      fetch('/api/v28/discoveries' + qs)
    ]);
    const st = await stRes.json();
    const disc = await discRes.json();
    const latest = (disc.discoveries && disc.discoveries[0]) || null;

    if (latest) {
      telemetryLabel = `${latest.category.toUpperCase()} (${latest.novelty_score})`;
      if (latest.category === 'Exposure') {
        coreColor = '#ff4d4d'; ringColor = '#f0b90b';
      } else if (latest.category === 'Breakthrough' || latest.category === 'Manifestation') {
        coreColor = '#f0b90b'; ringColor = '#00d4ff';
      } else {
        coreColor = '#00d4ff'; ringColor = '#f0b90b';
      }
      triggerPulse();
    }
    document.getElementById('hudStat').textContent =
      `FILES:${st.tracked_files || 0} | RAG:${st.rag_chunks || 0} | ${telemetryLabel}`;
  } catch (e) {
    document.getElementById('hudStat').textContent = 'AUREN HOLO-CORE // LOCAL STANDALONE';
  }
}

render();
pollAurenTelemetry();
setInterval(pollAurenTelemetry, 3000);
</script>
</body>
</html>
"""
