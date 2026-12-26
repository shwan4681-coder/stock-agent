"""Interactive CATIA/CAD-style Three.js WebGL 3D Viewer for a 6F² BCAT DRAM 1T1C Cell Array."""

from __future__ import annotations

VIEWER_3D_REV = "s4_1c_bcat_buried_gate"


def build_dram_3d_cad_html(height_px: int = 760) -> str:
    """Return a self-contained HTML5 + Three.js r128 3D CAD viewer with clickable 1T1C circuit inspector."""
    html = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>6F² BCAT DRAM 3D CAD Viewer</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: __HEIGHT__px; overflow: hidden;
    background: radial-gradient(circle at 50% 30%, #1e293b 0%, #0f172a 68%, #020617 100%);
    font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Segoe UI", sans-serif;
    color: #e2e8f0;
    user-select: none;
  }
  #canvas-wrap { position: absolute; inset: 0; }

  /* Hover tooltip pill */
  #hover-tip {
    position: fixed; display: none; pointer-events: none; z-index: 40;
    background: rgba(15, 23, 42, 0.92); color: #f8fafc;
    border: 1px solid rgba(56, 189, 248, 0.55);
    border-radius: 7px; padding: 4px 9px; font-size: 11px; font-weight: 700;
    box-shadow: 0 6px 18px rgba(0,0,0,0.42);
    white-space: nowrap;
  }
  #hover-tip span { color: #38bdf8; font-weight: 600; }

  /* Top CAD Toolbar */
  .hud-top {
    position: absolute; top: 10px; left: 10px; right: 10px;
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px;
    pointer-events: none; z-index: 20;
  }
  .hud-group {
    pointer-events: auto;
    display: flex; align-items: center; gap: 4px; flex-wrap: wrap;
    background: rgba(15, 23, 42, 0.80);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 10px; padding: 5px 8px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.35);
  }
  .hud-brand {
    font-size: 11px; font-weight: 800; letter-spacing: 0.08em; color: #38bdf8;
    padding: 0 6px; text-transform: uppercase;
  }
  .btn {
    border: 1px solid rgba(148,163,184,0.22);
    background: rgba(30,41,59,0.85); color: #e2e8f0;
    font-size: 11px; font-weight: 600;
    padding: 4px 8px; border-radius: 6px; cursor: pointer;
    transition: all 0.14s ease;
  }
  .btn:hover { background: rgba(56,189,248,0.22); border-color: rgba(56,189,248,0.55); color: #fff; }
  .btn.active { background: #0284c7; border-color: #38bdf8; color: #fff; }
  .btn.play { background: #059669; border-color: #34d399; color: #fff; }
  .btn.play:hover { background: #047857; }

  /* Left Control Dock */
  .hud-left {
    position: absolute; top: 58px; left: 10px; width: 220px;
    max-height: calc(__HEIGHT__px - 118px); overflow-y: auto;
    background: rgba(15, 23, 42, 0.80);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 12px; padding: 10px 11px;
    z-index: 20; box-shadow: 0 10px 28px rgba(0,0,0,0.40);
  }
  .sec-title {
    font-size: 10px; font-weight: 800; letter-spacing: 0.08em;
    color: #94a3b8; text-transform: uppercase; margin: 8px 0 5px 0;
    display: flex; justify-content: space-between; align-items: center;
  }
  .sec-title:first-child { margin-top: 0; }
  .sec-val { color: #38bdf8; font-weight: 700; font-variant-numeric: tabular-nums; }
  input[type="range"] { width: 100%; accent-color: #38bdf8; cursor: pointer; height: 4px; }
  .step-badge {
    margin-top: 5px; font-size: 11px; font-weight: 700; color: #f8fafc;
    background: rgba(56,189,248,0.14); border: 1px solid rgba(56,189,248,0.32);
    padding: 4px 7px; border-radius: 6px;
  }
  .clip-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3px; margin-bottom: 5px; }
  .clip-row .btn { padding: 3px 2px; font-size: 10px; text-align: center; }
  .layer-list { display: flex; flex-direction: column; gap: 3px; margin-top: 3px; }
  .layer-item {
    display: flex; align-items: center; gap: 6px; font-size: 11px; color: #cbd5e1;
    padding: 3px 4px; border-radius: 5px;
  }
  .layer-item:hover { background: rgba(148,163,184,0.14); }
  .layer-item.selected { background: rgba(56,189,248,0.22); color: #f8fafc; }
  .layer-label { cursor: pointer; flex: 1; }
  .swatch { width: 9px; height: 9px; border-radius: 2px; flex-shrink: 0; }
  .layer-item input { accent-color: #38bdf8; cursor: pointer; }
  .divider { border-top: 1px solid rgba(148,163,184,0.16); margin: 8px 0; }

  /* Right Circuit + Engineering Inspector */
  .hud-right {
    position: absolute; top: 58px; right: 10px; width: 286px;
    max-height: calc(__HEIGHT__px - 108px); overflow-y: auto;
    background: rgba(15, 23, 42, 0.86);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.26);
    border-radius: 12px; padding: 11px 12px;
    z-index: 20; box-shadow: 0 10px 28px rgba(0,0,0,0.44);
  }
  .schematic-box {
    background: rgba(2, 6, 23, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 9px; padding: 6px 6px 3px 6px; margin-bottom: 9px;
  }
  .schematic-cap {
    font-size: 9.5px; font-weight: 800; letter-spacing: 0.06em; color: #94a3b8;
    display: flex; justify-content: space-between; margin-bottom: 3px;
  }
  .c-node { cursor: pointer; transition: all 0.16s ease; }
  .c-node:hover { filter: drop-shadow(0 0 5px rgba(56,189,248,0.85)); }
  .c-node.active-node .hl-stroke { stroke: #38bdf8 !important; stroke-width: 2.8 !important; }
  .c-node.active-node .hl-fill { fill: #38bdf8 !important; }
  .c-node.active-node .hl-bg { fill: rgba(56,189,248,0.28) !important; stroke: #38bdf8 !important; }
  @keyframes pulseNode {
    0%, 100% { filter: drop-shadow(0 0 4px rgba(56,189,248,0.75)); }
    50% { filter: drop-shadow(0 0 9px rgba(56,189,248,1.0)); }
  }
  .c-node.active-node { animation: pulseNode 1.8s ease-in-out infinite; }

  .ins-kicker { font-size: 10px; font-weight: 800; color: #38bdf8; letter-spacing: 0.06em; text-transform: uppercase; }
  .ins-title { font-size: 13.5px; font-weight: 800; color: #f8fafc; margin-top: 2px; line-height: 1.3; }
  .ins-sub { font-size: 10.5px; color: #94a3b8; margin-top: 2px; }
  .ins-circuit-box {
    margin-top: 8px; padding: 7px 9px; border-radius: 8px;
    background: rgba(14, 165, 233, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.34);
    font-size: 11px; line-height: 1.5; color: #e0f2fe;
  }
  .ins-circuit-box b { color: #7dd3fc; }
  .ins-param-box {
    margin-top: 6px; padding: 6px 9px; border-radius: 8px;
    background: rgba(16, 185, 129, 0.10);
    border: 1px solid rgba(52, 211, 153, 0.28);
    font-size: 10.5px; line-height: 1.45; color: #d1fae5;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  .ins-row {
    margin-top: 7px; padding-top: 6px; border-top: 1px dashed rgba(148,163,184,0.2);
    font-size: 10.8px; line-height: 1.46; color: #cbd5e1;
  }
  .ins-row b { color: #f1f5f9; }
  .ins-defect { color: #fda4af; }

  /* Bottom Status Bar */
  .hud-bottom {
    position: absolute; bottom: 10px; left: 10px; right: 10px;
    display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;
    pointer-events: none; z-index: 20;
  }
  .hint-pill {
    pointer-events: auto; font-size: 10.5px; color: #cbd5e1;
    background: rgba(15,23,42,0.76); backdrop-filter: blur(10px);
    border: 1px solid rgba(148,163,184,0.2); border-radius: 999px;
    padding: 4px 11px;
  }
  .err-box {
    position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
    background: rgba(15,23,42,0.95); border: 1px solid #ef4444; color: #fecaca;
    padding: 16px 22px; border-radius: 12px; font-size: 13px; text-align: center;
    display: none; z-index: 50;
  }
  @media (max-width: 780px) {
    .hud-left { width: 162px; max-height: 360px; font-size: 10px; }
    .hud-right {
      top: auto; bottom: 38px; left: 10px; right: 10px; width: auto;
      max-height: 220px;
    }
    .hud-bottom { bottom: 6px; }
  }
</style>
</head>
<body>
<div id="canvas-wrap"></div>
<div id="hover-tip"></div>
<div id="err-box" class="err-box">Three.js WebGL 렌더러를 불러오지 못했습니다. 브라우저 하드웨어 가속 및 인터넷 연결을 확인해 주세요.</div>

<!-- Top Camera Preset Bar -->
<div class="hud-top">
  <div class="hud-group">
    <span class="hud-brand">1c nm 6F² BCAT · Buried Gate CAD</span>
    <button class="btn active" data-cam="iso">등각(ISO)</button>
    <button class="btn" data-cam="top">평면(6F²)</button>
    <button class="btn" data-cam="front">WL 단면</button>
    <button class="btn" data-cam="side">BL 단면</button>
    <button class="btn" data-cam="bg">BG 확대</button>
    <button class="btn" data-cam="sn">SN 확대</button>
    <button class="btn" id="btn-reset">Reset</button>
  </div>
  <div class="hud-group">
    <button class="btn play" id="btn-play">▶ 자동 적층</button>
    <button class="btn" id="btn-wire">Wireframe</button>
    <button class="btn" id="btn-xray">X-Ray</button>
    <button class="btn" id="btn-labels">라벨</button>
  </div>
</div>

<!-- Left Control Dock -->
<div class="hud-left">
  <div class="sec-title"><span>공정 적층 단계</span><span class="sec-val" id="step-val">7 / 7</span></div>
  <input type="range" id="step-slider" min="1" max="7" step="1" value="7"/>
  <div class="step-badge" id="step-badge">Step 7 · MLC / BEOL 배선</div>

  <div class="divider"></div>
  <div class="sec-title"><span>분해도 (Explode View)</span><span class="sec-val" id="exp-val">0%</span></div>
  <input type="range" id="explode-slider" min="0" max="100" step="1" value="0"/>

  <div class="divider"></div>
  <div class="sec-title"><span>단면 절단 (Section Cut)</span><span class="sec-val" id="clip-val">OFF</span></div>
  <div class="clip-row">
    <button class="btn active" data-clip="none">OFF</button>
    <button class="btn" data-clip="x">X축</button>
    <button class="btn" data-clip="z">Z축</button>
    <button class="btn" data-clip="y">Y수평</button>
  </div>
  <input type="range" id="clip-slider" min="-100" max="100" step="1" value="0" disabled/>

  <div class="divider"></div>
  <div class="sec-title"><span>레이어 표시 · 이름 클릭=회로</span></div>
  <div class="layer-list" id="layer-list"></div>
</div>

<!-- Right Interactive 1T1C Circuit Diagram + Inspector -->
<div class="hud-right" id="inspector">
  <div class="schematic-box">
    <div class="schematic-cap">
      <span>⚡ 1T1C DRAM 등가회로도</span>
      <span style="color:#38bdf8;">클릭 시 3D 연동</span>
    </div>
    <svg id="dram-svg" viewBox="0 0 256 128" width="100%" height="122">
      <!-- BEOL / Plate Supply -->
      <g class="c-node" id="n-beol" data-part="mlc">
        <rect class="hl-bg" x="198" y="6" width="52" height="22" rx="4" fill="rgba(249,115,22,0.16)" stroke="#f97316" stroke-width="1.2"/>
        <text x="224" y="16" text-anchor="middle" fill="#fdba74" font-size="7.5" font-weight="800">MLC·M0~2</text>
        <text x="224" y="24" text-anchor="middle" fill="#cbd5e1" font-size="6.2">V_CP / I/O</text>
        <line class="hl-stroke" x1="224" y1="28" x2="224" y2="48" stroke="#f97316" stroke-width="1.8"/>
      </g>

      <!-- Bit Line (BL) + separate BLC (DC) -->
      <g class="c-node" id="n-bl" data-part="bl">
        <rect class="hl-bg" x="4" y="42" width="36" height="22" rx="4" fill="rgba(239,68,68,0.18)" stroke="#ef4444" stroke-width="1.2"/>
        <text x="22" y="51" text-anchor="middle" fill="#fca5a5" font-size="7" font-weight="800">Sense</text>
        <text x="22" y="60" text-anchor="middle" fill="#fca5a5" font-size="6.6" font-weight="700">Amp</text>
        <line class="hl-stroke" x1="40" y1="53" x2="72" y2="53" stroke="#ef4444" stroke-width="2.2"/>
        <text x="55" y="47" text-anchor="middle" fill="#f87171" font-size="7.4" font-weight="800">BL</text>
      </g>
      <g class="c-node" id="n-blc" data-part="blc">
        <circle class="hl-fill" cx="74" cy="53" r="4" fill="#fb7185" stroke="#fff" stroke-width="0.7"/>
        <text x="72" y="66" text-anchor="middle" fill="#fda4af" font-size="6.1" font-weight="800">BLC</text>
      </g>

      <!-- Word Line / Buried Gate (BG · Dual-WF BCAT recessed trench) -->
      <g class="c-node" id="n-wl" data-part="bg">
        <rect class="hl-bg" x="75" y="4" width="58" height="16" rx="4" fill="rgba(245,158,11,0.18)" stroke="#f59e0b" stroke-width="1.1"/>
        <text x="104" y="14.5" text-anchor="middle" fill="#fcd34d" font-size="6.9" font-weight="800">BG (매립 WL)</text>
        <line class="hl-stroke" x1="104" y1="20" x2="104" y2="39" stroke="#f59e0b" stroke-width="2.0"/>
        <path class="hl-stroke" d="M 91 34 L 91 42 L 117 42 L 117 34" fill="none" stroke="#f59e0b" stroke-width="2.4"/>
      </g>

      <!-- Access Transistor (ACT) -->
      <g class="c-node" id="n-tr" data-part="act">
        <line class="hl-stroke" x1="90" y1="47" x2="118" y2="47" stroke="#60a5fa" stroke-width="2.4"/>
        <line class="hl-stroke" x1="78" y1="53" x2="90" y2="53" stroke="#60a5fa" stroke-width="2"/>
        <line class="hl-stroke" x1="90" y1="53" x2="90" y2="47" stroke="#60a5fa" stroke-width="2"/>
        <line class="hl-stroke" x1="118" y1="53" x2="118" y2="47" stroke="#60a5fa" stroke-width="2"/>
        <rect class="hl-bg" x="85" y="58" width="38" height="14" rx="3" fill="rgba(59,130,246,0.18)" stroke="#60a5fa" stroke-width="1"/>
        <text x="104" y="67.5" text-anchor="middle" fill="#93c5fd" font-size="6.8" font-weight="800">1T (ACT)</text>
      </g>

      <!-- SNC1 (bottom Poly-Si/SiP) & SNC2/LP (top W/Mo SAC) split nodes -->
      <g class="c-node" id="n-snc1" data-part="snc1">
        <line class="hl-stroke" x1="118" y1="53" x2="140" y2="53" stroke="#7c3aed" stroke-width="2.4"/>
        <circle class="hl-fill" cx="129" cy="53" r="3.4" fill="#7c3aed"/>
        <text x="129" y="43" text-anchor="middle" fill="#c4b5fd" font-size="5.9" font-weight="800">SNC1</text>
      </g>
      <g class="c-node" id="n-snc2" data-part="snc2">
        <line class="hl-stroke" x1="140" y1="53" x2="162" y2="53" stroke="#c084fc" stroke-width="2.4"/>
        <circle class="hl-fill" cx="149" cy="53" r="3.4" fill="#c084fc"/>
        <text x="149" y="66" text-anchor="middle" fill="#e9d5ff" font-size="5.9" font-weight="800">SNC2·LP</text>
      </g>

      <!-- Capacitor SN + ZAZ -->
      <g class="c-node" id="n-cap" data-part="sn">
        <line class="hl-stroke" x1="162" y1="36" x2="162" y2="70" stroke="#10b981" stroke-width="3.2"/>
        <line class="hl-stroke" x1="170" y1="36" x2="170" y2="70" stroke="#22d3ee" stroke-width="1.6" stroke-dasharray="3,2"/>
        <text x="166" y="81" text-anchor="middle" fill="#6ee7b7" font-size="7.1" font-weight="800">1C (SN·ZAZ)</text>
      </g>

      <!-- Top Plate Electrode -->
      <g class="c-node" id="n-plate" data-part="hkp">
        <line class="hl-stroke" x1="178" y1="36" x2="178" y2="70" stroke="#34d399" stroke-width="3.2"/>
        <line class="hl-stroke" x1="178" y1="53" x2="224" y2="53" stroke="#34d399" stroke-width="2"/>
        <line class="hl-stroke" x1="224" y1="48" x2="224" y2="53" stroke="#34d399" stroke-width="2"/>
        <text x="206" y="65" text-anchor="middle" fill="#6ee7b7" font-size="6.5" font-weight="700">Plate</text>
      </g>

      <!-- ISO / STI Isolation -->
      <g class="c-node" id="n-iso" data-part="iso">
        <rect class="hl-bg" x="12" y="92" width="76" height="24" rx="4" fill="rgba(56,189,248,0.12)" stroke="#38bdf8" stroke-width="1.1" stroke-dasharray="3,2"/>
        <text x="50" y="103" text-anchor="middle" fill="#7dd3fc" font-size="7" font-weight="800">ISO / STI</text>
        <text x="50" y="112" text-anchor="middle" fill="#94a3b8" font-size="6">인접 셀 절연</text>
      </g>

      <!-- P-Sub Body Bias -->
      <g class="c-node" id="n-sub" data-part="sub">
        <line class="hl-stroke" x1="104" y1="72" x2="104" y2="92" stroke="#64748b" stroke-width="1.5" stroke-dasharray="2,2"/>
        <rect class="hl-bg" x="98" y="92" width="146" height="24" rx="4" fill="rgba(71,85,105,0.28)" stroke="#64748b" stroke-width="1.2"/>
        <text x="171" y="103" text-anchor="middle" fill="#e2e8f0" font-size="7.2" font-weight="800">P-type Si Sub (V_BB 바이어스)</text>
        <text x="171" y="112" text-anchor="middle" fill="#94a3b8" font-size="6">기판 접지 / V_BB 음전압 인가로 누설 억제</text>
      </g>
    </svg>
  </div>

  <div class="ins-kicker" id="ins-kicker">CLICK 3D OR CIRCUIT</div>
  <div class="ins-title" id="ins-title">부품·회로를 클릭해 보세요</div>
  <div class="ins-sub" id="ins-sub">6F² BCAT (Buried Channel Array Transistor) · 1T1C</div>
  <div id="ins-body">
    <div class="ins-circuit-box">
      <b>⚡ 동작 요약 (Read/Write)</b><br/>
      <b>WL(BG)</b>이 켜지면 <b>1T(ACT)</b> 채널이 열리고, <b>BL</b>과 <b>SN 커패시터</b> 사이에 전하 공유(Charge Sharing)가 일어나 <b>Sense Amp</b>가 미세 전압차(ΔV)를 증폭해 0/1을 읽습니다.
    </div>
    <div class="ins-row">
      3D 모델의 아무 부품이나 왼쪽 레이어 이름, 위 <b>등가회로도 블록</b>을 클릭하면 해당 부품의 <b>회로적 역할 · 전기적 파라미터 · 소재 · 불량</b>이 표시됩니다.
    </div>
  </div>
</div>

<!-- Bottom Hint Bar -->
<div class="hud-bottom">
  <div class="hint-pill">🖱 좌드래그: 회전 · 휠: 확대/축소 · 우드래그: 이동 · 클릭: 3D ↔ 1T1C 회로 설명 연동</div>
  <div class="hint-pill" id="fps-pill">WebGL CAD · 6F² DRAM (ISO · BG · BL · SNC · LP · SN · MLC)</div>
</div>

<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
(function() {
  if (typeof THREE === "undefined" || typeof THREE.OrbitControls === "undefined") {
    document.getElementById("err-box").style.display = "block";
    return;
  }

  const wrap = document.getElementById("canvas-wrap");
  const hoverTip = document.getElementById("hover-tip");
  const W = window.innerWidth, H = window.innerHeight;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 180);
  camera.position.set(13.5, 10.5, 14.0);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(W, H);
  renderer.localClippingEnabled = true;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  wrap.appendChild(renderer.domElement);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.minDistance = 1.4;
  controls.maxDistance = 48;
  controls.target.set(0, 3.6, 0);
  controls.update();

  // Studio CAD lighting
  scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 0.82));
  const keyLight = new THREE.DirectionalLight(0xffffff, 1.05);
  keyLight.position.set(14, 22, 12);
  keyLight.castShadow = true;
  scene.add(keyLight);
  const rimLight = new THREE.DirectionalLight(0x38bdf8, 0.55);
  rimLight.position.set(-14, 10, -14);
  scene.add(rimLight);
  const fillLight = new THREE.DirectionalLight(0xfde68a, 0.30);
  fillLight.position.set(-6, 4, 14);
  scene.add(fillLight);

  const grid = new THREE.GridHelper(32, 32, 0x334155, 0x1e293b);
  grid.position.y = -1.65;
  scene.add(grid);

  const axes = new THREE.AxesHelper(3.0);
  axes.position.set(-6.2, -1.62, -5.2);
  scene.add(axes);

  // Full Engineering + Circuit Metadata Catalog
  const PART_INFO = {
    sub: {
      kicker: "STEP 1 · FEOL WAFER",
      short: "P-Si 기판 (V_BB)",
      title: "P-type Si Substrate (실리콘 기판)",
      sub: "단결정 실리콘 웨이퍼 · Body Bias 기준면",
      circuitNode: "n-sub",
      layerKey: "sub",
      circuitRole: "모든 Access TR의 Body(기판) 단자 역할을 합니다. 음의 백바이어스(V_BB)를 인가해 기판-접합 간 공핍층을 넓히고 기생 PN 접합 턴온(Latch-up)과 누설전류를 억제해 데이터 보존시간(tREF)을 확보합니다.",
      elecParams: "V_BB ≈ -0.5V ~ -0.8V · P-Well 농도 · tREF 32~64ms",
      material: "Single-Crystal P-Si (100)",
      process: "Ingot 성장 · Polishing · Well Implantation",
      defect: "Crystal Defect, Heavy Metal Contamination → tREF 열화",
      desc: "모든 DRAM 셀 트랜지스터가 형성되는 모재입니다."
    },
    iso: {
      kicker: "STEP 2 · FEOL ISOLATION",
      short: "ISO / STI 절연막",
      title: "ISO / STI (소자 분리막)",
      sub: "Shallow Trench Isolation · 산화막 절연",
      circuitNode: "n-iso",
      layerKey: "iso_act",
      circuitRole: "회로상 무한대에 가까운 절연 저항(R_iso)을 형성해 인접 1T1C 셀 간의 전류 누설(Punch-through)과 전기적 크로스토크를 차단합니다. 또한 인접 WL 구동 시 기생 커패시턴스 결합을 완화합니다.",
      elecParams: "R_iso → ∞ · Breakdown Voltage · Junction Leakage ↓",
      material: "Gap-fill SiO₂ (SOD / HDP-CVD) + SiN Liner",
      process: "STI Etch → Wall Oxidation → Gap-fill → CMP",
      defect: "Gap-fill Void, Seam, CMP Dishing → Active 간 누설",
      desc: "인접한 Active(활성 영역) 셀들을 얕은 트렌치와 절연 산화막으로 격리합니다."
    },
    act: {
      kicker: "STEP 2 · FEOL SADDLE-FIN ACTIVE",
      short: "ACT (Saddle-Fin 1T)",
      title: "ACT (6F² 대각선 Saddle-Fin Active)",
      sub: "Recessed U-Channel + 3분할 n+ Source/Drain",
      circuitNode: "n-tr",
      layerKey: "iso_act",
      circuitRole: "1T1C의 '1T(스위치 트랜지스터)' 본체입니다. 최신 Buried Gate 구조에서는 Active 섬에 깊은 게이트 트렌치 2개가 파고들어 하부 p-Body가 U자형 Saddle-Fin 채널을 이루고, 상단은 좌/중/우 3개의 n+ 접합(SNC1–BLC–SNC1)으로 깔끔하게 분리되어 유효 채널 길이(Leff)를 길게 확보합니다.",
      elecParams: "Leff ↑ (U-Channel) · I_on ↑ · I_off (<1 fA) · Vth 제어 · 6F² 2셀 공유",
      material: "Doped Si (하부 p-Body Fin + 상부 3분할 n+ S/D)",
      process: "SADP / SAQP 패터닝 → Masking Trim → Ion Implant",
      defect: "ACT Pinch/Bridge, Edge Roughness → Ion/Ioff 편차",
      desc: "Buried Gate 트렌치로 U자 채널이 형성된 최신 1b/1c nm 6F² Active 섬입니다."
    },
    bg: {
      kicker: "STEP 3 · FEOL BURIED GATE",
      short: "BG (Dual-WF BCAT)",
      title: "BG / BCAT (1c nm Dual-Work-Function 매립 게이트)",
      sub: "실리콘 표면 아래 완전 매립 · 하부 W/Mo + 상부 Low-GIDL Poly + Flush SiN Cap",
      circuitNode: "n-wl",
      layerKey: "bg",
      circuitRole: "최신 DRAM은 거의 100% 기판 속에 깊숙이 묻은 Buried Gate(BCAT)를 씁니다. ①Gate Oxide U-라이너 → ②하부 저저항 TiN+W/Mo 금속 코어 → ③상부 Low-GIDL Work-Function Poly-Si(드레인 중첩 전계 완화·누설 억제) → ④Si 상단과 수평을 맞춘 Flush SiN Cap 4층 구조로 기생용량(C_WL-BL)과 GIDL을 동시에 낮춥니다. ISO 위를 지나는 Passing WL(PWL)은 인접 셀 간 Row Hammer(RHH) 주범입니다.",
      elecParams: "V_PP ≈ +2.8~3.2V · V_BBW ≈ -0.3V · Dual-WF · GIDL ↓ · C_WL-BL ↓",
      material: "Gate Ox + 하부 TiN/W(Mo) + 상부 Low-GIDL Poly + Flush SiN Cap",
      process: "Recess Etch → Gate Ox → Metal Fill/Etch-back → Upper WF Poly → SiN Cap CMP",
      defect: "GIDL 누설(tREF Tail), Row Hammer(RHH), PWL 간섭, WL Seam/Open",
      desc: "Active 실리콘 표면 아래 완전히 매립된 4층 Dual-Work-Function 게이트입니다."
    },
    blc: {
      kicker: "STEP 4 · MOL CONTACT",
      short: "BLC / DC (분할 콘택)",
      title: "BLC / DC (비트라인 다이렉트 콘택 · BLC1/2)",
      sub: "Bit Line Contact (Direct Contact · 1b/1c nm 분할)",
      circuitNode: "n-blc",
      layerKey: "bl",
      circuitRole: "Access TR의 Source(Active 중앙)와 Bit Line을 직결하는 저저항 노드입니다. 최신 1b/1c nm 미세공정에서는 하부 접합(BLC1: 저손상 Poly/SiP)과 상부 저저항 접속(BLC2: Silicide/TiN/W)으로 역할을 나누어 접촉 저항(Rc)을 낮추면서 WL–BLC 및 BLC–SNC1 간 단락 마진을 확보합니다.",
      elecParams: "R_c ↓ · tRCD / tWR 타이밍 직결 · BLC–SNC1 Short 방지",
      material: "Doped Poly-Si(SiP) + TiSi₂/TiN + W Plug",
      process: "DC Open Etch → Recess/Clean → BLC1/BLC2 분할 Fill → CMP",
      defect: "DC Misalign, High Rc, WL-BLC Short, BLC-SNC1 Bridge",
      desc: "대각선 Active 정중앙과 BL을 연결하는 첫 번째 수직 콘택입니다."
    },
    bl: {
      kicker: "STEP 4 · MOL BIT LINE",
      short: "BL (비트라인)",
      title: "BL (비트라인 + Air-Gap 스페이서)",
      sub: "Bit Line Stack · W → 차세대 Mo/Ru 배선",
      circuitNode: "n-bl",
      layerKey: "bl",
      circuitRole: "WL과 직교하며 Sense Amplifier와 셀을 잇는 데이터 버스입니다. 대기 시 VDD/2로 Precharge된 상태에서 WL이 열리면 전하 공유(Charge Sharing)로 ΔV가 생기며, Air-Gap 스페이서로 C_BL을 줄이고 차세대 저저항 금속(W→Mo/Ru)으로 R_BL을 낮출수록 센싱 마진과 속도가 향상됩니다.",
      elecParams: "ΔV = [Cs / (Cs + C_BL)] × (VDD / 2) · C_BL ↓ · R_BL ↓",
      material: "TiN + W (차세대 Mo/Ru) + Air-Gap Spacer + SiN Cap",
      process: "BL Stack Depo → SAQP/EUV Etch → Air-Gap Spacer",
      defect: "BL-SNC Bridge, High C_BL → Sensing Margin 악화",
      desc: "미세 전하를 Sense Amp로 전달하는 핵심 신호선입니다."
    },
    snc1: {
      kicker: "STEP 5 · MOL SPLIT CONTACT 1",
      short: "SNC1 (하부 Poly/SiP)",
      title: "SNC1 (하부 스토리지 노드 콘택)",
      sub: "Active 저손상 접합 · Poly-Si / SiP Plug",
      circuitNode: "n-snc1",
      layerKey: "snc",
      circuitRole: "최신 1b/1c nm DRAM에서 SNC를 2단으로 나눈 '하부 콘택'입니다. Active 실리콘과 직접 닿아 저손상(Low-Damage) 오믹 접합을 형성함으로써 GIDL·누설전류(I_off)를 줄이고 데이터 보존시간(tREF)을 지킵니다. BL 중간 높이까지만 채워 상부 금속 확산(W 오염)을 차단하는 방파제 역할도 합니다.",
      elecParams: "Low-Damage Junction · tREF ↑ · I_leak(GIDL) ↓ · 금속 확산 차단",
      material: "In-situ Doped Poly-Si / SiP (Phosphorus-doped)",
      process: "하부 SAC Etch → Soft Clean → Poly-Si/SiP Fill → Recess Etch-back",
      defect: "Junction Damage, Contact Not-Open, S/D Recess 과식각, BL-SNC1 Short",
      desc: "Active 양끝에 직접 내려앉아 실리콘 접합 품질을 지키는 1단계 콘택입니다."
    },
    snc2: {
      kicker: "STEP 5 · MOL SPLIT CONTACT 2",
      short: "SNC2 (상부 W/Mo SAC)",
      title: "SNC2 (상부 스토리지 노드 콘택)",
      sub: "TiSi₂/TiN 오믹 계면 + W/Mo 저저항 플러그",
      circuitNode: "n-snc2",
      layerKey: "snc",
      circuitRole: "SNC1 위에서 상부 BL 스페이서 틈을 지나 랜딩패드(LP)까지 잇는 '상부 저저항 콘택'입니다. 하단 계면에 TiSi₂/TiN 오믹 배리어를 얇게 형성한 뒤 W(차세대 Mo) 금속을 채워 전체 R_SNC 직렬 저항을 최소화하고, Self-Aligned(SAC) 식각으로 BL–SNC2 단락 마진을 확보합니다.",
      elecParams: "R_SNC2 ↓ · Ohmic Contact · BL–SNC2 SAC Short Margin ↑",
      material: "Ti/TiN (TiSi₂ Silicide 계면) + Low-R W (차세대 Mo)",
      process: "상부 SAC Open → Surface Clean → Ti/TiN Ohmic → W/Mo Fill → CMP",
      defect: "SNC1-SNC2 Interface R 상승(Oxide 잔류), SAC Fail, LP Bridge",
      desc: "SNC1과 랜딩패드(LP) 사이를 저저항 금속으로 이어주는 2단계 콘택입니다."
    },
    lp: {
      kicker: "STEP 5 · MOL PAD",
      short: "LP (랜딩 패드)",
      title: "LP (랜딩 패드)",
      sub: "Hexagonal-Packed Landing Pad",
      circuitNode: "n-snc2",
      layerKey: "snc",
      circuitRole: "회로 노드상 SNC2와 SN 사이를 저저항으로 연결하는 재배선 패드입니다. 대각선 Active의 비좁은 간격을 벌집형 커패시터 배열로 넓혀 인접 셀 간 커패시터 단락(Bridge)을 예방하고 Contact 면적 마진을 넓힙니다.",
      elecParams: "LP-to-LP Isolation V_BD · R_LP ↓ · Overlay < 1.5nm",
      material: "W / TiN (EUV 패터닝)",
      process: "LP Depo → EUV Litho → Etch → IMD Gap-fill",
      defect: "LP Bridge (인접 패드 단락), Overlay Shift",
      desc: "좁은 SNC2를 벌집형 SN 배열로 연결하는 징검다리 금속 패드입니다."
    },
    sn: {
      kicker: "STEP 6 · CAPACITOR",
      short: "SN (커패시터 전극)",
      title: "SN (스토리지 노드 하부 전극)",
      sub: "1C 전하 저장 전극 (AR > 60:1)",
      circuitNode: "n-cap",
      layerKey: "sn",
      circuitRole: "1T1C에서 '0과 1(전하 유무)'을 실제로 담는 그릇입니다. 저장 전압 VDD(Logic 1) 또는 0V(Logic 0)를 유지하며, 정전용량 Cs가 클수록 센싱 전압차(ΔV)가 커지고 Soft Error(알파선)와 Refresh 손실에 강해집니다.",
      elecParams: "Cs = ε₀·k·A / d (>10 fF/cell) · Soft Error 내성 ↑",
      material: "ALD TiN (초박막 전도성 전극)",
      process: "Mold Oxide Depo → HARC Etch → ALD TiN → Wet Dip-out",
      defect: "SN Leaning (쓰러짐), Bridge, HARC Twisting/Bowing",
      desc: "좁은 셀 면적에서 표면적(A)을 극대화하려 매우 높게 세운 원통/기둥입니다."
    },
    sup: {
      kicker: "STEP 6 · CAPACITOR SUPPORT",
      short: "Supporter (지지망)",
      title: "Supporter Mesh (지지대)",
      sub: "Multi-Tier SiN Mechanical Support",
      circuitNode: "n-cap",
      layerKey: "sup",
      circuitRole: "직접 전류가 흐르는 회로 소자는 아니지만, 높은 SN 기둥이 서로 닿아 생기는 Storage-to-Storage Short(셀 간 단락)를 물리적으로 막아 커패시터 어레이의 전기적 독립성을 지키는 핵심 구조물입니다.",
      elecParams: "Cell-to-Cell Short = 0 · Dip-out 건전성 · 기계적 강성",
      material: "SiN / SiCN",
      process: "Mold 중간층 삽입 → Hole Open → Dip-out 후 유지",
      defect: "Supporter Crack, Strip Residue → Leaning 유발",
      desc: "Wet Dip-out 건조 시 표면장력으로 SN 기둥이 쓰러지는 현상을 방지합니다."
    },
    hkp: {
      kicker: "STEP 6 · CAPACITOR DIELECTRIC",
      short: "ZAZ 유전막 · Plate",
      title: "High-k ZAZ & Top Plate (유전막 · 상부 전극)",
      sub: "ZrO₂/Al₂O₃/ZrO₂ + 공통 상부 전극",
      circuitNode: "n-plate",
      layerKey: "sup",
      circuitRole: "ZAZ는 낮은 누설전류(I_leak)와 높은 유전율(k)을 동시에 만족시키는 커패시터 절연막입니다. Top Plate는 모든 셀의 상부 전극을 묶어 통상 VDD/2(V_CP) 고정전압을 인가함으로써 유전막에 걸리는 전기적 스트레스를 절반으로 줄여 수명(TDDB)을 극대화합니다.",
      elecParams: "EOT < 0.5nm · V_CP = VDD/2 · I_leak ↓ · TDDB 10년+",
      material: "ALD ZAZ (High-k) + TiN/SiGe Plate",
      process: "ALD ZAZ → Annealing → ALD TiN / SiGe Plate Fill",
      defect: "Leakage Current (I_leak), TDDB 신뢰성, EOT 증가",
      desc: "SN 외벽을 감싼 나노 두께 고유전막과 공통 상부 전극입니다."
    },
    mlc: {
      kicker: "STEP 7 · BEOL CONTACT & METAL",
      short: "MLC · M0~M2 배선",
      title: "MLC · M0 · M1 · M2 (금속 배선)",
      sub: "Global Power / Signal Interconnect",
      circuitNode: "n-beol",
      layerKey: "mlc",
      circuitRole: "공통 Plate 전극(V_CP)과 주변 회로(Sense Amp, Row/Column Decoder, I/O 드라이버)에 전원·클럭·데이터 신호를 공급합니다. RC 지연을 줄이고 IR Drop(전압 강하)과 Electromigration을 최소화해야 고속 동작이 가능합니다.",
      elecParams: "RC Delay ↓ · IR Drop ↓ · EM 수명 · M1/M2 Cu Low-R",
      material: "W (MLC/M0) + Cu (M1/M2 Dual Damascene) + Low-k IMD",
      process: "Via/Trench Etch → Barrier/Seed → ECP → Cu CMP",
      defect: "RC Delay, Electromigration(EM), Cu Dishing/Void",
      desc: "셀 어레이와 칩 외부를 연결하는 BEOL 다층 금속 배선입니다."
    }
  };

  // Clipping plane (CATIA-style Section Cut)
  const clipPlane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 99);
  const allMaterials = [];
  const pickableMeshes = [];
  const labelSprites = [];

  function makeMat(color, opts = {}) {
    const m = new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness !== undefined ? opts.roughness : 0.36,
      metalness: opts.metalness !== undefined ? opts.metalness : 0.45,
      transparent: !!opts.transparent,
      opacity: opts.opacity !== undefined ? opts.opacity : 1.0,
      emissive: opts.emissive !== undefined ? opts.emissive : 0x000000,
      emissiveIntensity: opts.emissiveIntensity !== undefined ? opts.emissiveIntensity : 0.0,
      clippingPlanes: [],
      clipShadows: true,
      side: THREE.DoubleSide
    });
    m.userData.baseOpacity = m.opacity;
    m.userData.baseTransparent = m.transparent;
    m.userData.baseEmissive = m.emissive.getHex();
    m.userData.baseEmissiveInt = m.emissiveIntensity;
    allMaterials.push(m);
    return m;
  }

  function registerMesh(mesh, partId) {
    mesh.userData.partId = partId;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    pickableMeshes.push(mesh);
    return mesh;
  }

  function makeLabel(text, x, y, z, color) {
    const c = document.createElement("canvas");
    c.width = 256; c.height = 64;
    const ctx = c.getContext("2d");
    ctx.fillStyle = "rgba(15,23,42,0.82)";
    ctx.strokeStyle = color || "#38bdf8";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(8, 10, 240, 44, 10);
    ctx.fill(); ctx.stroke();
    ctx.font = "bold 24px -apple-system, sans-serif";
    ctx.fillStyle = "#f8fafc";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(text, 128, 33);
    const tex = new THREE.CanvasTexture(c);
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false }));
    sp.position.set(x, y, z);
    sp.scale.set(2.3, 0.58, 1);
    labelSprites.push(sp);
    return sp;
  }

  const layers = [
    { key: "sub", name: "SUB · Si 기판", color: "#475569", step: 1, explodeY: -1.6, defaultPart: "sub", group: new THREE.Group(), visible: true },
    { key: "iso_act", name: "ISO/ACT · 소자분리·활성", color: "#3b82f6", step: 2, explodeY: -0.5, defaultPart: "act", group: new THREE.Group(), visible: true },
    { key: "bg", name: "BG · 매립 게이트(WL)", color: "#f59e0b", step: 3, explodeY: 0.55, defaultPart: "bg", group: new THREE.Group(), visible: true },
    { key: "bl", name: "BL/BLC · 비트라인", color: "#ef4444", step: 4, explodeY: 1.75, defaultPart: "bl", group: new THREE.Group(), visible: true },
    { key: "snc", name: "SNC1/SNC2/LP · 분할콘택", color: "#a855f7", step: 5, explodeY: 3.15, defaultPart: "snc1", group: new THREE.Group(), visible: true },
    { key: "sn", name: "SN/ZAZ · 커패시터", color: "#10b981", step: 6, explodeY: 5.05, defaultPart: "sn", group: new THREE.Group(), visible: true },
    { key: "sup", name: "Supporter/Plate", color: "#2dd4bf", step: 6, explodeY: 5.95, defaultPart: "hkp", group: new THREE.Group(), visible: true },
    { key: "mlc", name: "MLC/BEOL · 배선", color: "#f97316", step: 7, explodeY: 7.75, defaultPart: "mlc", group: new THREE.Group(), visible: true },
  ];
  const layerMap = {};
  layers.forEach(l => { layerMap[l.key] = l; scene.add(l.group); });

  // 1. SUB
  const subMat = makeMat(0x334155, { roughness: 0.72, metalness: 0.25 });
  const subMesh = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 1.15, 8.6), subMat), "sub");
  subMesh.position.set(0, -1.05, 0);
  layerMap.sub.group.add(subMesh);
  layerMap.sub.group.add(makeLabel("Si SUB (P-Well)", -4.0, -1.05, 4.9, "#64748b"));

  // 2. ISO (STI SiO2) & Recessed Saddle-Fin 6F² Active Islands (Si Top = +0.58)
  const isoMat = makeMat(0x38bdf8, { transparent: true, opacity: 0.24, roughness: 0.15, metalness: 0.05 });
  const isoBox = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(11.2, 1.04, 8.6), isoMat), "iso");
  isoBox.position.set(0, 0.04, 0);
  layerMap.iso_act.group.add(isoBox);

  const actBodyMat = makeMat(0x2563eb, { roughness: 0.42, metalness: 0.28 });
  const actSdMat = makeMat(0x38bdf8, { roughness: 0.30, metalness: 0.38, emissive: 0x0284c7, emissiveIntensity: 0.12 });
  const actTopMat = makeMat(0x93c5fd, { roughness: 0.22, metalness: 0.45 });
  const activeCenters = [];
  const xCoords = [-3.0, 0.0, 3.0];
  const zCoords = [-2.0, 2.0];
  const tilt = 0.30; // classic 6F² diagonal active fin

  zCoords.forEach(cz => {
    xCoords.forEach(cx => {
      const actGrp = new THREE.Group();
      actGrp.position.set(cx, 0, cz);
      actGrp.rotation.y = tilt;

      // Continuous lower p-Body fin running underneath BOTH Buried Gate trenches (U-shaped Saddle-Fin)
      const pBody = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(2.96, 0.42, 0.72), actBodyMat), "act");
      pBody.position.set(0, -0.27, 0); // -0.48 .. -0.06
      actGrp.add(pBody);

      // 3 upper n+ Source/Drain segments leaving physical trench gaps at local x = ±0.60 for BG
      [
        [-1.16, 0.62], // Left n+ Drain (under SNC1-L)
        [ 0.00, 0.68], // Center n+ Source (under BLC)
        [ 1.16, 0.62], // Right n+ Drain (under SNC1-R)
      ].forEach(([lx, lw]) => {
        const sd = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(lw, 0.64, 0.72), actSdMat), "act");
        sd.position.set(lx, 0.26, 0); // -0.06 .. +0.58
        actGrp.add(sd);
        const cap = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(lw, 0.05, 0.72), actTopMat), "act");
        cap.position.set(lx, 0.565, 0);
        actGrp.add(cap);
      });

      layerMap.iso_act.group.add(actGrp);

      // Exact world-space landing points matching local (-1.16, 0, 0), (0, 0, 0), (+1.16, 0, 0)
      const dx = Math.cos(tilt) * 1.16;
      const dz = -Math.sin(tilt) * 1.16;
      activeCenters.push({
        center: new THREE.Vector3(cx, 0.58, cz),
        sn1: new THREE.Vector3(cx - dx, 0.58, cz - dz),
        sn2: new THREE.Vector3(cx + dx, 0.58, cz + dz),
      });
    });
  });
  layerMap.iso_act.group.add(makeLabel("ISO + Saddle-Fin ACT", -4.1, 0.25, 4.9, "#38bdf8"));

  // 3. 1b/1c nm Dual-Work-Function Buried Gate (BCAT) + Passing WL (PWL), 100% buried below Si Top (+0.58)
  const bgOxMat = makeMat(0xfef08a, { transparent: true, opacity: 0.42, roughness: 0.22, metalness: 0.1 });
  const bgMetalMat = makeMat(0xf59e0b, { roughness: 0.22, metalness: 0.88 });
  const bgPolyMat = makeMat(0xd97706, { roughness: 0.40, metalness: 0.42 });
  const bgCapMat = makeMat(0xfde047, { transparent: true, opacity: 0.70, roughness: 0.30, metalness: 0.18 });

  // 6 Active BGs cutting cleanly into the ±0.60 trench gaps + 2 Passing WLs (PWL) running in ISO at ±1.50
  [-3.6, -2.4, -1.5, -0.6, 0.6, 1.5, 2.4, 3.6].forEach(wx => {
    const isPwl = (Math.abs(Math.abs(wx) - 1.5) < 0.05);
    const ox = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.40, 0.74, 8.6), bgOxMat), "bg");
    ox.position.set(wx, 0.19, 0); // -0.18 .. +0.56
    layerMap.bg.group.add(ox);

    // Lower TiN + W/Mo metal core (-0.14 .. +0.16)
    const core = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.30, 8.62), bgMetalMat), "bg");
    core.position.set(wx, 0.01, 0);
    layerMap.bg.group.add(core);

    // Upper Low-GIDL Work-Function Poly-Si barrier (+0.16 .. +0.32)
    const wfPoly = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.16, 8.62), bgPolyMat), "bg");
    wfPoly.position.set(wx, 0.24, 0);
    layerMap.bg.group.add(wfPoly);

    // Flush SiN Capping (+0.32 .. +0.58, perfectly flush with Si Active top)
    const cap = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.26, 8.6), bgCapMat), "bg");
    cap.position.set(wx, 0.45, 0);
    if (isPwl) cap.material = bgCapMat;
    layerMap.bg.group.add(cap);
  });
  layerMap.bg.group.add(makeLabel("BG (Dual-WF BCAT / PWL)", 3.8, 0.85, 4.9, "#f59e0b"));

  // 4. BL / BLC + Air-Gap Spacers (k≈1.0 cyan pockets)
  const blcMat = makeMat(0xfb7185, { roughness: 0.28, metalness: 0.72 });
  const blMat = makeMat(0xef4444, { roughness: 0.24, metalness: 0.82 });
  const blSpMat = makeMat(0x67e8f9, { transparent: true, opacity: 0.24, roughness: 0.10, metalness: 0.05 });
  const blCapMat = makeMat(0xf87171, { transparent: true, opacity: 0.55, roughness: 0.35, metalness: 0.2 });

  activeCenters.forEach(ac => {
    const plug = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.20, 0.78, 20), blcMat), "blc");
    plug.position.set(ac.center.x, 0.90, ac.center.z);
    layerMap.bl.group.add(plug);
  });
  zCoords.forEach(bz => {
    const line = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.34, 0.34), blMat), "bl");
    line.position.set(0, 1.38, bz);
    layerMap.bl.group.add(line);
    const cap = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.30, 0.38), blCapMat), "bl");
    cap.position.set(0, 1.70, bz);
    layerMap.bl.group.add(cap);
    [-0.28, 0.28].forEach(off => {
      const sp = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.62, 0.16), blSpMat), "bl");
      sp.position.set(0, 1.52, bz + off);
      layerMap.bl.group.add(sp);
    });
  });
  layerMap.bl.group.add(makeLabel("BL / BLC (Bit Line)", 4.6, 1.55, 2.0, "#ef4444"));

  // 5. SNC1 (lower Poly-Si/SiP) + Ohmic Interface + SNC2 (upper W/Mo) + LP
  const snc1Mat = makeMat(0x7c3aed, { roughness: 0.34, metalness: 0.45 });
  const ohmicMat = makeMat(0xe9d5ff, { roughness: 0.18, metalness: 0.92, emissive: 0xc084fc, emissiveIntensity: 0.18 });
  const snc2Mat = makeMat(0xa855f7, { roughness: 0.25, metalness: 0.80 });
  const lpMat = makeMat(0xd8b4fe, { roughness: 0.20, metalness: 0.88 });
  const lpPositions = [];

  activeCenters.forEach(ac => {
    [ac.sn1, ac.sn2].forEach(pt => {
      // SNC1: bottom low-damage Poly-Si/SiP plug resting on Active up to mid-BL
      const snc1 = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.16, 0.78, 20), snc1Mat), "snc1");
      snc1.position.set(pt.x, 0.96, pt.z);
      layerMap.snc.group.add(snc1);
      // Ohmic TiSi2 / TiN interface disc between SNC1 and SNC2
      const ohmic = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.20, 0.07, 20), ohmicMat), "snc2");
      ohmic.position.set(pt.x, 1.38, pt.z);
      layerMap.snc.group.add(ohmic);
      // SNC2: upper low-R W/Mo SAC plug clearing BL spacer to Landing Pad
      const snc2 = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.185, 0.175, 0.76, 20), snc2Mat), "snc2");
      snc2.position.set(pt.x, 1.79, pt.z);
      layerMap.snc.group.add(snc2);
      // Hexagonal Landing Pad
      const lp = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.40, 0.35, 0.28, 6), lpMat), "lp");
      lp.position.set(pt.x, 2.28, pt.z);
      layerMap.snc.group.add(lp);
      lpPositions.push(new THREE.Vector3(pt.x, 2.40, pt.z));
    });
  });
  layerMap.snc.group.add(makeLabel("SNC1 · SNC2 · LP", -4.1, 2.35, 3.2, "#c084fc"));

  // 6. SN + ZAZ + Supporter + Plate
  const snMat = makeMat(0x10b981, { roughness: 0.22, metalness: 0.82 });
  const zMat = makeMat(0x22d3ee, { transparent: true, opacity: 0.34, roughness: 0.12, metalness: 0.2, emissive: 0x0891b2, emissiveIntensity: 0.2 });
  const supMat = makeMat(0x2dd4bf, { transparent: true, opacity: 0.38, roughness: 0.30, metalness: 0.15 });
  const plateMat = makeMat(0x34d399, { transparent: true, opacity: 0.30, roughness: 0.22, metalness: 0.7 });

  const snHeight = 4.25;
  const snBaseY = 2.40;
  lpPositions.forEach(lp => {
    const pillar = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.25, snHeight, 24), snMat), "sn");
    pillar.position.set(lp.x, snBaseY + snHeight / 2, lp.z);
    layerMap.sn.group.add(pillar);
    const zaz = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.32, snHeight + 0.08, 24), zMat), "hkp");
    zaz.position.set(lp.x, snBaseY + snHeight / 2 + 0.04, lp.z);
    layerMap.sn.group.add(zaz);
  });
  [snBaseY + snHeight * 0.28, snBaseY + snHeight * 0.58, snBaseY + snHeight * 0.86].forEach(sy => {
    const sup = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.11, 6.2), supMat), "sup");
    sup.position.set(0, sy, 0);
    layerMap.sup.group.add(sup);
  });
  const plate = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.0, 0.36, 6.4), plateMat), "hkp");
  plate.position.set(0, snBaseY + snHeight + 0.24, 0);
  layerMap.sup.group.add(plate);
  layerMap.sn.group.add(makeLabel("SN (TiN + High-k ZAZ)", -4.3, 4.7, 3.6, "#10b981"));
  layerMap.sup.group.add(makeLabel("3단 Supporter / Plate", 3.9, 6.1, 3.5, "#2dd4bf"));

  // 7. MLC / BEOL
  const mlcMat = makeMat(0x94a3b8, { roughness: 0.26, metalness: 0.86 });
  const m1Mat = makeMat(0xf97316, { roughness: 0.24, metalness: 0.88 });
  const m2Mat = makeMat(0xfb923c, { roughness: 0.22, metalness: 0.88 });
  const mlcBaseY = snBaseY + snHeight + 0.42;

  [[-3.2, -1.8], [-1.0, 1.8], [1.2, -1.8], [3.2, 1.8]].forEach(([mx, mz]) => {
    const cPlug = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.15, 0.95, 16), mlcMat), "mlc");
    cPlug.position.set(mx, mlcBaseY + 0.47, mz);
    layerMap.mlc.group.add(cPlug);
  });
  [-1.8, 1.8].forEach(mz => {
    const m0 = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(9.6, 0.20, 0.36), mlcMat), "mlc");
    m0.position.set(0, mlcBaseY + 1.02, mz);
    layerMap.mlc.group.add(m0);
  });
  [-2.6, 0.0, 2.6].forEach(mx => {
    const v0a = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.46, 12), m1Mat), "mlc");
    v0a.position.set(mx, mlcBaseY + 1.32, mx < 0 ? -1.8 : 1.8);
    layerMap.mlc.group.add(v0a);
    const m1 = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.24, 6.2), m1Mat), "mlc");
    m1.position.set(mx, mlcBaseY + 1.62, 0);
    layerMap.mlc.group.add(m1);
  });
  [-2.6, 2.6].forEach(mx => {
    const v1 = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.45, 12), m2Mat), "mlc");
    v1.position.set(mx, mlcBaseY + 1.92, 0);
    layerMap.mlc.group.add(v1);
  });
  const m2 = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.32, 0.68), m2Mat), "mlc");
  m2.position.set(0, mlcBaseY + 2.24, 0);
  layerMap.mlc.group.add(m2);
  layerMap.mlc.group.add(makeLabel("MLC / M0 / M1 / M2", 0.0, mlcBaseY + 2.9, 0.0, "#f97316"));

  // Build Layer Checkboxes (with clickable label -> inspect circuit)
  const layerListEl = document.getElementById("layer-list");
  layers.forEach(l => {
    const row = document.createElement("div");
    row.className = "layer-item";
    row.dataset.layer = l.key;
    row.innerHTML = `<input type="checkbox" checked data-layer="${l.key}"/><span class="swatch" style="background:${l.color};"></span><span class="layer-label">${l.name}</span>`;
    row.querySelector("input").addEventListener("change", e => {
      l.visible = e.target.checked;
      applyState();
    });
    row.querySelector(".layer-label").addEventListener("click", () => {
      selectPart(l.defaultPart);
    });
    layerListEl.appendChild(row);
  });

  // Bidirectional 1T1C SVG Click Handlers
  document.querySelectorAll("#dram-svg .c-node").forEach(node => {
    node.addEventListener("click", () => {
      const pid = node.dataset.part;
      if (pid && PART_INFO[pid]) selectPart(pid);
    });
  });

  // State controls
  const STEP_NAMES = {
    1: "Step 1 · Si 기판 (SUB)",
    2: "Step 2 · ISO (STI) & 6F² ACT",
    3: "Step 3 · BG / BCAT (매립 WL)",
    4: "Step 4 · BL / BLC (비트라인)",
    5: "Step 5 · SNC1 / SNC2 / LP (분할 콘택)",
    6: "Step 6 · SN / ZAZ / Supporter / Plate",
    7: "Step 7 · MLC / BEOL 배선 (완성)"
  };
  let curStep = 7;
  let explodeRatio = 0;
  let wireOn = false;
  let xrayOn = false;
  let labelsOn = true;
  let playTimer = null;
  let clipAxis = "none";

  const stepSlider = document.getElementById("step-slider");
  const stepVal = document.getElementById("step-val");
  const stepBadge = document.getElementById("step-badge");
  const expSlider = document.getElementById("explode-slider");
  const expVal = document.getElementById("exp-val");
  const clipSlider = document.getElementById("clip-slider");
  const clipVal = document.getElementById("clip-val");

  function applyState() {
    stepVal.textContent = `${curStep} / 7`;
    stepBadge.textContent = STEP_NAMES[curStep];
    expVal.textContent = `${Math.round(explodeRatio * 100)}%`;

    layers.forEach(l => {
      l.group.visible = l.visible && (l.step <= curStep);
      l.group.position.y = l.explodeY * explodeRatio;
    });
    labelSprites.forEach(sp => { sp.visible = labelsOn; });

    allMaterials.forEach(m => {
      m.wireframe = wireOn;
      if (xrayOn) {
        m.transparent = true;
        m.opacity = Math.min(m.userData.baseOpacity, 0.28);
      } else {
        m.transparent = m.userData.baseTransparent;
        m.opacity = m.userData.baseOpacity;
      }
      m.clippingPlanes = (clipAxis === "none") ? [] : [clipPlane];
      m.needsUpdate = true;
    });
    updateClipPlane();
  }

  function updateClipPlane() {
    const v = Number(clipSlider.value) / 100;
    if (clipAxis === "none") { clipVal.textContent = "OFF"; return; }
    if (clipAxis === "x") {
      const c = v * 5.8;
      clipPlane.set(new THREE.Vector3(-1, 0, 0), c);
      clipVal.textContent = `X=${c.toFixed(1)}`;
    } else if (clipAxis === "z") {
      const c = v * 4.8;
      clipPlane.set(new THREE.Vector3(0, 0, -1), c);
      clipVal.textContent = `Z=${c.toFixed(1)}`;
    } else if (clipAxis === "y") {
      const c = 3.6 + v * (5.8 + explodeRatio * 5.5);
      clipPlane.set(new THREE.Vector3(0, -1, 0), c);
      clipVal.textContent = `Y=${c.toFixed(1)}`;
    }
  }

  stepSlider.addEventListener("input", e => { curStep = Number(e.target.value); applyState(); });
  expSlider.addEventListener("input", e => { explodeRatio = Number(e.target.value) / 100; applyState(); });
  clipSlider.addEventListener("input", updateClipPlane);

  document.querySelectorAll("[data-clip]").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-clip]").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      clipAxis = btn.dataset.clip;
      clipSlider.disabled = (clipAxis === "none");
      if (clipAxis !== "none") clipSlider.value = "12";
      applyState();
    });
  });

  document.getElementById("btn-wire").addEventListener("click", e => {
    wireOn = !wireOn; e.target.classList.toggle("active", wireOn); applyState();
  });
  document.getElementById("btn-xray").addEventListener("click", e => {
    xrayOn = !xrayOn; e.target.classList.toggle("active", xrayOn); applyState();
  });
  const btnLbl = document.getElementById("btn-labels");
  btnLbl.classList.add("active");
  btnLbl.addEventListener("click", () => {
    labelsOn = !labelsOn; btnLbl.classList.toggle("active", labelsOn); applyState();
  });

  document.getElementById("btn-play").addEventListener("click", e => {
    if (playTimer) {
      clearInterval(playTimer); playTimer = null;
      e.target.textContent = "▶ 자동 적층";
      return;
    }
    curStep = 1; stepSlider.value = "1"; applyState();
    e.target.textContent = "⏸ 정지";
    playTimer = setInterval(() => {
      curStep = (curStep >= 7) ? 1 : curStep + 1;
      stepSlider.value = String(curStep);
      applyState();
    }, 1150);
  });

  const CAM_PRESETS = {
    iso:   { pos: [13.5, 10.5, 14.0], target: [0, 3.6, 0] },
    top:   { pos: [0.01, 21.0, 0.01], target: [0, 2.0, 0] },
    front: { pos: [0, 3.8, 17.5],     target: [0, 3.6, 0] },
    side:  { pos: [18.0, 3.8, 0.01],  target: [0, 3.6, 0] },
    bg:    { pos: [3.2, 2.2, 5.2],    target: [0.0, 0.15, 2.0] },
    sn:    { pos: [5.2, 6.2, 5.5],    target: [0.4, 4.4, 0.5] }
  };
  let camGoal = null;
  document.querySelectorAll("[data-cam]").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-cam]").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      const p = CAM_PRESETS[btn.dataset.cam];
      camGoal = { pos: new THREE.Vector3(...p.pos), target: new THREE.Vector3(...p.target) };
      if (btn.dataset.cam === "bg") selectPart("bg");
    });
  });
  document.getElementById("btn-reset").addEventListener("click", () => {
    if (playTimer) { clearInterval(playTimer); playTimer = null; document.getElementById("btn-play").textContent = "▶ 자동 적층"; }
    curStep = 7; stepSlider.value = "7";
    explodeRatio = 0; expSlider.value = "0";
    wireOn = false; xrayOn = false; labelsOn = true; clipAxis = "none";
    clipSlider.value = "0"; clipSlider.disabled = true;
    document.querySelectorAll("[data-clip]").forEach(b => b.classList.toggle("active", b.dataset.clip === "none"));
    document.getElementById("btn-wire").classList.remove("active");
    document.getElementById("btn-xray").classList.remove("active");
    btnLbl.classList.add("active");
    layers.forEach(l => { l.visible = true; });
    layerListEl.querySelectorAll("input").forEach(cb => { cb.checked = true; });
    camGoal = { pos: new THREE.Vector3(...CAM_PRESETS.iso.pos), target: new THREE.Vector3(...CAM_PRESETS.iso.target) };
    applyState();
  });

  // Selection + Circuit Highlighting
  function selectPart(pid) {
    const info = PART_INFO[pid];
    if (!info) return;

    // 1. Highlight 3D meshes
    pickableMeshes.forEach(m => {
      const mat = m.material;
      if (m.userData.partId === pid) {
        mat.emissive.setHex(0x38bdf8);
        mat.emissiveIntensity = 0.45;
      } else {
        mat.emissive.setHex(mat.userData.baseEmissive);
        mat.emissiveIntensity = mat.userData.baseEmissiveInt;
      }
    });

    // 2. Highlight matching 1T1C SVG circuit node
    document.querySelectorAll("#dram-svg .c-node").forEach(n => n.classList.remove("active-node"));
    const svgNode = document.getElementById(info.circuitNode);
    if (svgNode) svgNode.classList.add("active-node");

    // 3. Highlight matching left-dock layer row
    layerListEl.querySelectorAll(".layer-item").forEach(r => {
      r.classList.toggle("selected", r.dataset.layer === info.layerKey);
    });

    // 4. Populate full circuit + engineering inspector
    document.getElementById("ins-kicker").textContent = info.kicker;
    document.getElementById("ins-title").textContent = info.title;
    document.getElementById("ins-sub").textContent = info.sub;
    document.getElementById("ins-body").innerHTML =
      `<div class="ins-circuit-box"><b>⚡ 회로적 역할 · 동작 원리</b><br/>${info.circuitRole}</div>` +
      `<div class="ins-param-box">📊 ${info.elecParams}</div>` +
      `<div class="ins-row"><b>주요 소재</b> · ${info.material}</div>` +
      `<div class="ins-row"><b>핵심 단위공정</b><br/>${info.process}</div>` +
      `<div class="ins-row"><b>주요 불량/리스크</b><br/><span class="ins-defect">${info.defect}</span></div>`;
  }

  // Raycaster hover tooltip + click-to-inspect
  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  let downPt = null;

  function _getVisiblePickables() {
    return pickableMeshes.filter(m => {
      let o = m;
      while (o) { if (!o.visible) return false; o = o.parent; }
      return true;
    });
  }

  renderer.domElement.addEventListener("pointermove", e => {
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    const hits = raycaster.intersectObjects(_getVisiblePickables(), false);
    if (hits.length && PART_INFO[hits[0].object.userData.partId]) {
      const info = PART_INFO[hits[0].object.userData.partId];
      hoverTip.innerHTML = `${info.short} <span>· 클릭: 회로 설명</span>`;
      hoverTip.style.left = `${e.clientX + 14}px`;
      hoverTip.style.top = `${e.clientY + 14}px`;
      hoverTip.style.display = "block";
      renderer.domElement.style.cursor = "pointer";
    } else {
      hoverTip.style.display = "none";
      renderer.domElement.style.cursor = "grab";
    }
  });
  renderer.domElement.addEventListener("pointerleave", () => { hoverTip.style.display = "none"; });

  renderer.domElement.addEventListener("pointerdown", e => { downPt = { x: e.clientX, y: e.clientY }; });
  renderer.domElement.addEventListener("pointerup", e => {
    if (!downPt) return;
    if (Math.hypot(e.clientX - downPt.x, e.clientY - downPt.y) > 5) return;
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    const hits = raycaster.intersectObjects(_getVisiblePickables(), false);
    if (!hits.length) return;
    const pid = hits[0].object.userData.partId;
    if (pid && PART_INFO[pid]) selectPart(pid);
  });

  window.addEventListener("resize", () => {
    const w = window.innerWidth, h = window.innerHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  });

  controls.addEventListener("start", () => { camGoal = null; });
  function animate() {
    requestAnimationFrame(animate);
    if (camGoal) {
      camera.position.lerp(camGoal.pos, 0.09);
      controls.target.lerp(camGoal.target, 0.09);
      if (camera.position.distanceTo(camGoal.pos) < 0.05) camGoal = null;
    }
    controls.update();
    renderer.render(scene, camera);
  }
  applyState();
  animate();
})();
</script>
</body>
</html>
"""
    return html.replace("__HEIGHT__", str(int(height_px)))
