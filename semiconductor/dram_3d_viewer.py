"""Interactive CATIA/CAD-style Three.js WebGL 3D Viewer for a 6F² BCAT DRAM 1T1C Cell Array."""

from __future__ import annotations

VIEWER_3D_REV = "s1_dram_3d_cad_v1"


def build_dram_3d_cad_html(height_px: int = 760) -> str:
    """Return a self-contained HTML5 + Three.js r128 3D CAD viewer for a 6F² BCAT DRAM array."""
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
  #canvas-wrap {
    position: absolute; inset: 0;
  }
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
    border-radius: 10px;
    padding: 5px 8px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.35);
  }
  .hud-brand {
    font-size: 11px; font-weight: 800; letter-spacing: 0.08em; color: #38bdf8;
    padding: 0 6px; text-transform: uppercase;
  }
  .btn {
    border: 1px solid rgba(148,163,184,0.22);
    background: rgba(30,41,59,0.85);
    color: #e2e8f0;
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
    position: absolute; top: 58px; left: 10px; width: 224px;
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
  input[type="range"] {
    width: 100%; accent-color: #38bdf8; cursor: pointer; height: 4px;
  }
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
    cursor: pointer; padding: 2px 4px; border-radius: 5px;
  }
  .layer-item:hover { background: rgba(148,163,184,0.12); }
  .swatch { width: 9px; height: 9px; border-radius: 2px; flex-shrink: 0; }
  .layer-item input { accent-color: #38bdf8; cursor: pointer; }
  .divider { border-top: 1px solid rgba(148,163,184,0.16); margin: 8px 0; }

  /* Right Inspector Card */
  .hud-right {
    position: absolute; top: 58px; right: 10px; width: 256px;
    max-height: calc(__HEIGHT__px - 118px); overflow-y: auto;
    background: rgba(15, 23, 42, 0.84);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 12px; padding: 11px 12px;
    z-index: 20; box-shadow: 0 10px 28px rgba(0,0,0,0.42);
  }
  .ins-kicker { font-size: 10px; font-weight: 800; color: #38bdf8; letter-spacing: 0.06em; text-transform: uppercase; }
  .ins-title { font-size: 14px; font-weight: 800; color: #f8fafc; margin-top: 2px; }
  .ins-sub { font-size: 10.5px; color: #94a3b8; margin-top: 2px; }
  .ins-row {
    margin-top: 7px; padding-top: 6px; border-top: 1px dashed rgba(148,163,184,0.2);
    font-size: 11px; line-height: 1.48; color: #cbd5e1;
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
    pointer-events: auto;
    font-size: 10.5px; color: #cbd5e1;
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
    .hud-left { width: 175px; font-size: 10px; }
    .hud-right { display: none; }
  }
</style>
</head>
<body>
<div id="canvas-wrap"></div>
<div id="err-box" class="err-box">Three.js WebGL 렌더러를 불러오지 못했습니다. 브라우저 하드웨어 가속 및 인터넷 연결을 확인해 주세요.</div>

<!-- Top Camera Preset Bar -->
<div class="hud-top">
  <div class="hud-group">
    <span class="hud-brand">6F² BCAT DRAM CAD</span>
    <button class="btn active" data-cam="iso">등각(ISO)</button>
    <button class="btn" data-cam="top">평면(6F²)</button>
    <button class="btn" data-cam="front">WL 단면</button>
    <button class="btn" data-cam="side">BL 단면</button>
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
  <div class="sec-title"><span>레이어 표시 (Click/Toggle)</span></div>
  <div class="layer-list" id="layer-list"></div>
</div>

<!-- Right Engineering Inspector -->
<div class="hud-right" id="inspector">
  <div class="ins-kicker" id="ins-kicker">CLICK TO INSPECT</div>
  <div class="ins-title" id="ins-title">부품을 클릭해 보세요</div>
  <div class="ins-sub" id="ins-sub">6F² BCAT (Buried Channel Array Transistor) · 2×2 셀 어레이</div>
  <div class="ins-row" id="ins-body">
    마우스로 <b>드래그 회전</b>, <b>휠 확대/축소</b>, <b>우클릭 평행이동</b>하며 구조를 자유롭게 살펴볼 수 있습니다.<br/><br/>
    <b>추천 탐색 순서:</b><br/>
    ① 왼쪽 <b>분해도(Explode)</b>를 45%로 올려 <code>ACT → BLC → BL</code>, <code>ACT → SNC → LP → SN</code> 수직 정렬 확인<br/>
    ② <b>X축 / Z축 절단</b>으로 CATIA 단면도처럼 내부 게이트·커패시터 확인<br/>
    ③ <b>▶ 자동 적층</b>으로 공정 순서 재생
  </div>
</div>

<!-- Bottom Hint Bar -->
<div class="hud-bottom">
  <div class="hint-pill">🖱 좌드래그: 360° 회전 · 휠: 무제한 확대/축소 · 우드래그: 이동 · 클릭: 공정 상세보기</div>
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

  // Subtle floor grid
  const grid = new THREE.GridHelper(32, 32, 0x334155, 0x1e293b);
  grid.position.y = -1.65;
  scene.add(grid);

  // Axis gizmo
  const axes = new THREE.AxesHelper(3.0);
  axes.position.set(-6.2, -1.62, -5.2);
  scene.add(axes);

  // Metadata catalog for engineering click-inspection
  const PART_INFO = {
    sub: {
      kicker: "STEP 1 · FEOL WAFER",
      title: "P-type Si Substrate (실리콘 기판)",
      sub: "단결정 실리콘 웨이퍼 기반",
      material: "Single-Crystal P-Si (100)",
      process: "Ingot 성장 · Polishing · Well Implantation",
      defect: "Crystal Defect, Heavy Metal Contamination → tREF 열화",
      desc: "모든 DRAM 셀 트랜지스터가 형성되는 모재입니다. Well 이온주입으로 채널 문턱전압(Vth)과 누설 특성을 제어합니다."
    },
    iso: {
      kicker: "STEP 2 · FEOL ISOLATION",
      title: "ISO / STI (소자 분리막)",
      sub: "Shallow Trench Isolation · 산화막 절연",
      material: "Gap-fill SiO₂ (SOD / HDP-CVD) + SiN Liner",
      process: "STI Etch → Wall Oxidation → Gap-fill → CMP",
      defect: "Gap-fill Void, Seam, CMP Dishing → Active 간 누설",
      desc: "인접한 Active(활성 영역) 셀들이 전기적으로 간섭하지 않도록 얕은 트렌치를 파고 절연 산화막으로 채워 격리합니다."
    },
    act: {
      kicker: "STEP 2 · FEOL ACTIVE",
      title: "ACT (6F² 대각선 Active Fin)",
      sub: "Diagonal Active Island · 셀 2개 공유",
      material: "Doped Si (n+ Source/Drain + p-Body)",
      process: "SADP / SAQP 패터닝 → Masking Trim → Ion Implant",
      defect: "ACT Pinch/Bridge, Edge Roughness → Ion/Ioff 편차",
      desc: "6F² 구조의 핵심! 한 개의 대각선 Active 섬이 가운데 BL Contact(DC) 1개를 공유하고 양쪽 끝에 Storage Node Contact(SNC) 2개를 연결합니다."
    },
    bg: {
      kicker: "STEP 3 · FEOL GATE",
      title: "BG / BCAT (매립형 워드라인 · 게이트)",
      sub: "Buried Gate / Recessed Word Line",
      material: "Gate Oxide + TiN Barrier + W Core + SiN Capping",
      process: "Recess Etch → Gate Ox → TiN/W Fill → Etch-back → SiN Cap",
      defect: "GIDL 누설, Row Hammer (RHH), WL Seam/Open",
      desc: "Active 실리콘을 깊이 파서 금속 게이트를 땅속에 묻은 구조입니다. 채널 길이를 확보해 단채널 효과를 줄이고 위쪽 BL과의 기생용량(C_WL-BL)을 획기적으로 낮춥니다."
    },
    blc: {
      kicker: "STEP 4 · MOL CONTACT",
      title: "BLC / DC (비트라인 다이렉트 콘택)",
      sub: "Bit Line Contact (Direct Contact)",
      material: "Doped Poly-Si / W Plug",
      process: "DC Open Etch → Clean → Fill → CMP",
      defect: "DC Misalign, High Rc, WL-BLC Short",
      desc: "대각선 Active 섬의 정중앙과 Bit Line(BL)을 연결하는 첫 번째 수직 콘택입니다. 접촉 저항(Rc)을 최소화하는 것이 중요합니다."
    },
    bl: {
      kicker: "STEP 4 · MOL BIT LINE",
      title: "BL (비트라인 + 스페이서 + 캡핑)",
      sub: "Bit Line Stack · WL과 직교(90°) 배열",
      material: "TiN + W Line + SiN/Air-Gap Spacer + SiN Cap",
      process: "BL Stack Depo → SAQP/EUV Etch → Air-Gap Spacer",
      defect: "BL-SNC Bridge, High C_BL → Sensing Margin 악화",
      desc: "워드라인(BG)과 수직으로 교차하며 커패시터의 미세 전하를 Sense Amp로 전달합니다. 라인 간 기생 정전용량(C_BL)을 줄이기 위해 Air-Gap 스페이서를 적극 도입합니다."
    },
    snc: {
      kicker: "STEP 5 · MOL CONTACT",
      title: "SNC (스토리지 노드 콘택)",
      sub: "Self-Aligned Contact (SAC) to Active",
      material: "Poly-Si / TiN / W Plug",
      process: "SAC Etch (BL Cap 선택비 활용) → Metal Fill → Etch-back",
      defect: "SNC Not-Open, SNC-BL Short (SAC Fail)",
      desc: "BL 옆 좁은 틈 사이로 Self-Aligned 식각을 내려 Active 양끝(Drain/Source)과 상부 커패시터를 연결하는 고난도 콘택입니다."
    },
    lp: {
      kicker: "STEP 5 · MOL PAD",
      title: "LP (랜딩 패드)",
      sub: "Hexagonal-Packed Landing Pad",
      material: "W / TiN (EUV 패터닝)",
      process: "LP Depo → EUV Litho → Etch → IMD Gap-fill",
      defect: "LP Bridge (인접 패드 단락), Overlay Shift",
      desc: "대각선 Active의 좁은 SNC 간격을 위쪽 커패시터(SN)의 육각 벌집 배열(Honeycomb)에 맞게 넓게 재배치해 주는 징검다리 금속 패드입니다."
    },
    sn: {
      kicker: "STEP 6 · CAPACITOR",
      title: "SN (스토리지 노드 하부 전극)",
      sub: "High-Aspect-Ratio Cylinder/Pillar (AR > 60:1)",
      material: "ALD TiN (초박막 전도성 전극)",
      process: "Mold Oxide Depo → HARC Etch → ALD TiN → Wet Dip-out",
      defect: "SN Leaning (쓰러짐), Bridge, HARC Twisting/Bowing",
      desc: "실제 '0과 1'의 전하를 저장하는 원통/기둥 구조입니다. 좁은 면적에서 높은 정전용량(Cs)을 얻기 위해 극도로 높고 가늘게(AR 60:1 이상) 세웁니다."
    },
    sup: {
      kicker: "STEP 6 · CAPACITOR SUPPORT",
      title: "Supporter Mesh (지지대)",
      sub: "Multi-Tier SiN Mechanical Support",
      material: "SiN / SiCN",
      process: "Mold 중간층 삽입 → Hole Open → Dip-out 후 유지",
      defect: "Supporter Crack, Strip Residue → Leaning 유발",
      desc: "Mold 산화막을 습식 식각(Dip-out)으로 녹여낼 때 키가 큰 SN 기둥들이 표면장력으로 서로 쓰러져 붙는(Leaning) 현상을 막아주는 다층 그물망 버팀목입니다."
    },
    hkp: {
      kicker: "STEP 6 · CAPACITOR DIELECTRIC",
      title: "High-k ZAZ & Top Plate (유전막 · 상부 전극)",
      sub: "ZrO₂/Al₂O₃/ZrO₂ + Plate Electrode",
      material: "ALD ZAZ (High-k) + TiN/SiGe Plate",
      process: "ALD ZAZ → Annealing → ALD TiN / SiGe Plate Fill",
      defect: "Leakage Current (I_leak), TDDB 신뢰성, EOT 증가",
      desc: "SN 전극 외벽을 나노미터 두께의 고유전율(ZAZ) 절연막으로 감싼 뒤, 공통 상부 전극(Plate)으로 덮어 대용량 커패시터를 완성합니다."
    },
    mlc: {
      kicker: "STEP 7 · BEOL CONTACT & METAL",
      title: "MLC · M0 · M1 · M2 (금속 배선)",
      sub: "Metal Line Contact & Global Interconnect",
      material: "W (MLC/M0) + Cu (M1/M2 Dual Damascene) + Low-k IMD",
      process: "Via/Trench Etch → Barrier/Seed → ECP → Cu CMP",
      defect: "RC Delay, Electromigration(EM), Cu Dishing/Void",
      desc: "커패시터 상부 Plate와 주변 회로(Peri)를 외부 전원·I/O 패드까지 연결하는 다층 금속 배선층입니다."
    }
  };

  // Clipping plane (CATIA-style Section Cut)
  const clipPlane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 99);
  const allMaterials = [];
  const pickableMeshes = [];
  let labelSprites = [];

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

  // Layer groups with step number & explode offset
  const layers = [
    { key: "sub", name: "SUB · Si 기판", color: "#475569", step: 1, explodeY: -1.6, group: new THREE.Group(), visible: true },
    { key: "iso_act", name: "ISO/ACT · 소자분리·활성", color: "#3b82f6", step: 2, explodeY: -0.5, group: new THREE.Group(), visible: true },
    { key: "bg", name: "BG · 매립 게이트(WL)", color: "#f59e0b", step: 3, explodeY: 0.55, group: new THREE.Group(), visible: true },
    { key: "bl", name: "BL/BLC · 비트라인", color: "#ef4444", step: 4, explodeY: 1.75, group: new THREE.Group(), visible: true },
    { key: "snc", name: "SNC/LP · 콘택·패드", color: "#a855f7", step: 5, explodeY: 3.15, group: new THREE.Group(), visible: true },
    { key: "sn", name: "SN/ZAZ · 커패시터", color: "#10b981", step: 6, explodeY: 5.05, group: new THREE.Group(), visible: true },
    { key: "sup", name: "Supporter/Plate", color: "#2dd4bf", step: 6, explodeY: 5.95, group: new THREE.Group(), visible: true },
    { key: "mlc", name: "MLC/BEOL · 배선", color: "#f97316", step: 7, explodeY: 7.75, group: new THREE.Group(), visible: true },
  ];
  const layerMap = {};
  layers.forEach(l => { layerMap[l.key] = l; scene.add(l.group); });

  // ---------- 1. P-type Si Substrate ----------
  const subMat = makeMat(0x334155, { roughness: 0.72, metalness: 0.25 });
  const subMesh = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 1.15, 8.6), subMat), "sub");
  subMesh.position.set(0, -1.05, 0);
  layerMap.sub.group.add(subMesh);
  layerMap.sub.group.add(makeLabel("Si SUB (P-Well)", -4.0, -1.05, 4.9, "#64748b"));

  // ---------- 2. ISO (STI SiO2) & Diagonal 6F² Active Fins ----------
  const isoMat = makeMat(0x38bdf8, { transparent: true, opacity: 0.26, roughness: 0.15, metalness: 0.05 });
  const isoBox = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 1.05, 8.6), isoMat), "iso");
  isoBox.position.set(0, 0.05, 0);
  layerMap.iso_act.group.add(isoBox);

  const actMat = makeMat(0x60a5fa, { roughness: 0.35, metalness: 0.35, emissive: 0x1d4ed8, emissiveIntensity: 0.08 });
  const activeCenters = [];
  const xCoords = [-3.0, 0.0, 3.0];
  const zCoords = [-2.0, 2.0];
  const tilt = 0.34; // ~20° classic 6F² diagonal active fin
  const actLen = 2.95;

  zCoords.forEach((cz, zi) => {
    xCoords.forEach((cx, xi) => {
      const fin = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(actLen, 1.06, 0.76), actMat), "act");
      fin.position.set(cx + (zi % 2 === 1 ? 0.45 : -0.45), 0.06, cz);
      fin.rotation.y = tilt;
      layerMap.iso_act.group.add(fin);
      const cPos = fin.position.clone();
      const dx = Math.cos(tilt) * (actLen * 0.37);
      const dz = -Math.sin(tilt) * (actLen * 0.37);
      activeCenters.push({
        center: cPos,
        sn1: new THREE.Vector3(cPos.x - dx, cPos.y, cPos.z - dz),
        sn2: new THREE.Vector3(cPos.x + dx, cPos.y, cPos.z + dz),
      });
    });
  });
  layerMap.iso_act.group.add(makeLabel("ISO (STI) + ACT", -4.1, 0.25, 4.9, "#38bdf8"));

  // ---------- 3. BG / BCAT (Buried Gate / Word Lines along Z axis) ----------
  const bgOxMat = makeMat(0xfde68a, { transparent: true, opacity: 0.50, roughness: 0.25, metalness: 0.1 });
  const bgMetalMat = makeMat(0xf59e0b, { roughness: 0.25, metalness: 0.82 });
  const bgCapMat = makeMat(0xfbbf24, { transparent: true, opacity: 0.72, roughness: 0.35, metalness: 0.2 });

  const wlPositions = [-3.9, -2.1, -0.9, 0.9, 2.1, 3.9];
  wlPositions.forEach(wx => {
    // Gate oxide shell
    const ox = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.86, 8.6), bgOxMat), "bg");
    ox.position.set(wx, 0.10, 0);
    layerMap.bg.group.add(ox);
    // TiN / W recessed metal core
    const core = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.54, 8.62), bgMetalMat), "bg");
    core.position.set(wx, -0.02, 0);
    layerMap.bg.group.add(core);
    // SiN Capping layer flush with active top
    const cap = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.28, 8.6), bgCapMat), "bg");
    cap.position.set(wx, 0.41, 0);
    layerMap.bg.group.add(cap);
  });
  layerMap.bg.group.add(makeLabel("BG (BCAT / WL)", 3.9, 0.75, 4.9, "#f59e0b"));

  // ---------- 4. BL / BLC (Direct Contact + Bit Line orthogonal along X axis) ----------
  const blcMat = makeMat(0xfb7185, { roughness: 0.28, metalness: 0.72 });
  const blMat = makeMat(0xef4444, { roughness: 0.24, metalness: 0.82 });
  const blSpMat = makeMat(0xfca5a5, { transparent: true, opacity: 0.28, roughness: 0.18, metalness: 0.1 });
  const blCapMat = makeMat(0xf87171, { transparent: true, opacity: 0.55, roughness: 0.35, metalness: 0.2 });

  activeCenters.forEach(ac => {
    const plug = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.20, 0.78, 20), blcMat), "blc");
    plug.position.set(ac.center.x, 0.90, ac.center.z);
    layerMap.bl.group.add(plug);
  });

  zCoords.forEach(bz => {
    // Bit Line metal
    const line = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.34, 0.34), blMat), "bl");
    line.position.set(0, 1.38, bz);
    layerMap.bl.group.add(line);
    // BL Capping SiN
    const cap = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.30, 0.38), blCapMat), "bl");
    cap.position.set(0, 1.70, bz);
    layerMap.bl.group.add(cap);
    // Air-gap / SiN Spacers (both sides)
    [-0.28, 0.28].forEach(off => {
      const sp = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.62, 0.16), blSpMat), "bl");
      sp.position.set(0, 1.52, bz + off);
      layerMap.bl.group.add(sp);
    });
  });
  layerMap.bl.group.add(makeLabel("BL / BLC (Bit Line)", 4.6, 1.55, 2.0, "#ef4444"));

  // ---------- 5. SNC (Storage Node Contact) & LP (Landing Pads) ----------
  const sncMat = makeMat(0xa855f7, { roughness: 0.30, metalness: 0.68 });
  const lpMat = makeMat(0xc084fc, { roughness: 0.22, metalness: 0.85 });
  const lpPositions = [];

  activeCenters.forEach(ac => {
    [ac.sn1, ac.sn2].forEach(pt => {
      const snc = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.16, 1.56, 20), sncMat), "snc");
      snc.position.set(pt.x, 1.36, pt.z);
      layerMap.snc.group.add(snc);

      // Slightly staggered Landing Pad to feed honeycomb SN array
      const lp = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.40, 0.35, 0.28, 6), lpMat), "lp");
      lp.position.set(pt.x, 2.26, pt.z);
      layerMap.snc.group.add(lp);
      lpPositions.push(new THREE.Vector3(pt.x, 2.40, pt.z));
    });
  });
  layerMap.snc.group.add(makeLabel("SNC + LP (Landing Pad)", -4.1, 2.35, 3.2, "#c084fc"));

  // ---------- 6. SN (Storage Node Cylinder/Pillar) + High-k ZAZ + Supporter + Plate ----------
  const snMat = makeMat(0x10b981, { roughness: 0.22, metalness: 0.82 });
  const zMat = makeMat(0x22d3ee, { transparent: true, opacity: 0.34, roughness: 0.12, metalness: 0.2, emissive: 0x0891b2, emissiveIntensity: 0.2 });
  const supMat = makeMat(0x2dd4bf, { transparent: true, opacity: 0.38, roughness: 0.30, metalness: 0.15 });
  const plateMat = makeMat(0x34d399, { transparent: true, opacity: 0.30, roughness: 0.22, metalness: 0.7 });

  const snHeight = 4.25;
  const snBaseY = 2.40;
  lpPositions.forEach(lp => {
    // Inner ALD TiN cylinder/pillar
    const pillar = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.25, snHeight, 24), snMat), "sn");
    pillar.position.set(lp.x, snBaseY + snHeight / 2, lp.z);
    layerMap.sn.group.add(pillar);

    // Thin outer High-k ZAZ dielectric shell
    const zaz = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.32, snHeight + 0.08, 24), zMat), "hkp");
    zaz.position.set(lp.x, snBaseY + snHeight / 2 + 0.04, lp.z);
    layerMap.sn.group.add(zaz);
  });

  // 2-tier SiN Supporter Mesh plates stabilizing HARC SN pillars
  [snBaseY + snHeight * 0.42, snBaseY + snHeight * 0.82].forEach(sy => {
    const sup = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.12, 6.2), supMat), "sup");
    sup.position.set(0, sy, 0);
    layerMap.sup.group.add(sup);
  });

  // Top Common Plate Electrode covering all SN capacitors
  const plate = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(10.0, 0.36, 6.4), plateMat), "hkp");
  plate.position.set(0, snBaseY + snHeight + 0.24, 0);
  layerMap.sup.group.add(plate);

  layerMap.sn.group.add(makeLabel("SN (TiN + High-k ZAZ)", -4.3, 4.7, 3.6, "#10b981"));
  layerMap.sup.group.add(makeLabel("Supporter / Plate", 3.9, 6.1, 3.5, "#2dd4bf"));

  // ---------- 7. MLC / BEOL (M0 W + V0 + M1 Cu + V1 + M2 Cu) ----------
  const mlcMat = makeMat(0x94a3b8, { roughness: 0.26, metalness: 0.86 });
  const m1Mat = makeMat(0xf97316, { roughness: 0.24, metalness: 0.88 });
  const m2Mat = makeMat(0xfb923c, { roughness: 0.22, metalness: 0.88 });
  const mlcBaseY = snBaseY + snHeight + 0.42;

  // MLC contacts rising from Plate / peri edges
  [[-3.2, -1.8], [-1.0, 1.8], [1.2, -1.8], [3.2, 1.8]].forEach(([mx, mz]) => {
    const cPlug = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.15, 0.95, 16), mlcMat), "mlc");
    cPlug.position.set(mx, mlcBaseY + 0.47, mz);
    layerMap.mlc.group.add(cPlug);
  });
  // M0 Tungsten lines
  [-1.8, 1.8].forEach(mz => {
    const m0 = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(9.6, 0.20, 0.36), mlcMat), "mlc");
    m0.position.set(0, mlcBaseY + 1.02, mz);
    layerMap.mlc.group.add(m0);
  });
  // V0 Vias & M1 Copper lines
  [-2.6, 0.0, 2.6].forEach(mx => {
    const v0a = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.46, 12), m1Mat), "mlc");
    v0a.position.set(mx, mlcBaseY + 1.32, mx < 0 ? -1.8 : 1.8);
    layerMap.mlc.group.add(v0a);

    const m1 = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.24, 6.2), m1Mat), "mlc");
    m1.position.set(mx, mlcBaseY + 1.62, 0);
    layerMap.mlc.group.add(m1);
  });
  // V1 Vias & M2 Top Copper power bus
  [-2.6, 2.6].forEach(mx => {
    const v1 = registerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.45, 12), m2Mat), "mlc");
    v1.position.set(mx, mlcBaseY + 1.92, 0);
    layerMap.mlc.group.add(v1);
  });
  const m2 = registerMesh(new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.32, 0.68), m2Mat), "mlc");
  m2.position.set(0, mlcBaseY + 2.24, 0);
  layerMap.mlc.group.add(m2);
  layerMap.mlc.group.add(makeLabel("MLC / M0 / M1 / M2", 0.0, mlcBaseY + 2.9, 0.0, "#f97316"));

  // Build Layer Checkboxes
  const layerListEl = document.getElementById("layer-list");
  layers.forEach(l => {
    const lbl = document.createElement("label");
    lbl.className = "layer-item";
    lbl.innerHTML = `<input type="checkbox" checked data-layer="${l.key}"/><span class="swatch" style="background:${l.color};"></span><span>${l.name}</span>`;
    lbl.querySelector("input").addEventListener("change", e => {
      l.visible = e.target.checked;
      applyState();
    });
    layerListEl.appendChild(lbl);
  });

  // State controls
  const STEP_NAMES = {
    1: "Step 1 · Si 기판 (SUB)",
    2: "Step 2 · ISO (STI) & 6F² ACT",
    3: "Step 3 · BG / BCAT (매립 WL)",
    4: "Step 4 · BL / BLC (비트라인)",
    5: "Step 5 · SNC / LP (콘택·패드)",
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
    const v = Number(clipSlider.value) / 100; // -1..1
    if (clipAxis === "none") {
      clipVal.textContent = "OFF";
      return;
    }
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

  stepSlider.addEventListener("input", e => {
    curStep = Number(e.target.value);
    applyState();
  });
  expSlider.addEventListener("input", e => {
    explodeRatio = Number(e.target.value) / 100;
    applyState();
  });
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

  // Camera Presets with smooth lerp
  const CAM_PRESETS = {
    iso:   { pos: [13.5, 10.5, 14.0], target: [0, 3.6, 0] },
    top:   { pos: [0.01, 21.0, 0.01], target: [0, 2.0, 0] },
    front: { pos: [0, 3.8, 17.5],     target: [0, 3.6, 0] },
    side:  { pos: [18.0, 3.8, 0.01],  target: [0, 3.6, 0] },
    sn:    { pos: [5.2, 6.2, 5.5],    target: [0.4, 4.4, 0.5] }
  };
  let camGoal = null;
  document.querySelectorAll("[data-cam]").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-cam]").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      const p = CAM_PRESETS[btn.dataset.cam];
      camGoal = { pos: new THREE.Vector3(...p.pos), target: new THREE.Vector3(...p.target) };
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

  // Raycaster click-to-inspect
  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  let selectedPart = null;
  let downPt = null;

  renderer.domElement.addEventListener("pointerdown", e => { downPt = { x: e.clientX, y: e.clientY }; });
  renderer.domElement.addEventListener("pointerup", e => {
    if (!downPt) return;
    if (Math.hypot(e.clientX - downPt.x, e.clientY - downPt.y) > 5) return; // ignore drags
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);

    const visiblePick = pickableMeshes.filter(m => {
      let o = m;
      while (o) { if (!o.visible) return false; o = o.parent; }
      return true;
    });
    const hits = raycaster.intersectObjects(visiblePick, false);
    if (!hits.length) return;
    const pid = hits[0].object.userData.partId;
    if (!pid || !PART_INFO[pid]) return;
    highlightPart(pid);
    showInspector(pid);
  });

  function highlightPart(pid) {
    selectedPart = pid;
    pickableMeshes.forEach(m => {
      const mat = m.material;
      if (m.userData.partId === pid) {
        mat.emissive.setHex(0x38bdf8);
        mat.emissiveIntensity = 0.42;
      } else {
        mat.emissive.setHex(mat.userData.baseEmissive);
        mat.emissiveIntensity = mat.userData.baseEmissiveInt;
      }
    });
  }

  function showInspector(pid) {
    const info = PART_INFO[pid];
    document.getElementById("ins-kicker").textContent = info.kicker;
    document.getElementById("ins-title").textContent = info.title;
    document.getElementById("ins-sub").textContent = info.sub;
    document.getElementById("ins-body").innerHTML =
      `<div>${info.desc}</div>` +
      `<div class="ins-row"><b>주요 소재</b><br/>${info.material}</div>` +
      `<div class="ins-row"><b>핵심 단위공정</b><br/>${info.process}</div>` +
      `<div class="ins-row"><b>주요 불량/리스크</b><br/><span class="ins-defect">${info.defect}</span></div>`;
  }

  // Resize handling
  window.addEventListener("resize", () => {
    const w = window.innerWidth, h = window.innerHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  });

  // Main render loop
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
