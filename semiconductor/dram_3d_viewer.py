"""Interactive CATIA/CAD-style Three.js WebGL 3D Viewer for a 6F² BCAT DRAM 1T1C Cell Array."""

from __future__ import annotations

VIEWER_3D_REV = "s11_skhynix_8step_m0"


def build_dram_3d_cad_html(height_px: int = 760) -> str:
    """Return a self-contained HTML5 + Three.js r128 3D CAD viewer with clickable 1T1C circuit inspector."""
    html = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>SK하이닉스 1cnm 6F² DRAM (BG) 3D CAD Viewer</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100vh; min-height: __HEIGHT__px; overflow: hidden;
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
    font-size: 12.5px; font-weight: 800; letter-spacing: 0.06em; color: #38bdf8;
    padding: 0 6px; text-transform: uppercase;
  }
  .btn {
    border: 1px solid rgba(148,163,184,0.24);
    background: rgba(30,41,59,0.88); color: #e2e8f0;
    font-size: 12.5px; font-weight: 600;
    padding: 5px 10px; border-radius: 6px; cursor: pointer;
    transition: all 0.14s ease;
  }
  .btn:hover { background: rgba(56,189,248,0.22); border-color: rgba(56,189,248,0.55); color: #fff; }
  .btn.active { background: #0284c7; border-color: #38bdf8; color: #fff; }
  .btn.play { background: #059669; border-color: #34d399; color: #fff; }
  .btn.play:hover { background: #047857; }
  .btn.furnace-both.active { background: linear-gradient(90deg, #0891b2, #db2777); border-color: #f472b6; color: #fff; }
  .btn.furnace-nit.active { background: #0891b2; border-color: #22d3ee; color: #fff; }
  .btn.furnace-poly.active { background: #be185d; border-color: #f472b6; color: #fff; }
  .btn.fs-btn { background: rgba(14,116,144,0.45); border-color: rgba(56,189,248,0.5); color: #e0f2fe; }
  .btn.fs-btn.active { background: #0369a1; border-color: #7dd3fc; color: #fff; }
  .toolbar-sep { width: 1px; height: 16px; background: rgba(148,163,184,0.28); margin: 0 2px; }

  /* Left Control Dock */
  .hud-left {
    position: absolute; top: 62px; left: 10px; width: 264px;
    max-height: calc(100vh - 118px); overflow-y: auto;
    background: rgba(15, 23, 42, 0.84);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 12px; padding: 12px 13px;
    z-index: 20; box-shadow: 0 10px 28px rgba(0,0,0,0.40);
  }
  .sec-title {
    font-size: 11.5px; font-weight: 800; letter-spacing: 0.06em;
    color: #cbd5e1; text-transform: uppercase; margin: 8px 0 5px 0;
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
    display: flex; align-items: center; gap: 6px; font-size: 12.5px; color: #e2e8f0;
    padding: 4px 5px; border-radius: 5px;
  }
  .layer-item:hover { background: rgba(148,163,184,0.14); }
  .layer-item.selected { background: rgba(56,189,248,0.22); color: #f8fafc; }
  .layer-label { cursor: pointer; flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .swatch { width: 9px; height: 9px; border-radius: 2px; flex-shrink: 0; }
  .ftag {
    font-size: 8.5px; font-weight: 800; padding: 1px 4px; border-radius: 4px;
    letter-spacing: 0.03em; flex-shrink: 0; line-height: 1.25;
  }
  .ftag.nit { background: rgba(6,182,212,0.22); border: 1px solid rgba(34,211,238,0.55); color: #67e8f9; }
  .ftag.poly { background: rgba(236,72,153,0.22); border: 1px solid rgba(244,114,182,0.55); color: #f9a8d4; }
  .layer-item input { accent-color: #38bdf8; cursor: pointer; }
  .divider { border-top: 1px solid rgba(148,163,184,0.16); margin: 8px 0; }

  /* Right Circuit + Engineering Inspector */
  .hud-right {
    position: absolute; top: 62px; right: 10px; width: 364px;
    max-height: calc(100vh - 108px); overflow-y: auto;
    background: rgba(15, 23, 42, 0.88);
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

  .ins-kicker { font-size: 11px; font-weight: 800; color: #38bdf8; letter-spacing: 0.06em; text-transform: uppercase; }
  .ins-title { font-size: 15.5px; font-weight: 800; color: #f8fafc; margin-top: 2px; line-height: 1.32; }
  .ins-sub { font-size: 12px; color: #cbd5e1; margin-top: 2px; }
  .ins-analogy-box {
    margin-top: 8px; padding: 9px 11px; border-radius: 8px;
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(251, 191, 36, 0.38);
    font-size: 12.6px; line-height: 1.56; color: #fef3c7;
  }
  .ins-analogy-box b { color: #fcd34d; }
  .ins-circuit-box {
    margin-top: 7px; padding: 9px 11px; border-radius: 8px;
    background: rgba(14, 165, 233, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.34);
    font-size: 12.6px; line-height: 1.58; color: #e0f2fe;
  }
  .ins-circuit-box b { color: #7dd3fc; }
  .ins-param-box {
    margin-top: 6px; padding: 7px 10px; border-radius: 8px;
    background: rgba(16, 185, 129, 0.10);
    border: 1px solid rgba(52, 211, 153, 0.28);
    font-size: 12px; line-height: 1.5; color: #d1fae5;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  .ins-row {
    margin-top: 7px; padding-top: 7px; border-top: 1px dashed rgba(148,163,184,0.2);
    font-size: 12.4px; line-height: 1.54; color: #e2e8f0;
  }
  .ins-row b { color: #f8fafc; }
  .ins-defect { color: #fda4af; }
  .ins-furnace-box {
    margin-top: 7px; padding: 9px 11px; border-radius: 8px;
    background: linear-gradient(135deg, rgba(6,182,212,0.16), rgba(236,72,153,0.16));
    border: 1px solid rgba(34,211,238,0.42);
    font-size: 12.4px; line-height: 1.56; color: #f8fafc;
  }
  .ins-furnace-box b { color: #67e8f9; }
  .fchip-wrap { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 6px; }
  .fchip {
    border-radius: 6px; padding: 3px 7px; font-size: 10px; font-weight: 700;
    cursor: pointer; border: 1px solid transparent; transition: all 0.14s ease;
  }
  .fchip.nit { background: rgba(6,182,212,0.20); border-color: rgba(34,211,238,0.55); color: #cffafe; }
  .fchip.nit:hover { background: rgba(6,182,212,0.42); color: #fff; }
  .fchip.poly { background: rgba(236,72,153,0.20); border-color: rgba(244,114,182,0.55); color: #fce7f3; }
  .fchip.poly:hover { background: rgba(236,72,153,0.42); color: #fff; }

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
    <span class="hud-brand">SK하이닉스 1cnm 6F² · BG DRAM CAD</span>
    <button class="btn active" data-cam="iso">등각(ISO)</button>
    <button class="btn" data-cam="top">평면(6F²)</button>
    <button class="btn" data-cam="front">WL 단면</button>
    <button class="btn" data-cam="side">BL 단면</button>
    <button class="btn" data-cam="bg">BG 확대</button>
    <button class="btn" data-cam="sn">SN 확대</button>
    <button class="btn" id="btn-reset">Reset</button>
  </div>
  <div class="hud-group">
    <button class="btn furnace-both" data-furnace="both" title="Furnace NIT(SiN) + POLY(Poly-Si/SiP/SiGe) 동시 하이라이트">🔥 NIT/POLY</button>
    <button class="btn furnace-nit" data-furnace="nit" title="LP-CVD SiN(질화막)만 하이라이트">💎 NIT</button>
    <button class="btn furnace-poly" data-furnace="poly" title="LP-CVD Poly-Si/SiP/SiGe만 하이라이트">🟣 POLY</button>
    <span class="toolbar-sep"></span>
    <button class="btn play" id="btn-play">▶ 자동 적층</button>
    <button class="btn" id="btn-wire">Wireframe</button>
    <button class="btn" id="btn-xray">X-Ray</button>
    <button class="btn" id="btn-labels">라벨</button>
    <span class="toolbar-sep"></span>
    <button class="btn fs-btn" id="btn-fullscreen" title="모니터 전체화면 전환 (ESC로 종료)">⛶ 전체화면</button>
    <button class="btn fs-btn" id="btn-popout" title="새 브라우저 탭에서 전체화면 크기로 열기">↗ 새 창</button>
  </div>
</div>

<!-- Left Control Dock -->
<div class="hud-left">
  <div class="sec-title"><span>공정 적층 단계 (Front→Middle→End)</span><span class="sec-val" id="step-val">8 / 8</span></div>
  <input type="range" id="step-slider" min="1" max="8" step="1" value="8"/>
  <div class="step-badge" id="step-badge">Step 8 [End] · MLM 다층 금속배선</div>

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
  <div class="sec-title">
    <span>개별 레이어 (17개 분리)</span>
    <span style="display:flex; gap:3px;">
      <button class="btn" id="btn-all-on" style="padding:1px 5px; font-size:9px;">전체ON</button>
      <button class="btn" id="btn-all-off" style="padding:1px 5px; font-size:9px;">OFF</button>
    </span>
  </div>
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
      <!-- MLM / External Power & Internal Wiring -->
      <g class="c-node" id="n-beol" data-part="mlc">
        <rect class="hl-bg" x="198" y="6" width="52" height="22" rx="4" fill="rgba(249,115,22,0.16)" stroke="#f97316" stroke-width="1.2"/>
        <text x="224" y="16" text-anchor="middle" fill="#fdba74" font-size="7.1" font-weight="800">MLM(M1·M2)</text>
        <text x="224" y="24" text-anchor="middle" fill="#cbd5e1" font-size="6.0">외부전원·내부배선</text>
        <line class="hl-stroke" x1="224" y1="28" x2="224" y2="48" stroke="#f97316" stroke-width="1.8"/>
      </g>

      <!-- GBL (Cell Bit Line) + BLC (Bit Line Contact) -->
      <g class="c-node" id="n-bl" data-part="bl">
        <rect class="hl-bg" x="4" y="42" width="36" height="22" rx="4" fill="rgba(239,68,68,0.18)" stroke="#ef4444" stroke-width="1.2"/>
        <text x="22" y="51" text-anchor="middle" fill="#fca5a5" font-size="7" font-weight="800">Sense</text>
        <text x="22" y="60" text-anchor="middle" fill="#fca5a5" font-size="6.6" font-weight="700">Amp</text>
        <line class="hl-stroke" x1="40" y1="53" x2="72" y2="53" stroke="#ef4444" stroke-width="2.2"/>
        <text x="55" y="47" text-anchor="middle" fill="#f87171" font-size="6.6" font-weight="800">GBL(BL)</text>
      </g>
      <g class="c-node" id="n-blc" data-part="blc">
        <circle class="hl-fill" cx="74" cy="53" r="4" fill="#fb7185" stroke="#fff" stroke-width="0.7"/>
        <text x="72" y="66" text-anchor="middle" fill="#fda4af" font-size="6.1" font-weight="800">BLC</text>
      </g>

      <!-- Buried Gate (BG · WL recessed trench) -->
      <g class="c-node" id="n-wl" data-part="bg">
        <rect class="hl-bg" x="75" y="4" width="58" height="16" rx="4" fill="rgba(245,158,11,0.18)" stroke="#f59e0b" stroke-width="1.1"/>
        <text x="104" y="14.5" text-anchor="middle" fill="#fcd34d" font-size="6.9" font-weight="800">BG (WL)</text>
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
        <text x="149" y="66" text-anchor="middle" fill="#fde047" font-size="5.5" font-weight="800">SNC2·M0(LP)</text>
      </g>

      <!-- Capacitor SN + Diel(ZAZ) -->
      <g class="c-node" id="n-cap" data-part="sn">
        <line class="hl-stroke" x1="162" y1="36" x2="162" y2="70" stroke="#10b981" stroke-width="3.2"/>
        <line class="hl-stroke" x1="170" y1="36" x2="170" y2="70" stroke="#22d3ee" stroke-width="1.6" stroke-dasharray="3,2"/>
        <text x="166" y="81" text-anchor="middle" fill="#6ee7b7" font-size="6.6" font-weight="800">1C (SN·Diel)</text>
      </g>

      <!-- Top PL (Plate) Electrode -->
      <g class="c-node" id="n-plate" data-part="plate">
        <line class="hl-stroke" x1="178" y1="36" x2="178" y2="70" stroke="#34d399" stroke-width="3.2"/>
        <line class="hl-stroke" x1="178" y1="53" x2="224" y2="53" stroke="#34d399" stroke-width="2"/>
        <line class="hl-stroke" x1="224" y1="48" x2="224" y2="53" stroke="#34d399" stroke-width="2"/>
        <text x="205" y="65" text-anchor="middle" fill="#6ee7b7" font-size="6.2" font-weight="700">PL(Plate)</text>
      </g>

      <!-- ISO Isolation -->
      <g class="c-node" id="n-iso" data-part="iso">
        <rect class="hl-bg" x="12" y="92" width="76" height="24" rx="4" fill="rgba(56,189,248,0.12)" stroke="#38bdf8" stroke-width="1.1" stroke-dasharray="3,2"/>
        <text x="50" y="103" text-anchor="middle" fill="#7dd3fc" font-size="7" font-weight="800">ISO</text>
        <text x="50" y="112" text-anchor="middle" fill="#94a3b8" font-size="6">소자분리막</text>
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
  <div class="ins-sub" id="ins-sub">기계공학 비유로 쉽게 보는 1c nm DRAM (물탱크 + 밸브 + 배관)</div>
  <div id="ins-body">
    <div class="ins-analogy-box">
      <b>🔧 10초 핵심 비유 (DRAM = 물탱크 + 밸브)</b><br/>
      • <b>SN 커패시터(1C)</b> = 0과 1을 물 높이로 담는 <b>물탱크</b><br/>
      • <b>ACT 트랜지스터(1T)</b> = 물탱크를 여닫는 <b>수동 밸브</b><br/>
      • <b>BG(워드라인)</b> = 밸브를 돌리는 <b>손잡이(레버)</b><br/>
      • <b>BL(비트라인)</b> = 물이 흘러나가는 <b>긴 수도관</b>
    </div>
    <div class="ins-circuit-box">
      <b>⚡ 읽고(Read) 쓰는(Write) 원리</b><br/>
      <b>밸브 손잡이(BG)</b>를 돌리면 물탱크(SN) 물이 수도관(BL)으로 퍼집니다. 이때 <b>수위 변화(ΔV)</b>를 끝단의 압력계(Sense Amp)가 재서 “물 가득=1, 빔=0”으로 판별합니다.
    </div>
    <div class="ins-row">
      3D 모델의 아무 부품, 왼쪽 레이어 이름, 위 <b>회로도 박스</b>를 클릭하면 <b>비유 · 쉬운 동작 원리 · 소재 · 공정 · 불량</b>을 자세히 풀어드립니다.
    </div>
  </div>
</div>

<!-- Bottom Hint Bar -->
<div class="hud-bottom">
  <div class="hint-pill">🖱 좌드래그: 회전 · 휠: 확대/축소 · 우드래그: 이동 · 클릭: 3D ↔ 1T1C 회로 설명 연동</div>
  <div class="hint-pill" id="fps-pill">WebGL CAD · SK하이닉스 8대 공정 (Front: ISO·BG·BLC → Middle: GBL·SNC·M0 → End: SN·MLM)</div>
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

  // Full Engineering + Circuit Metadata Catalog (Mechanical-Engineering Friendly!)
  const PART_INFO = {
    sub: {
      kicker: "STEP 1 [FRONT] · SI WAFER",
      short: "P-Si 기판 (바닥 지반)",
      title: "P-type Si Substrate (실리콘 기판)",
      sub: "셀(Cell)과 페리(Peri)가 함께 올라가는 단결정 실리콘 웨이퍼",
      circuitNode: "n-sub",
      layerKey: "sub",
      analogy: "건물로 치면 ‘암반 기초 지반’, 유체 배관으로 치면 ‘기준 수압(음압) 탱크’입니다. 바닥 압력을 살짝 낮게(-0.5V) 잡아두어 밸브 주변에서 물이 엉뚱한 곳으로 새지 않게 눌러줍니다.",
      circuitRole: "모든 스위치 트랜지스터(1T) 아래를 받치는 몸체(Body)입니다. 여기에 약한 음전압(V_BB)을 걸어 두면 전기적인 ‘흡입 압력’이 작용해 전자가 의도치 않은 곳으로 흘러나가는 누설을 막아줍니다. 덕분에 물탱크(커패시터)의 전하가 더 오래 버티는 시간(tREF, 데이터 보존시간)이 늘어납니다.",
      elecParams: "V_BB ≈ -0.5~-0.8V(누설 억제용 바닥 음압) · tREF 32~64ms(0.03~0.06초마다 재충전 필요)",
      material: "단결정 실리콘 P-Si (결함 없는 순도 99.9999999% 웨이퍼)",
      process: "실리콘 잉곳 성장 → 얇게 절단/연마 → 붕소(B) 이온 주입(Well 형성)",
      defect: "실리콘 결정 결함이나 금속 불순물이 섞이면 미세한 ‘핀홀(누수 구멍)’이 생겨 전하가 빨리 빠져나가 데이터 보존(tREF) 불량이 납니다.",
      desc: "모든 DRAM 셀이 올라가는 단결정 실리콘 바닥 웨이퍼입니다."
    },
    iso: {
      kicker: "STEP 1 [FRONT] · ISO (ISOLATION)",
      short: "ISO (소자분리막)",
      title: "ISO (Isolation · 소자분리 공정)",
      sub: "실리콘(Si)을 식각해 셀 액티브 영역을 생성하는 격벽",
      circuitNode: "n-iso",
      layerKey: "iso",
      analogy: "옆집 배관과 물이 섞이지 않게 땅을 파고 콘크리트 방수벽을 세운 것과 같습니다. 벽 두께는 나노미터급으로 얇지만, 옆 셀과의 간섭을 완벽히 막아야 합니다.",
      circuitRole: "전기가 통하지 않는 절연 유리막(SiO₂)으로 각 셀(ACT) 사이를 뚝 떼어놓습니다. 이 벽이 튼튼하지 않으면 옆 셀의 전류가 타고 넘어오는 ‘혼선(Leakage/Punch-through)’이 생겨 옆 칸의 0/1 데이터가 망가집니다.",
      elecParams: "절연 저항 → 무한대에 가까울수록 좋음 · 옆 셀 누설전류 차단",
      material: "SiO₂ 절연 산화막(SOD/HDP-CVD) + SiN(질화규소) 보호 라이너",
      process: "좁은 도랑 파기(STI 식각) → 도랑 벽 산화 코팅 → 절연막 채움(Gap-fill) → 윗면 평평하게 갈아내기(CMP)",
      furnaceInfo: "💎 NIT 담당: STI 벽면 LP-CVD SiN 라이너 & Pad SiN 하드마스크. 얇은 도랑 벽에 단차피복성(Step Coverage)이 좋은 질화막을 발라 산화막 부피 팽창 스트레스(Stress)와 Active 가장자리 변형을 막아줍니다.",
      defect: "도랑 안쪽에 빈 공간(Void)이나 이음새(Seam)가 생기면 그 틈으로 전기가 새어 인접 셀 불량이 됩니다. CMP 연마가 과하면(Dishing) 윗면 높이가 들쭉날쭉해집니다.",
      desc: "옆 셀과 전기적으로 섞이지 않도록 파서 채운 방수 격벽입니다."
    },
    act: {
      kicker: "STEP 1 [FRONT] · CELL ACTIVE (S/D)",
      short: "Cell Active (셀 액티브 · 1T)",
      title: "Cell Active (6F² 대각선 셀 액티브 영역 · S/D)",
      sub: "ISO 식각으로 생성된 알약 모양 액티브 & S/D(Source/Drain)",
      circuitNode: "n-tr",
      layerKey: "act",
      analogy: "배관 한가운데 달린 ‘U자형 체크밸브 몸통’입니다. 위에서 매립 게이트(BG)가 U자 홈을 파고 들어와 물길이 아래로 길게 꺾였기 때문에, 밸브를 잠갔을 때 물이 훨씬 덜 샙니다. 대각선 한 덩어리에 중앙(BLC) 1개와 양끝(SNC1) 2개를 붙여 공간을 2배로 아낍니다.",
      circuitRole: "1T1C에서 ‘1T(트랜지스터=스위치 밸브)’ 역할을 합니다. 중앙(Source)과 양끝(Drain)은 평소 전류가 못 흐르다가, 매립 게이트(BG)에 (+)전압을 걸면 하부 U자 실리콘 길(Channel)에 ‘전자 고속도로’가 열려 수도관(BL)과 물탱크(SN) 사이로 전하가 이동합니다. 6F² 구조라 한 섬에 셀 2개가 같이 삽니다.",
      elecParams: "켜졌을 때 유량(I_on) ↑ = 빠른 읽기/쓰기 · 잠갔을 때 누수(I_off) < 1fA(1조분의 1A 이하)",
      material: "불순물 도핑 실리콘(하부 p-Body U자 통로 + 상부 3분할 n+ 접합)",
      process: "SPT (Spacer Patterning · SADP/SAQP) → 대각선 섬 절단 → 이온 주입",
      defect: "실리콘 섬이 너무 가늘게 끊기거나(Pinch) 옆 섬과 붙으면(Bridge) 밸브가 아예 안 열리거나 항상 열린 채 고장 납니다.",
      desc: "Buried Gate 트렌치로 U자 채널이 형성된 최신 1b/1c nm Active 섬입니다."
    },
    bg: {
      kicker: "STEP 2 [FRONT] · BG (BURIED GATE)",
      short: "BG (매립 게이트 · WL)",
      title: "BG (Buried Gate · 워드라인 Word Line)",
      sub: "워드라인과 전자 이동 채널(U자)을 구현하는 땅속 매립 게이트",
      circuitNode: "n-wl",
      layerKey: "bg",
      analogy: "밸브 손잡이(전기 스위치 선)를 지상에 두지 않고 도로(실리콘) 땅속에 아예 파묻은 ‘지하 매립 배관 밸브’입니다. 지상의 수도관(BL)과 거리가 멀어져 서로 전기적 노이즈 간섭을 주지 않고, 아랫부분은 저항이 낮은 구리급 금속(W/Mo), 윗부분은 누수를 막는 특수 층(Low-GIDL Poly)으로 이중 설계했습니다.",
      circuitRole: "수천 개의 밸브를 가로 한 줄로 동시에 켜고 끄는 ‘행(Row) 선택 제어선’입니다. 읽거나 쓸 때만 높은 수압(+V_PP ≈ 2.8~3.2V)으로 밸브를 확 열고, 대기 때는 음압(-V_BBW ≈ -0.3V)으로 꽉 잠급니다. 상단 Low-GIDL 층은 밸브 틈새에 강한 압력이 걸려 전자가 억지로 새어나가는 현상(GIDL)을 완화합니다. 참고로 ISO 위를 그냥 지나가는 Passing WL(PWL)은 옆 칸 밸브를 계속 흔들어 데이터가 뒤집히는 ‘Row Hammer’ 불량의 원인이 됩니다.",
      elecParams: "V_PP(여는 전압) +2.8~3.2V · V_BBW(잠그는 음전압) -0.3V · 저항(R_WL) ↓ · 기생간섭(C_WL-BL) ↓",
      material: "①Gate Ox(얇은 절연막) ②하부 TiN+W/Mo(고속 전도) ③상부 Low-GIDL Poly(누설 완화) ④Flush SiN Cap(지상 마감 뚜껑)",
      process: "깊은 홈 파기(Recess 식각) → 절연 산화막 → 금속 채움 후 절반 깎아내기 → 상부 Poly 채움 → 뚜껑 SiN 평탄화(CMP)",
      furnaceInfo: "🟣 POLY + 💎 NIT 핵심 담당: 하부 금속 위 상부 Low-GIDL Work-Function Poly-Si(누수 억제)와 최상단 Flush SiN Capping(좁은 도랑 Seam/Void-Free Gap-fill & CMP 보호막)을 모두 Vertical Furnace로 증착합니다.",
      defect: "GIDL(밸브 틈 누수→데이터 빨리 소실), Row Hammer(옆줄 반복 조작으로 옆 칸 데이터 변조), 금속 속 빈 공간(Seam)으로 단선.",
      desc: "Active 실리콘 표면 아래 완전히 매립된 최신 4층 Dual-WF 게이트입니다."
    },
    blc: {
      kicker: "STEP 3 [FRONT] · BLC (BIT LINE CONTACT)",
      short: "BLC (비트라인 콘택)",
      title: "BLC (Bit Line Contact · 액티브–BL 연결점)",
      sub: "Front Etch 3단계 · 셀 액티브 중앙 ↔ 비트라인 연결점",
      circuitNode: "n-blc",
      layerKey: "blc",
      analogy: "땅속 밸브(ACT 중앙)와 지상의 긴 수도관(BL)을 수직으로 바로 꽂아주는 ‘엘보 피팅(직결 파이프)’입니다. 최신 1b/1c nm에서는 아랫부분은 실리콘과 부드럽게 붙는 재질(BLC1), 윗부분은 흐름이 빠른 금속(BLC2)으로 2단 구성해 손상과 마찰을 모두 줄입니다.",
      circuitRole: "전류가 지나가는 첫 번째 수직 통로입니다. 이 연결부의 마찰(접촉 저항 R_c)이 크면 물탱크에 물을 채우거나 빼는 속도가 느려져 메모리 반응 속도(tRCD, tWR 타이밍)가 떨어집니다. 바로 옆 SNC1이나 아래 BG와 아주 가깝기 때문에 절연 간격이 핵심입니다.",
      elecParams: "접촉 저항(R_c) 최소화 · 속도 지표(tRCD/tWR) 직결 · 옆 콘택과 쇼트(합선) 방지",
      material: "하부 Poly-Si(SiP) + 중간 오믹 계면(TiSi₂/TiN) + 상부 W 플러그 + 측벽 SiN Liner",
      process: "수직 구멍 뚫기 → 측벽 SiN Liner 증착/에치백 → BLC1(Poly)/BLC2(W) 분할 채움 → CMP",
      furnaceInfo: "🟣 POLY + 💎 NIT 담당: ① 하부 In-situ Doped Poly-Si(SiP) 플러그로 저손상 접합·저항(R_c)을 확보하고, ② 홀 측벽에 초박막 BLC Sidewall SiN Liner를 입혀 바로 옆 SNC1과의 누설·단락(BLC-SNC Short) 및 산화 침투를 차단합니다.",
      defect: "구멍 위치가 비뚤어지면(Misalign) 옆 밸브나 SNC1과 합선(Short)되거나, 바닥 접촉이 좁아져 저항이 급증합니다.",
      desc: "Active 중앙과 Bit Line을 수직으로 직결하는 첫 번째 콘택입니다."
    },
    bl: {
      kicker: "STEP 4 [MIDDLE] · GBL (PERI GATE + CELL BL)",
      short: "GBL (Peri Gate + Cell BL)",
      title: "GBL (Peri Gate + Cell Bit Line)",
      sub: "Middle Etch 1단계 · 셀 비트라인과 페리(Peri) 게이트 동시 형성",
      circuitNode: "n-bl",
      layerKey: "bl",
      analogy: "아파트 복도처럼 길게 뻗어 수천 개 물탱크(셀)가 같이 연결된 ‘메인 수도관’입니다. 관 양옆에 절연벽 대신 빈 공기층(Air-Gap)을 넣어 옆 수도관과 간섭(진동·전자기 결합)이 생기지 않게 띄워놓습니다.",
      circuitRole: "평소에 기준 수압(VDD의 절반 = 0.5V 안팎)으로 절반만 채워둡니다. 밸브(BG)가 열리면 물탱크(SN)와 수도관(BL)의 물이 섞이며 수위가 살짝 올라가거나 내려가는데(전하 공유, Charge Sharing), 이 미세한 높이 변화(ΔV)를 끝단의 초고감도 센서(Sense Amp)가 키워서 ‘1’과 ‘0’을 읽습니다. 수도관 자체가 머금는 불필요한 물 부피(기생용량 C_BL)가 작을수록 수위 변화(ΔV)가 커져 읽기 쉬워지므로 Air-Gap(공기층, 간섭 최소)을 씁니다. 배관 저항을 줄이기 위해 텅스텐(W)에서 몰리브덴(Mo)/루테늄(Ru)으로 갈아타는 중입니다.",
      elecParams: "읽기 신호 ΔV = [탱크 용량 ÷ (탱크+배관 용량)] × 절반 전압 · C_BL(배관 간섭) ↓ · R_BL(마찰) ↓",
      material: "TiN + 텅스텐(W, 차세대 Mo/Ru) + NAN(SiN-Air-SiN) 다중 스페이서 + 상단 SAC SiN Cap",
      process: "배선층·SiN Cap 적층 → BG와 90° 직교 식각 → N-O-N 스페이서 증착 후 중간 산화막 제거(Air-Gap) & 상단 SiN 봉인",
      furnaceInfo: "💎 NIT 핵심 복합 공정: ① 상단 두꺼운 GBL Capping SiN(SAC 식각 방패막), ② 측벽 N-O-N → N-A-N(내측 SiN · Air-Gap · 외측 SiN/Low-k SiBN·SiCN) 초박막 다중 스페이서, ③ 공기 터널 상단을 덮어 밀봉하는 Air-Gap Sealing SiN까지 고난도 NIT 공정이 집중됩니다.",
      defect: "옆 SNC2와 합선(BL-SNC Bridge)되거나 Air-Gap이 무너지면 신호 크기(Sensing Margin)가 줄어 0과 1을 헷갈립니다.",
      desc: "셀의 미세 전하를 Sense Amp로 전달하는 핵심 신호 배관입니다."
    },
    snc1: {
      kicker: "STEP 5 [MIDDLE] · SNC 1단 (STORAGE NODE CONTACT)",
      short: "SNC1 (하부 완충 연결점)",
      title: "SNC1 (하부 Storage Node Contact)",
      sub: "Middle Etch 2단계 · 셀 액티브–스토리지 노드 하부 Poly/SiP",
      circuitNode: "n-snc1",
      layerKey: "snc1",
      analogy: "실리콘 파이프(ACT)에 쇠파이프(금속)를 바로 용접하면 녹·열변형(누수)이 생기기 때문에, 중간에 실리콘과 성질이 똑같은 ‘연질 완충 어댑터(Poly-Si/SiP)’를 먼저 끼워 넣은 구조입니다.",
      circuitRole: "최신 1b/1c nm DRAM은 SNC를 1단(SNC1)+2단(SNC2)으로 쪼갭니다. SNC1은 Active 실리콘과 직접 맞닿아 물리적 손상과 금속 원자의 침투를 막아주는 ‘방파제’입니다. 덕분에 밸브가 잠겼을 때 누설전류(GIDL)가 줄어들어 물탱크의 물(데이터)을 훨씬 오래 유지(tREF 상승)합니다.",
      elecParams: "접합 손상 최소 · 금속 오염 차단 · 데이터 보존시간(tREF) ↑ · 누설(GIDL) ↓",
      material: "인(P) 도핑된 다결정 실리콘 (Poly-Si / SiP)",
      process: "BL 사이 1차 좁은 틈 식각 → 부드러운 표면 세정 → Poly-Si 채움 → 중간 높이까지 깎아내기(Recess)",
      furnaceInfo: "🟣 POLY 핵심 담당: 좁고 깊은 홀 바닥까지 Void 없이 In-situ Doped Poly-Si/SiP를 채우는 대표 LP-CVD Furnace 공정입니다. 도핑 균일도와 계면 자연산화막 제어가 tREF와 저항을 좌우합니다.",
      defect: "식각이 너무 깊으면(과식각) Active 접합이 손상돼 누설이 급증하고, 옆 BL과 간격이 좁으면 합선(Short)됩니다.",
      desc: "Active 양끝에 부드럽게 붙어 누설·금속 확산을 막는 1단 콘택입니다."
    },
    snc2: {
      kicker: "STEP 5 [MIDDLE] · SNC 2단 & FENCE SiN",
      short: "SNC2 (상부 금속 연결점)",
      title: "SNC2 (상부 Storage Node Contact)",
      sub: "TiSi₂/TiN 오믹 계면 + W/Mo 저저항 플러그 + Fence/Spacer SiN",
      circuitNode: "n-snc2",
      layerKey: "snc2",
      analogy: "완충 어댑터(SNC1) 위로 끼우는 ‘매끈한 대구경 스테인리스 직관(금속)’입니다. 두 파이프가 만나는 이음새에 전기가 잘 통하게 하는 특수 용접층(TiSi₂ 실리사이드)을 얇게 발라 마찰 저항을 확 낮춥니다.",
      circuitRole: "SNC1에서 상부 랜딩패드(LP)까지를 저항 낮은 금속(W 또는 차세대 Mo)으로 이어주는 고속 통로입니다. BL 양옆 틈이 너무 좁아서 일반 드릴 대신, BL 뚜껑(SiN Cap)이 깎이지 않는 특수 식각액으로 저절로 구멍을 맞히는 ‘자가정렬 식각(SAC)’ 기술을 씁니다.",
      elecParams: "직렬 저항(R_SNC2) 최소 · SNC1↔SNC2 계면 오믹 접합 · BL–SNC2 단락 방지(SAC 마진)",
      material: "Ti/TiN (TiSi₂ 이음새) + W/Mo 플러그 + SNC Fence SiN + SNC2 Sidewall/Sealing SiN",
      process: "BL 사이 골짜기에 SNC Fence SiN 칸막이 매립 → 상부 SAC 식각 → SNC2 측벽 SiN Spacer & Air-Gap Sealing → Ti/TiN + W/Mo 채움 → CMP",
      furnaceInfo: "💎 NIT 핵심 담당 (SNC2 구간): ① SNC Fence SiN — GBL 사이 긴 골짜기를 앞뒤 셀별로 뚝뚝 끊어 개별 콘택 홀로 분리하는 절연 칸막이 질화막(좁은 틈 Void-Free 매립 & SAC 식각 내성 필수), ② SNC2 Sidewall Spacer & Air-Gap Sealing SiN — SNC2 금속(W/Mo)과 세정액이 옆 BL Air-Gap으로 침투하지 못하게 막고 기생용량(C_BL-SNC)을 낮추는 초박막 질화막(SiN / Low-k SiBN·SiCN).",
      defect: "Fence SiN 내부 Void나 측벽 SiN 손상 시 앞뒤 SNC끼리 붙거나 BL Air-Gap이 뚫려 치명적 쇼트가 나며, 계면 산화막 잔류 시 저항이 치솟습니다.",
      desc: "SNC1과 랜딩패드(LP)를 저저항 금속으로 잇는 2단 콘택입니다."
    },
    lp: {
      kicker: "STEP 6 [MIDDLE] · M0 (셀 SN 연결점 · SNLP)",
      short: "SNLP (셀 SN 연결 패드)",
      title: "SNLP (M0 단계 셀 스토리지 노드 연결점)",
      sub: "Middle Etch 3단계 · 벌집(Honeycomb) 배열 재배치 패드",
      circuitNode: "n-snc2",
      layerKey: "lp",
      analogy: "좁고 비스듬하게 올라온 파이프(SNC2) 위에 넓고 평평한 ‘철골 받침판(베이스 플레이트)’을 조금씩 엇갈리게 얹어, 그 위에 굵은 원통 물탱크(SN)들을 벌집처럼 가장 빽빽하게 세울 수 있게 해주는 변환 플레이트입니다.",
      circuitRole: "회로상으로는 SNC2와 SN을 이어주는 단순한 금속 노드이지만, 기하학적으로 매우 중요합니다. 위쪽의 거대한 물탱크(SN)가 쓰러지지 않고 정확히 얹히도록 접착 면적을 넓혀주며, 옆 패드와 닿아 합선(Bridge)되지 않도록 EUV 노광으로 정밀하게 깎아냅니다.",
      elecParams: "패드 간 절연거리 확보 · 정렬 오차(Overlay) < 1.5nm (머리카락 굵기의 5만분의 1)",
      material: "텅스텐(W) / TiN 패드 + LP Isolation SiN + 상부 SN ESL(식각정지막) SiN",
      process: "금속 증착 → EUV 벌집 패터닝 & 상부 SNC2 일부까지 분리 홈(Recess) 식각 → LP Isolation SiN 빈틈 매립/CMP → SN ESL SiN 증착",
      furnaceInfo: "💎 NIT 핵심 담당 (SNLP~SNC2 상단 분리): ① LP Isolation SiN — EUV로 쪼갠 벌집 패드(SNLP) 사이와 상부 SNC2 리세스 홈을 빈틈(Seam/Void) 없이 꽉 채워 인접 패드 간 브릿지를 원천 차단합니다. ② SN ESL(Etch Stop Layer) SiN — 바로 위 60:1 SN 초고종횡비 식각과 Mold 불산(HF) 습식 Dip-out 때 약품이 하부 SNC2/GBL로 절대 뚫고 내려오지 못하게 막는 최후의 방수 바닥판입니다.",
      defect: "LP Isolation SiN 갭필 중 미세 Void가 남으면 옆 패드와 합선(LP Bridge)되거나, 후속 SN 습식 세정액이 스며들어 하부 배선이 녹아내립니다.",
      desc: "좁은 SNC2 간격을 벌집형 커패시터 배열로 넓혀주는 금속 받침판입니다."
    },
    sn: {
      kicker: "STEP 7 [END] · SN (STORAGE NODE)",
      short: "SN (스토리지 노드 · 하부전극)",
      title: "SN (Storage Node · 유전체의 하부 전극)",
      sub: "End Etch 1단계 · 셀 캐퍼시티(Capacity) 저장 기둥 (AR > 60:1)",
      circuitNode: "n-cap",
      layerKey: "sn",
      analogy: "좁은 아파트 한 평 땅에 물을 최대한 많이 담으려고, 바닥 넓이는 그대로 둔 채 하늘로 **60층짜리 초고층 원통 물탱크**를 세운 것과 같습니다(높이÷지름 비율 = 60:1 이상). 기계적으로 바람·장력에 쓰러지기 직전의 극한 구조물입니다.",
      circuitRole: "1T1C에서 ‘1C(데이터 그릇)’입니다. 전자가 가득 차면 1, 비면 0으로 기억합니다. 칩이 작아지면 바닥 면적(A)이 줄어들어 물탱크 용량(Cs)도 줄기 때문에, 용량을 지키려고 기둥을 하늘 높이 세우고 외벽을 얇은 고유전막(ZAZ)으로 감쌉니다. 용량 Cs가 커야 읽기 신호(ΔV)가 뚜렷하고 방사선 등 노이즈(Soft Error)에도 데이터가 안 날아갑니다.",
      elecParams: "용량 Cs = ε₀·k·면적(A) ÷ 두께(d) > 10 fF(펨토패럿) · 높을수록(A↑) 유리",
      material: "ALD TiN (원자 한 층씩 얇게 바른 초박막 전도성 금속 껍데기)",
      process: "임시 거푸집(Mold 산화막) 높게 쌓기 → 60:1 수직 드릴 식각(HARC) → 내부 TiN 코팅 → 거푸집 녹여내기(Wet Dip-out)",
      defect: "거푸집을 녹여 말릴 때 물의 표면장력 때문에 기둥끼리 휘어 붙는 ‘쓰러짐(Leaning/Bridge)’이 DRAM 최대 수율 불량입니다.",
      desc: "실제 0과 1의 전하를 저장하는 초고층 원통/기둥 하부 전극입니다."
    },
    sup: {
      kicker: "STEP 7 [END] · SN SUPPORTER",
      short: "Supporter (3단 질화막 지지대)",
      title: "Supporter (상·중·하 3단 SiN 수평 지지망)",
      sub: "뉴스룸 SN 단면 SEM 속 수평 지지 띠 · Leaning/Bridge 방지",
      circuitNode: "n-cap",
      layerKey: "sup",
      analogy: "60층짜리 얇은 기둥들이 바람(세정액 표면장력)에 도미노처럼 쓰러지지 않도록, **20층·40층·55층마다 콘크리트 슬래브(수평 버팀망)로 단단히 묶어놓은 건축 구조 브레이싱**입니다.",
      circuitRole: "직접 전류를 흘리는 전기 부품은 아니지만, 만약 기둥 2개가 쓰러져 서로 닿으면(Short) 두 물탱크의 물이 섞여 버립니다. 그래서 3단 지지망이 기둥 간 물리적·전기적 독립성을 끝까지 지켜줍니다.",
      elecParams: "셀 간 기둥 충돌(Short) = 0 · 기계적 좌굴(Buckling) 강성 확보",
      material: "SiN / SiCN (세정액에 녹지 않는 단단한 질화규소 격자망)",
      process: "거푸집(Mold) 쌓을 때 중간중간 SiN 층 삽입 → 나중에 구멍을 뚫어 거푸집만 녹여냄",
      furnaceInfo: "💎 NIT 대표 핵심 담당: 60층 높이 SN 기둥이 세정액 표면장력으로 쓰러지지 않게 묶는 3단 SiN 지지망입니다. 막 응력(Tensile/Compressive Stress)을 정밀 제어해야 웨이퍼 휨(Warpage)과 기둥 붕괴(Leaning)를 동시에 잡을 수 있습니다.",
      defect: "지지망에 미세 균열(Crack)이 가거나 얇게 깎이면 거푸집 제거 후 여러 기둥이 무더기로 쓰러집니다.",
      desc: "거푸집 제거 시 높은 SN 기둥이 쓰러지지 않게 묶어주는 3단 버팀망입니다."
    },
    zaz: {
      kicker: "STEP 7 [END] · SN 유전체 (DIELECTRIC)",
      short: "유전체/ZAZ (고유전막)",
      title: "유전체 · High-k Dielectric (ZAZ)",
      sub: "스토리지 노드 위 데이터 저장용 ZrO₂/Al₂O₃/ZrO₂ 3층 막",
      circuitNode: "n-cap",
      layerKey: "zaz",
      analogy: "물탱크(SN) 바깥벽을 ‘물 한 방울 안 새면서 에너지는 엄청 많이 담는 초박막 특수 고무막’으로 감싼 층입니다. 두 전극(SN과 Plate)이 서로 닿지 않게 막으면서 전기 저장량(유전율 k)을 극대화합니다.",
      circuitRole: "커패시터는 ‘금속(SN) – 절연막(ZAZ) – 금속(Plate)’ 샌드위치입니다. 일반 유리막(SiO₂)보다 전기 저장 능력이 훨씬 좋아 두께가 아주 얇아도 누설전류 없이 큰 정전용량(Cs)을 만들어냅니다.",
      elecParams: "EOT < 0.5nm(유리막 환산 초박막 두께) · 유전율(k) ↑ · 누설(I_leak) ↓",
      material: "ALD ZAZ (지르코니아 / 알루미나 / 지르코니아 3층)",
      process: "원자층 증착(ALD)으로 초균일 코팅 → 열처리 결정화",
      defect: "막 결함이 생기면 미세 누수(I_leak)가 발생하거나, 장기간 사용 시 절연이 뚫려(TDDB) 셀이 고장 납니다.",
      desc: "SN 외벽을 감싼 나노 두께 고유전율 3층 절연막입니다."
    },
    plate: {
      kicker: "STEP 7 [END] · PL (CAP 상부전극)",
      short: "PL/Plate (상부 공통전극)",
      title: "PL · Plate (커패시터 상부 공통전극)",
      sub: "셀 캐퍼시티(Capacity) 최종 완성 전극 (V_CP = VDD/2)",
      circuitNode: "n-plate",
      layerKey: "plate",
      analogy: "수억 개의 60층 원통 물탱크 전체 위를 하나의 거대한 금속 지붕으로 한꺼번에 덮어씌운 구조입니다.",
      circuitRole: "모든 셀 커패시터의 반대쪽 전극을 한 장으로 묶어, 정확히 절반 전압(V_CP = VDD/2)을 인가합니다. 덕분에 0V를 담든 1V를 담든 유전막(ZAZ)이 버텨야 하는 최대 전압 스트레스가 절반으로 줄어들어 10년 이상 수명이 보장됩니다.",
      elecParams: "V_CP = VDD/2 (막 스트레스 절반 감소) · 수명(TDDB) 10년+",
      material: "ALD TiN + SiGe(실리콘게르마늄) 갭필 전극",
      process: "기둥 사이 빈 공간 전체를 ALD/CVD 금속으로 빈틈없이 채움 → 평탄화",
      furnaceInfo: "🟣 POLY(SiGe) 담당: TiN 전극 바깥의 초고종횡비 기둥 사이 틈새를 Furnace LP-CVD SiGe/Poly-Si로 Void 없이 꽉 채워(Gap-fill) 전기 저항과 열·기계적 안정성을 확보합니다.",
      defect: "기둥 사이 좁은 틈에 빈 공간(Void)이 생기면 Plate 저항이 상승하고 열·신뢰성이 떨어집니다.",
      desc: "모든 SN 커패시터 위를 하나로 덮는 공통 상부 전극입니다."
    },
    mlc: {
      kicker: "STEP 8 [END] · MLM (MC / MLC 수직 콘택)",
      short: "MC/MLC (MLM 수직 콘택)",
      title: "MC / MLC · MLM 상부 수직 메탈 콘택",
      sub: "커패시터 상부(PL) 및 하부 페리 M0 배선 ↔ M1 연결 콘택",
      circuitNode: "n-beol",
      layerKey: "mlc",
      analogy: "높은 60층 물탱크 지붕(PL)과 저 아래 6단계에서 미리 깔아둔 페리 M0 배선에서 옥상 구리 고속도로(M1)로 동시에 뽑아 올리는 수직 엘리베이터 케이블입니다.",
      circuitRole: "셀 커패시터 상부전극(PL)의 기준 전압(V_CP) 통로와, 하부 페리(Peri) 영역 M0 배선의 제어 신호를 상부 MLM(M1/M2) 다층 배선으로 끌어올립니다.",
      elecParams: "깊은 페리 MC 홀 Not Open 방지 · 접촉 저항(R_c) 최소화",
      material: "TiN 배리어 + 텅스텐(W) 수직 플러그",
      process: "두꺼운 층간 절연막 CMP 평탄화 → 셀 PL 및 페리 M0까지 수직 홀 식각 → W 매립",
      defect: "깊이가 깊은 페리 콘택이 바닥 M0까지 안 뚫리면(Not Open) 회로 연결 끊김(Open) 불량이 납니다.",
      desc: "셀 PL 지붕과 하부 페리 M0 배선을 옥상 MLM으로 연결하는 수직 콘택입니다."
    },
    m0: {
      kicker: "STEP 6 [MIDDLE] · M0 (METAL 0)",
      short: "M0 (페리 S/D·BL 최하단 배선)",
      title: "M0 (Metal 0 · 페리 S/D & BL·SN 연결점)",
      sub: "★SN 커패시터 시공 직전(Middle 3단계)에 형성하는 최하단 W 배선",
      circuitNode: "n-snc2",
      layerKey: "m0",
      analogy: "60층짜리 거대한 물탱크(SN) 아파트를 올리기 전에, 옆에 있는 관리사무소(페리 Peri 주변회로) 바닥의 수도·전기 배관(페리 S/D 및 비트라인 연결선)을 낮은 높이에서 먼저 깔끔하게 깔아두는 선행 배선 공사입니다!",
      circuitRole: "SK하이닉스 공식 공정 순서(ISO–BG–BLC–GBL–SNC–M0–SN–MLM)의 핵심입니다! 옥상이 아니라 SN 커패시터 직전에 ① 페리 영역 S/D(Source/Drain) 연결점, ② 비트라인(BL) 연결점, ③ 스토리지 노드(SN) 연결점을 형성합니다. 60층 커패시터를 먼저 지으면 페리 바닥까지 구멍이 너무 깊어져 Not Open이 나기 때문에 지금 미리 깔아둡니다.",
      elecParams: "페리 S/D 저저항 연결 · 미세 피치 Bridge 방지 · 열에 강한 텅스텐(W) 채택",
      material: "텅스텐(W) + Ti/TiN 오믹 배리어 + 상부 SN ESL SiN 보호막",
      process: "페리 S/D·BL 콘택 식각 → M0 텅스텐 증착 및 미세 배선 식각 → 절연 매립 및 SN ESL SiN 코팅",
      defect: "미세 선폭에서 홀이 덜 뚫리면 Not Open, 배선 간격이 좁아 붙으면 Bridge 불량이 발생합니다.",
      desc: "SN 커패시터 시공 직전에 페리 S/D와 비트라인 연결점을 만드는 최하단 금속배선입니다."
    },
    m1: {
      kicker: "STEP 8 [END] · MLM (M1 내부 배선)",
      short: "M1 (MLM 내부 구리 배선)",
      title: "M1 · MLM 내부 다층 구리 배선",
      sub: "Multi Layer Metal · 칩 내부 고속 신호 배선 (Cu)",
      circuitNode: "n-beol",
      layerKey: "m1",
      analogy: "셀과 페리 관리사무소에서 올라온 수직 케이블(MC/MLC)들을 받아 칩 내부 구역들을 고속으로 엮어주는 ‘왕복 4차선 구리 간선도로’입니다.",
      circuitRole: "SK하이닉스 End Etch 마지막 MLM(Multi Layer Metal) 단계 중 '내부 배선'을 담당합니다. 텅스텐보다 전기 저항이 훨씬 낮은 구리(Cu)를 써서 신호 지연(RC Delay)을 최소화합니다.",
      elecParams: "Cu 저저항 · 저온 SiCN 확산방지 · RC Delay 최소화",
      material: "구리(Cu) + TaN 확산 방지벽 + Low-k 절연막 + PE-SiCN 캡",
      process: "Dual Damascene 식각 → TaN/Seed → 구리 전해도금(ECP) → Cu CMP",
      defect: "구리 도금 속 기포(Void)나 연마 과다(Dishing/Erosion)로 저항 산포 및 EM 단선 위험이 생깁니다.",
      desc: "칩 내부 회로 신호를 고속 전달하는 MLM 1차 구리 배선층입니다."
    },
    m2: {
      kicker: "STEP 8 [END] · MLM (M2+ 외부 공급 전원)",
      short: "M2+ (MLM 외부 공급 전원선)",
      title: "M2+ · MLM 외부 공급 전원 버스",
      sub: "Multi Layer Metal · 외부 공급 전원 분배 및 전공정 마무리",
      circuitNode: "n-beol",
      layerKey: "m2",
      analogy: "옥상 맨 위에 깔린 ‘왕복 8차선 초고압 메인 송전선’입니다. 외부에서 들어오는 전력을 전압 손실 없이 칩 구석구석 공급하며 웨이퍼 전공정을 최종 마무리합니다.",
      circuitRole: "SK하이닉스 뉴스룸 정의 그대로 '외부 공급 전원과 내부 배선을 형성하는 것을 끝으로 전체 공정을 마무리'하는 최상부 구리 버스입니다. 위에 방수 보호막(Passivation SiN)을 덮으면 단층 DRAM 완성!",
      elecParams: "IR Drop(전압 강하) ↓ · 고전류 허용량(EM 수명) ↑",
      material: "두꺼운 구리(Cu) + TaN 방지벽 + 최상단 보호막(Passivation SiN)",
      process: "상부 비아 및 넓은 전원 트렌치 식각 → 구리 도금(ECP) → Cu CMP → Passivation SiN",
      defect: "고전류가 장시간 흐르면 전자 바람에 구리 원자가 밀려 빈틈(Void)이 생기는 EM 불량 위험이 있습니다.",
      desc: "외부 공급 전원을 칩 전역에 분배하며 전공정을 마무리하는 최상부 구리 배선입니다."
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
    m.userData.furnaceTag = opts.furnaceTag || null;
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
    { key: "sub",   name: "SUB · P-Si 기판",          color: "#475569", step: 1, explodeY: -1.80, defaultPart: "sub",   ftags: [],             group: new THREE.Group(), visible: true },
    { key: "iso",   name: "ISO · 소자분리막",         color: "#38bdf8", step: 1, explodeY: -1.00, defaultPart: "iso",   ftags: ["nit"],        group: new THREE.Group(), visible: true },
    { key: "act",   name: "ACT · 셀 액티브(S/D)",     color: "#2563eb", step: 1, explodeY: -0.45, defaultPart: "act",   ftags: [],             group: new THREE.Group(), visible: true },
    { key: "bg",    name: "BG · 매립 게이트(WL)",     color: "#f59e0b", step: 2, explodeY:  0.35, defaultPart: "bg",    ftags: ["nit","poly"], group: new THREE.Group(), visible: true },
    { key: "blc",   name: "BLC · 비트라인 콘택",      color: "#fb7185", step: 3, explodeY:  1.15, defaultPart: "blc",   ftags: ["nit","poly"], group: new THREE.Group(), visible: true },
    { key: "bl",    name: "GBL · Peri Gate+Cell BL",  color: "#ef4444", step: 4, explodeY:  1.85, defaultPart: "bl",    ftags: ["nit"],        group: new THREE.Group(), visible: true },
    { key: "snc1",  name: "SNC1 · 하부 Poly 연결점",  color: "#7c3aed", step: 5, explodeY:  2.55, defaultPart: "snc1",  ftags: ["poly"],       group: new THREE.Group(), visible: true },
    { key: "snc2",  name: "SNC2 · 상부 금속 연결점",  color: "#a855f7", step: 5, explodeY:  3.25, defaultPart: "snc2",  ftags: ["nit"],        group: new THREE.Group(), visible: true },
    { key: "lp",    name: "SNLP · 셀 SN 연결 패드",   color: "#d8b4fe", step: 6, explodeY:  3.90, defaultPart: "lp",    ftags: ["nit"],        group: new THREE.Group(), visible: true },
    { key: "m0",    name: "M0 · 페리 S/D·BL 배선 ★",  color: "#fde047", step: 6, explodeY:  4.35, defaultPart: "m0",    ftags: [],             group: new THREE.Group(), visible: true },
    { key: "sup",   name: "Supporter · 3단 지지망",   color: "#2dd4bf", step: 7, explodeY:  5.10, defaultPart: "sup",   ftags: ["nit"],        group: new THREE.Group(), visible: true },
    { key: "sn",    name: "SN · 스토리지 노드",       color: "#10b981", step: 7, explodeY:  5.65, defaultPart: "sn",    ftags: [],             group: new THREE.Group(), visible: true },
    { key: "zaz",   name: "유전체(ZAZ) · 고유전막",   color: "#22d3ee", step: 7, explodeY:  6.15, defaultPart: "zaz",   ftags: [],             group: new THREE.Group(), visible: true },
    { key: "plate", name: "PL(Plate) · 상부전극",     color: "#34d399", step: 7, explodeY:  6.85, defaultPart: "plate", ftags: ["poly"],       group: new THREE.Group(), visible: true },
    { key: "mlc",   name: "MC/MLC · MLM 수직 콘택",   color: "#94a3b8", step: 8, explodeY:  7.60, defaultPart: "mlc",   ftags: [],             group: new THREE.Group(), visible: true },
    { key: "m1",    name: "M1 · MLM 내부 구리배선",   color: "#f97316", step: 8, explodeY:  8.35, defaultPart: "m1",    ftags: [],             group: new THREE.Group(), visible: true },
    { key: "m2",    name: "M2 · MLM 외부 공급전원",   color: "#fb923c", step: 8, explodeY:  9.10, defaultPart: "m2",    ftags: [],             group: new THREE.Group(), visible: true },
  ];
  const layerMap = {};
  layers.forEach(l => { layerMap[l.key] = l; scene.add(l.group); });

  // 1. SUB
  const subMat = makeMat(0x334155, { roughness: 0.72, metalness: 0.25 });
  const subMesh = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 1.15, 8.6), subMat), "sub");
  subMesh.position.set(0, -1.05, 0);
  layerMap.sub.group.add(subMesh);
  layerMap.sub.group.add(makeLabel("Si SUB (P-Well)", -4.0, -1.05, 4.9, "#64748b"));

  // 2. ISO (STI SiO2) + LP-CVD SiN Liner walls & Recessed Saddle-Fin 6F² Active Islands (Si Top = +0.58)
  const isoMat = makeMat(0x38bdf8, { transparent: true, opacity: 0.24, roughness: 0.15, metalness: 0.05 });
  const isoLinerMat = makeMat(0x06b6d4, { transparent: true, opacity: 0.34, roughness: 0.25, metalness: 0.15, furnaceTag: "nit" });
  const isoBox = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(11.2, 1.04, 8.6), isoMat), "iso");
  isoBox.position.set(0, 0.04, 0);
  layerMap.iso.group.add(isoBox);
  layerMap.iso.group.add(makeLabel("ISO", -4.3, 0.20, 4.9, "#38bdf8"));

  const actBodyMat = makeMat(0x2563eb, { roughness: 0.42, metalness: 0.28 });
  const actSdMat = makeMat(0x38bdf8, { roughness: 0.30, metalness: 0.38, emissive: 0x0284c7, emissiveIntensity: 0.12 });
  const actTopMat = makeMat(0x93c5fd, { roughness: 0.22, metalness: 0.45 });
  const activeCenters = [];
  const xCoords = [-3.0, 0.0, 3.0];
  const zCoords = [-2.0, 2.0];
  const tilt = 0.30; // classic 6F² diagonal active fin

  zCoords.forEach(cz => {
    xCoords.forEach(cx => {
      // Thin Furnace LP-CVD SiN STI Liner wrapping Active/ISO boundary sidewalls
      const linerGrp = new THREE.Group();
      linerGrp.position.set(cx, 0.08, cz);
      linerGrp.rotation.y = tilt;
      [-0.40, 0.40].forEach(lz => {
        const wall = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(3.04, 0.88, 0.05), isoLinerMat), "iso");
        wall.position.set(0, 0, lz);
        linerGrp.add(wall);
      });
      layerMap.iso.group.add(linerGrp);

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

      layerMap.act.group.add(actGrp);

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
  layerMap.act.group.add(makeLabel("ACT", -0.9, 0.30, 4.9, "#2563eb"));

  // 3. 1b/1c nm Dual-Work-Function Buried Gate (BCAT) + Passing WL (PWL), 100% buried below Si Top (+0.58)
  const bgOxMat = makeMat(0xfef08a, { transparent: true, opacity: 0.42, roughness: 0.22, metalness: 0.1 });
  const bgMetalMat = makeMat(0xf59e0b, { roughness: 0.22, metalness: 0.88 });
  const bgPolyMat = makeMat(0xd97706, { roughness: 0.40, metalness: 0.42, furnaceTag: "poly" });
  const bgCapMat = makeMat(0xfde047, { transparent: true, opacity: 0.70, roughness: 0.30, metalness: 0.18, furnaceTag: "nit" });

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
  layerMap.bg.group.add(makeLabel("BG (WL / PWL)", 3.8, 0.85, 4.9, "#f59e0b"));

  // 4. BL / BLC + Sidewall SiN Liner + NAN(SiN-Air-SiN) Spacers & Air-Gap Sealing SiN
  const blcMat = makeMat(0xfb7185, { roughness: 0.28, metalness: 0.72, furnaceTag: "poly" });
  const blcNitMat = makeMat(0x22d3ee, { transparent: true, opacity: 0.34, roughness: 0.24, metalness: 0.16, furnaceTag: "nit" });
  const blMat = makeMat(0xef4444, { roughness: 0.24, metalness: 0.82 });
  const blSpMat = makeMat(0x67e8f9, { transparent: true, opacity: 0.20, roughness: 0.10, metalness: 0.05 });
  const blSpacerNitMat = makeMat(0x06b6d4, { transparent: true, opacity: 0.36, roughness: 0.26, metalness: 0.18, furnaceTag: "nit" });
  const blCapMat = makeMat(0xf87171, { transparent: true, opacity: 0.55, roughness: 0.35, metalness: 0.2, furnaceTag: "nit" });

  activeCenters.forEach(ac => {
    const plug = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.20, 0.78, 20), blcMat), "blc");
    plug.position.set(ac.center.x, 0.90, ac.center.z);
    layerMap.blc.group.add(plug);
    const blcLiner = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.248, 0.228, 0.76, 20, 1, true), blcNitMat), "blc");
    blcLiner.position.set(ac.center.x, 0.90, ac.center.z);
    layerMap.blc.group.add(blcLiner);
  });
  layerMap.blc.group.add(makeLabel("BLC", -3.0, 0.95, 2.7, "#fb7185"));
  zCoords.forEach(bz => {
    const line = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.34, 0.34), blMat), "bl");
    line.position.set(0, 1.38, bz);
    layerMap.bl.group.add(line);
    const cap = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.30, 0.38), blCapMat), "bl");
    cap.position.set(0, 1.70, bz);
    layerMap.bl.group.add(cap);
    [-0.28, 0.28].forEach(off => {
      const sp = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.58, 0.14), blSpMat), "bl");
      sp.position.set(0, 1.50, bz + off);
      layerMap.bl.group.add(sp);
      // Outer NAN SiN wall + top Air-Gap Sealing SiN cap
      const outerZ = bz + (off < 0 ? off - 0.085 : off + 0.085);
      const nanWall = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.64, 0.03), blSpacerNitMat), "bl");
      nanWall.position.set(0, 1.52, outerZ);
      layerMap.bl.group.add(nanWall);
      const sealCap = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.05, 0.18), blSpacerNitMat), "bl");
      sealCap.position.set(0, 1.825, bz + off);
      layerMap.bl.group.add(sealCap);
    });
  });
  layerMap.bl.group.add(makeLabel("GBL (BL)", 4.6, 1.55, 2.0, "#ef4444"));

  // 5. SNC1 (lower Poly-Si/SiP) + Ohmic Interface + SNC2 (upper W/Mo + Fence/Spacer SiN) + SNLP (+ LP Iso & SN ESL SiN)
  const snc1Mat = makeMat(0x7c3aed, { roughness: 0.34, metalness: 0.45, furnaceTag: "poly" });
  const ohmicMat = makeMat(0xe9d5ff, { roughness: 0.18, metalness: 0.92, emissive: 0xc084fc, emissiveIntensity: 0.18 });
  const snc2Mat = makeMat(0xa855f7, { roughness: 0.25, metalness: 0.80 });
  const snc2NitMat = makeMat(0x22d3ee, { transparent: true, opacity: 0.34, roughness: 0.24, metalness: 0.16, furnaceTag: "nit" });
  const lpMat = makeMat(0xd8b4fe, { roughness: 0.20, metalness: 0.88 });
  const lpNitMat = makeMat(0x06b6d4, { transparent: true, opacity: 0.30, roughness: 0.26, metalness: 0.15, furnaceTag: "nit" });
  const lpPositions = [];

  activeCenters.forEach(ac => {
    [ac.sn1, ac.sn2].forEach(pt => {
      const snc1 = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.16, 0.78, 20), snc1Mat), "snc1");
      snc1.position.set(pt.x, 0.96, pt.z);
      layerMap.snc1.group.add(snc1);
      const ohmic = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.20, 0.07, 20), ohmicMat), "snc2");
      ohmic.position.set(pt.x, 1.38, pt.z);
      layerMap.snc2.group.add(ohmic);
      const snc2 = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.185, 0.175, 0.76, 20), snc2Mat), "snc2");
      snc2.position.set(pt.x, 1.79, pt.z);
      layerMap.snc2.group.add(snc2);
      // SNC2 Sidewall Spacer / Sealing SiN sleeve
      const snc2Spacer = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.222, 0.212, 0.74, 20, 1, true), snc2NitMat), "snc2");
      snc2Spacer.position.set(pt.x, 1.79, pt.z);
      layerMap.snc2.group.add(snc2Spacer);
      const lp = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.40, 0.35, 0.28, 6), lpMat), "lp");
      lp.position.set(pt.x, 2.28, pt.z);
      layerMap.lp.group.add(lp);
      lpPositions.push(new THREE.Vector3(pt.x, 2.40, pt.z));
    });
  });
  // SNC Fence SiN isolation walls partitioning the inter-GBL valley into discrete contact holes
  [-3.0, -1.5, 0.0, 1.5, 3.0].forEach(fx => {
    const fence = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.18, 1.42, 2.82), snc2NitMat), "snc2");
    fence.position.set(fx, 1.38, 0.0);
    layerMap.snc2.group.add(fence);
  });
  // SNLP Isolation Gap-fill & SN HARC Etch-Stop Layer (ESL) SiN embedding the hexagonal SNLP pads
  const lpIsoSheet = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.12, 6.2), lpNitMat), "lp");
  lpIsoSheet.position.set(0, 2.34, 0);
  layerMap.lp.group.add(lpIsoSheet);
  layerMap.snc1.group.add(makeLabel("SNC1", -4.4, 1.05, 3.0, "#7c3aed"));
  layerMap.snc2.group.add(makeLabel("SNC2", -4.4, 1.85, 3.0, "#a855f7"));
  layerMap.lp.group.add(makeLabel("SNLP", -4.4, 2.45, 3.0, "#d8b4fe"));

  // 6. SN, ZAZ, Supporter, Plate (each in its own layer)
  const snMat = makeMat(0x10b981, { roughness: 0.22, metalness: 0.82 });
  const zMat = makeMat(0x22d3ee, { transparent: true, opacity: 0.34, roughness: 0.12, metalness: 0.2, emissive: 0x0891b2, emissiveIntensity: 0.2 });
  const supMat = makeMat(0x2dd4bf, { transparent: true, opacity: 0.38, roughness: 0.30, metalness: 0.15, furnaceTag: "nit" });
  const plateMat = makeMat(0x34d399, { transparent: true, opacity: 0.30, roughness: 0.22, metalness: 0.7, furnaceTag: "poly" });

  const snHeight = 4.25;
  const snBaseY = 2.40;
  lpPositions.forEach(lp => {
    const pillar = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.25, snHeight, 24), snMat), "sn");
    pillar.position.set(lp.x, snBaseY + snHeight / 2, lp.z);
    layerMap.sn.group.add(pillar);
    const zaz = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.32, snHeight + 0.08, 24), zMat), "zaz");
    zaz.position.set(lp.x, snBaseY + snHeight / 2 + 0.04, lp.z);
    layerMap.zaz.group.add(zaz);
  });
  [snBaseY + snHeight * 0.28, snBaseY + snHeight * 0.58, snBaseY + snHeight * 0.86].forEach(sy => {
    const sup = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.11, 6.2), supMat), "sup");
    sup.position.set(0, sy, 0);
    layerMap.sup.group.add(sup);
  });
  const plate = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.0, 0.36, 6.4), plateMat), "plate");
  plate.position.set(0, snBaseY + snHeight + 0.24, 0);
  layerMap.plate.group.add(plate);
  layerMap.sn.group.add(makeLabel("SN (TiN)", -4.3, 4.4, 3.6, "#10b981"));
  layerMap.zaz.group.add(makeLabel("Diel (ZAZ)", -4.3, 5.2, 3.6, "#22d3ee"));
  layerMap.sup.group.add(makeLabel("Supporter (3단)", 3.9, 5.0, 3.5, "#2dd4bf"));
  layerMap.plate.group.add(makeLabel("PL (Plate)", 3.9, 6.85, 3.5, "#34d399"));

  // 7. M0 (Step 6 Middle: Peri S/D & BL Tungsten lines at y=2.28 BEFORE SN!) + Step 8 End MLM (MC/MLC, M1, M2)
  const mlcMat = makeMat(0x94a3b8, { roughness: 0.26, metalness: 0.86 });
  const m0Mat = makeMat(0xfde047, { roughness: 0.24, metalness: 0.88, emissive: 0xca8a04, emissiveIntensity: 0.14 });
  const m1Mat = makeMat(0xf97316, { roughness: 0.24, metalness: 0.88 });
  const m2Mat = makeMat(0xfb923c, { roughness: 0.22, metalness: 0.88 });
  const mlcBaseY = snBaseY + snHeight + 0.42;

  // Step 6 [Middle]: M0 (Metal 0) in outer Peri perimeter (z = ±3.82) + Peri S/D & BL vertical contacts!
  [-3.82, 3.82].forEach(pz => {
    const m0Bar = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.2, 0.22, 0.42), m0Mat), "m0");
    m0Bar.position.set(0, 2.28, pz);
    layerMap.m0.group.add(m0Bar);
    [-3.6, -1.2, 1.2, 3.6].forEach(px => {
      const pVia = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.10, 1.62, 12), m0Mat), "m0");
      pVia.position.set(px, 1.38, pz);
      layerMap.m0.group.add(pVia);
    });
  });
  [-2.0, 2.0].forEach(bz => {
    const blStrap = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.10, 0.72, 12), m0Mat), "m0");
    blStrap.position.set(4.95, 1.92, bz);
    layerMap.m0.group.add(blStrap);
    const m0Side = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.40, 0.22, 8.1), m0Mat), "m0");
    m0Side.position.set(4.95, 2.28, 0);
    layerMap.m0.group.add(m0Side);
  });
  layerMap.m0.group.add(makeLabel("M0 (Peri S/D·BL)", 4.6, 2.55, 3.9, "#fde047"));

  // Step 8 [End · MLM]: Shallow MLC plugs from Plate + Deep MC plugs rising from Step 6 Peri M0 up to M1!
  [[-2.6, -1.8], [0.0, 1.8], [2.6, -1.8]].forEach(([mx, mz]) => {
    const cPlug = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.15, 1.22, 16), mlcMat), "mlc");
    cPlug.position.set(mx, mlcBaseY + 0.61, mz);
    layerMap.mlc.group.add(cPlug);
  });
  [[-2.6, -3.82], [0.0, 3.82], [2.6, 3.82]].forEach(([mx, pz]) => {
    const deepH = (mlcBaseY + 1.22) - 2.38;
    const deepMc = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.14, deepH, 16), mlcMat), "mlc");
    deepMc.position.set(mx, 2.38 + deepH / 2, pz);
    layerMap.mlc.group.add(deepMc);
  });

  // M1 (MLM internal Copper lines running along Z across Cell & Peri MC/MLC!)
  [-2.6, 0.0, 2.6].forEach(mx => {
    const m1 = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.26, 8.2), m1Mat), "m1");
    m1.position.set(mx, mlcBaseY + 1.34, 0);
    layerMap.m1.group.add(m1);
  });
  // V1 + M2 (MLM external power supply Copper bus)
  [-2.6, 0.0, 2.6].forEach(mx => {
    const v1 = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.48, 12), m2Mat), "m2");
    v1.position.set(mx, mlcBaseY + 1.70, 0);
    layerMap.m2.group.add(v1);
  });
  const m2 = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.2, 0.34, 0.76), m2Mat), "m2");
  m2.position.set(0, mlcBaseY + 2.08, 0);
  layerMap.m2.group.add(m2);
  layerMap.mlc.group.add(makeLabel("MC/MLC", -4.4, mlcBaseY + 0.65, 2.4, "#94a3b8"));
  layerMap.m1.group.add(makeLabel("M1 (MLM 내부)", 4.1, mlcBaseY + 1.44, 2.4, "#f97316"));
  layerMap.m2.group.add(makeLabel("M2 (MLM 전원)", 0.0, mlcBaseY + 2.68, 0.0, "#fb923c"));

  // Build 17 Individual Layer Checkboxes (with NIT/POLY mini badges + clickable label -> inspect circuit)
  const layerListEl = document.getElementById("layer-list");
  layers.forEach(l => {
    const row = document.createElement("div");
    row.className = "layer-item";
    row.dataset.layer = l.key;
    const fBadges = (l.ftags || []).map(t => `<span class="ftag ${t}">${t.toUpperCase()}</span>`).join("");
    row.innerHTML = `<input type="checkbox" checked data-layer="${l.key}"/><span class="swatch" style="background:${l.color};"></span><span class="layer-label">${l.name}</span>${fBadges}`;
    row.querySelector("input").addEventListener("change", e => {
      l.visible = e.target.checked;
      applyState();
    });
    row.querySelector(".layer-label").addEventListener("click", () => {
      selectPart(l.defaultPart);
    });
    layerListEl.appendChild(row);
  });

  document.getElementById("btn-all-on").addEventListener("click", () => {
    layers.forEach(l => { l.visible = true; });
    layerListEl.querySelectorAll("input").forEach(cb => { cb.checked = true; });
    applyState();
  });
  document.getElementById("btn-all-off").addEventListener("click", () => {
    layers.forEach(l => { l.visible = false; });
    layerListEl.querySelectorAll("input").forEach(cb => { cb.checked = false; });
    applyState();
  });

  // Bidirectional 1T1C SVG Click Handlers
  document.querySelectorAll("#dram-svg .c-node").forEach(node => {
    node.addEventListener("click", () => {
      const pid = node.dataset.part;
      if (pid && PART_INFO[pid]) selectPart(pid);
    });
  });

  // State controls (SK Hynix Official 8-Step Front -> Middle -> End Process Flow)
  const STEP_NAMES = {
    1: "Step 1 [Front] · ISO (기판 · 소자분리 · 액티브 생성)",
    2: "Step 2 [Front] · BG (Buried Gate · 워드라인)",
    3: "Step 3 [Front] · BLC (Bit Line Contact 연결점)",
    4: "Step 4 [Middle] · GBL (Peri Gate + Cell Bit Line)",
    5: "Step 5 [Middle] · SNC (SNC1 · SNC2 연결점)",
    6: "Step 6 [Middle] · M0 (페리 S/D·BL & 셀 SN 연결점)",
    7: "Step 7 [End] · SN (Storage Node · 유전체 · PL)",
    8: "Step 8 [End] · MLM (Multi Layer Metal · 전공정 완성)"
  };
  let curStep = 8;
  let explodeRatio = 0;
  let wireOn = false;
  let xrayOn = false;
  let labelsOn = true;
  let playTimer = null;
  let clipAxis = "none";
  let furnaceMode = "off"; // "off" | "both" | "nit" | "poly"
  let selectedPartId = null;

  const stepSlider = document.getElementById("step-slider");
  const stepVal = document.getElementById("step-val");
  const stepBadge = document.getElementById("step-badge");
  const expSlider = document.getElementById("explode-slider");
  const expVal = document.getElementById("exp-val");
  const clipSlider = document.getElementById("clip-slider");
  const clipVal = document.getElementById("clip-val");

  function applyState() {
    stepVal.textContent = `${curStep} / 8`;
    stepBadge.textContent = STEP_NAMES[curStep];
    expVal.textContent = `${Math.round(explodeRatio * 100)}%`;

    layers.forEach(l => {
      l.group.visible = l.visible && (l.step <= curStep);
      l.group.position.y = l.explodeY * explodeRatio;
    });
    labelSprites.forEach(sp => { sp.visible = labelsOn; });

    allMaterials.forEach(m => {
      m.wireframe = wireOn;
      if (furnaceMode !== "off") {
        const tag = m.userData.furnaceTag;
        const isMatch = (furnaceMode === "both" && (tag === "nit" || tag === "poly")) || (furnaceMode === tag);
        if (isMatch) {
          m.transparent = (
            m === supMat || m === plateMat || m === isoLinerMat ||
            m === blcNitMat || m === blSpacerNitMat || m === snc2NitMat || m === lpNitMat
          );
          m.opacity = m.transparent ? 0.86 : 0.96;
          m.emissive.setHex(tag === "nit" ? 0x06b6d4 : 0xec4899);
          m.emissiveIntensity = 0.68;
        } else {
          m.transparent = true;
          m.opacity = 0.08;
          m.emissive.setHex(0x000000);
          m.emissiveIntensity = 0.0;
        }
      } else {
        if (xrayOn) {
          m.transparent = true;
          m.opacity = Math.min(m.userData.baseOpacity, 0.28);
        } else {
          m.transparent = m.userData.baseTransparent;
          m.opacity = m.userData.baseOpacity;
        }
        m.emissive.setHex(m.userData.baseEmissive);
        m.emissiveIntensity = m.userData.baseEmissiveInt;
      }
      m.clippingPlanes = (clipAxis === "none") ? [] : [clipPlane];
      m.needsUpdate = true;
    });

    if (selectedPartId) {
      pickableMeshes.forEach(mesh => {
        if (mesh.userData.partId !== selectedPartId) return;
        const m = mesh.material;
        if (furnaceMode === "off") {
          m.emissive.setHex(0x38bdf8);
          m.emissiveIntensity = 0.45;
        } else {
          const tag = m.userData.furnaceTag;
          const isMatch = (furnaceMode === "both" && (tag === "nit" || tag === "poly")) || (furnaceMode === tag);
          if (isMatch) {
            m.emissiveIntensity = 0.92;
          } else {
            m.transparent = true;
            m.opacity = Math.max(m.opacity, 0.52);
            m.emissive.setHex(0x38bdf8);
            m.emissiveIntensity = 0.32;
          }
        }
      });
    }

    updateClipPlane();
  }

  function renderFurnaceInspector(mode) {
    const nitChips = [
      { label: "ISO Liner/Pad SiN", pid: "iso" },
      { label: "BG Flush SiN Cap", pid: "bg" },
      { label: "BLC Liner SiN", pid: "blc" },
      { label: "GBL Cap & NAN SiN", pid: "bl" },
      { label: "SNC2 Fence·Spacer SiN", pid: "snc2" },
      { label: "SNLP Iso·ESL SiN", pid: "lp" },
      { label: "3단 SiN Supporter", pid: "sup" },
    ];
    const polyChips = [
      { label: "BG Low-GIDL Poly", pid: "bg" },
      { label: "BLC Poly/SiP", pid: "blc" },
      { label: "SNC1 Poly/SiP", pid: "snc1" },
      { label: "PL SiGe/Poly", pid: "plate" },
    ];
    const titleMap = {
      both: "🔥 NIT + POLY Furnace 통합 뷰",
      nit: "💎 Furnace NIT (SiN) 전용 뷰",
      poly: "🟣 Furnace POLY (Poly-Si / SiP / SiGe) 전용 뷰",
    };
    const showNit = (mode === "both" || mode === "nit");
    const showPoly = (mode === "both" || mode === "poly");
    const chipsHtml =
      (showNit ? nitChips.map(c => `<button class="fchip nit" data-jump="${c.pid}">💎 ${c.label}</button>`).join("") : "") +
      (showPoly ? polyChips.map(c => `<button class="fchip poly" data-jump="${c.pid}">🟣 ${c.label}</button>`).join("") : "");

    document.getElementById("ins-kicker").textContent = "LP-CVD VERTICAL FURNACE VIEW";
    document.getElementById("ins-title").textContent = titleMap[mode] || "Furnace Highlight";
    document.getElementById("ins-sub").textContent = "비대상 막질은 Ghost X-Ray(8%)로 투명 처리 · 칩 클릭 시 해당 부품으로 이동";
    document.getElementById("ins-body").innerHTML =
      `<div class="ins-furnace-box">` +
        `<b>🎨 색상 범례</b><br/>` +
        (showNit ? `• <span style="color:#67e8f9;font-weight:700;">Cyan(청록)</span> = Furnace NIT (LP-CVD SiN 질화막)<br/>` : ``) +
        (showPoly ? `• <span style="color:#f9a8d4;font-weight:700;">Magenta(자홍)</span> = Furnace POLY (Doped Poly-Si / SiP / SiGe)<br/>` : ``) +
        `• 나머지 구조물 = 반투명 Ghost (위치 참조용)` +
        `<div class="fchip-wrap">${chipsHtml}</div>` +
      `</div>` +
      `<div class="ins-param-box">📊 <b>Furnace 엔지니어 5대 핵심 KPI</b><br/>` +
        `1. 단차피복성(Step Coverage): 깊은 틈 벽까지 균일 두께로 칠해지는가<br/>` +
        `2. 막 응력(Film Stress): 인장/압축력 밸런스 → 60층 Leaning·휨 방지<br/>` +
        `3. In-situ P Doping 균일도: 홀 상~하단 농도 편차 → R_c / tREF 직결<br/>` +
        `4. Seam/Void-Free Gap-fill: 좁은 도랑/홀 속 빈틈 제로 충진<br/>` +
        `5. 습식/건식 식각 선택비(WER): SAC 방패막·지지망 내구성` +
      `</div>` +
      `<div class="ins-row"><b>💡 팁</b> · 상단 <b>⛶ 전체화면</b> 버튼이나 <b>↗ 새 창</b>으로 모니터 가득 띄워 휠 확대·회전하면서 NIT/POLY 막질을 입체적으로 확인해 보세요!</div>`;

    document.querySelectorAll("#ins-body [data-jump]").forEach(btn => {
      btn.addEventListener("click", () => selectPart(btn.dataset.jump));
    });
  }

  function setFurnaceMode(mode) {
    if (furnaceMode === mode) {
      furnaceMode = "off";
    } else {
      furnaceMode = mode;
      curStep = 8;
      stepSlider.value = "8";
      layers.forEach(l => { l.visible = true; });
      layerListEl.querySelectorAll("input").forEach(cb => { cb.checked = true; });
      selectedPartId = null;
      document.querySelectorAll("#dram-svg .c-node").forEach(n => n.classList.remove("active-node"));
      layerListEl.querySelectorAll(".layer-item").forEach(r => r.classList.remove("selected"));
    }
    document.querySelectorAll("[data-furnace]").forEach(b => {
      b.classList.toggle("active", b.dataset.furnace === furnaceMode);
    });
    applyState();
    if (furnaceMode !== "off") {
      renderFurnaceInspector(furnaceMode);
    }
  }

  document.querySelectorAll("[data-furnace]").forEach(btn => {
    btn.addEventListener("click", () => setFurnaceMode(btn.dataset.furnace));
  });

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
      curStep = (curStep >= 8) ? 1 : curStep + 1;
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
    curStep = 8; stepSlider.value = "8";
    explodeRatio = 0; expSlider.value = "0";
    wireOn = false; xrayOn = false; labelsOn = true; clipAxis = "none";
    furnaceMode = "off"; selectedPartId = null;
    clipSlider.value = "0"; clipSlider.disabled = true;
    document.querySelectorAll("[data-clip]").forEach(b => b.classList.toggle("active", b.dataset.clip === "none"));
    document.querySelectorAll("[data-furnace]").forEach(b => b.classList.remove("active"));
    document.getElementById("btn-wire").classList.remove("active");
    document.getElementById("btn-xray").classList.remove("active");
    btnLbl.classList.add("active");
    layers.forEach(l => { l.visible = true; });
    layerListEl.querySelectorAll("input").forEach(cb => { cb.checked = true; });
    document.querySelectorAll("#dram-svg .c-node").forEach(n => n.classList.remove("active-node"));
    layerListEl.querySelectorAll(".layer-item").forEach(r => r.classList.remove("selected"));
    camGoal = { pos: new THREE.Vector3(...CAM_PRESETS.iso.pos), target: new THREE.Vector3(...CAM_PRESETS.iso.target) };
    applyState();
  });

  // Selection + Circuit Highlighting
  function selectPart(pid) {
    const info = PART_INFO[pid];
    if (!info) return;
    selectedPartId = pid;

    // 1. Deterministically refresh 3D highlights (compatible with Furnace mode)
    applyState();

    // 2. Highlight matching 1T1C SVG circuit node
    document.querySelectorAll("#dram-svg .c-node").forEach(n => n.classList.remove("active-node"));
    const svgNode = document.getElementById(info.circuitNode);
    if (svgNode) svgNode.classList.add("active-node");

    // 3. Highlight matching left-dock layer row
    layerListEl.querySelectorAll(".layer-item").forEach(r => {
      r.classList.toggle("selected", r.dataset.layer === info.layerKey);
    });

    // 4. Populate full analogy + circuit + Furnace + engineering inspector
    const furnaceHtml = info.furnaceInfo
      ? `<div class="ins-furnace-box"><b>🔥 Furnace NIT / POLY 엔지니어 포인트</b><br/>${info.furnaceInfo}</div>`
      : "";
    document.getElementById("ins-kicker").textContent = info.kicker;
    document.getElementById("ins-title").textContent = info.title;
    document.getElementById("ins-sub").textContent = info.sub;
    document.getElementById("ins-body").innerHTML =
      furnaceHtml +
      `<div class="ins-analogy-box"><b>🔧 기계·생활 비유로 한 번에 이해하기</b><br/>${info.analogy}</div>` +
      `<div class="ins-circuit-box"><b>⚡ 회로에서 무슨 일을 하나요?</b><br/>${info.circuitRole}</div>` +
      `<div class="ins-param-box">📊 ${info.elecParams}</div>` +
      `<div class="ins-row"><b>🧱 주요 소재</b> · ${info.material}</div>` +
      `<div class="ins-row"><b>⚙️ 어떻게 만드나요? (공정)</b><br/>${info.process}</div>` +
      `<div class="ins-row"><b>⚠️ 왜 불량이 나나요?</b><br/><span class="ins-defect">${info.defect}</span></div>`;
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

  function resizeViewport() {
    const w = window.innerWidth, h = window.innerHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  }
  window.addEventListener("resize", resizeViewport);

  // Fullscreen & Standalone Popout Tab helpers
  const btnFs = document.getElementById("btn-fullscreen");
  const btnPopout = document.getElementById("btn-popout");

  function openPopoutTab() {
    const clone = document.documentElement.cloneNode(true);
    const cw = clone.querySelector("#canvas-wrap"); if (cw) cw.innerHTML = "";
    const ll = clone.querySelector("#layer-list"); if (ll) ll.innerHTML = "";
    const ht = clone.querySelector("#hover-tip"); if (ht) ht.style.display = "none";
    const eb = clone.querySelector("#err-box"); if (eb) eb.style.display = "none";
    clone.querySelectorAll("[data-furnace], #btn-fullscreen, #btn-wire, #btn-xray").forEach(el => {
      el.classList.remove("active");
    });
    const cloneFs = clone.querySelector("#btn-fullscreen");
    if (cloneFs) cloneFs.textContent = "⛶ 전체화면";
    const blob = new Blob(["<!DOCTYPE html>\\n" + clone.outerHTML], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const win = window.open(url, "_blank");
    if (!win && btnPopout) {
      const prev = btnPopout.textContent;
      btnPopout.textContent = "팝업 허용 필요";
      setTimeout(() => { btnPopout.textContent = prev; }, 2500);
    }
  }

  function syncFsButton() {
    const isFs = !!(document.fullscreenElement || document.webkitFullscreenElement);
    if (btnFs) {
      btnFs.classList.toggle("active", isFs);
      btnFs.textContent = isFs ? "✕ 종료" : "⛶ 전체화면";
    }
    resizeViewport();
    setTimeout(resizeViewport, 120);
  }
  document.addEventListener("fullscreenchange", syncFsButton);
  document.addEventListener("webkitfullscreenchange", syncFsButton);

  if (btnPopout) btnPopout.addEventListener("click", openPopoutTab);
  if (btnFs) {
    btnFs.addEventListener("click", () => {
      const fsEl = document.fullscreenElement || document.webkitFullscreenElement;
      if (fsEl) {
        if (document.exitFullscreen) document.exitFullscreen().catch(() => {});
        else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
        return;
      }
      const el = document.documentElement;
      const req = el.requestFullscreen ? el.requestFullscreen()
                : el.webkitRequestFullscreen ? Promise.resolve(el.webkitRequestFullscreen())
                : null;
      if (!req) {
        openPopoutTab();
      } else if (typeof req.catch === "function") {
        req.catch(() => openPopoutTab());
      }
    });
  }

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
