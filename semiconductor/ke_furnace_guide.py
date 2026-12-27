"""Kokusai Electric (KE) QUIXACE-II / AdvancedAce Large-Batch Vertical Furnace Manual & Process Improvement Guide."""

from __future__ import annotations

import base64

KE_GUIDE_REV = "k2_readable_typography"

_FONT = "-apple-system, BlinkMacSystemFont, 'Pretendard', 'Segoe UI', 'Apple SD Gothic Neo', sans-serif"


def _compact(html: str) -> str:
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def build_ke_quixace_cutaway_svg() -> str:
    """Return a clean, zero-overlap vertical cutaway SVG (940×520) of KE QUIXACE-II / AdvancedAce."""
    callouts = [
        (50,  "#ef4444", "5~7 Zone Fast-Ramp LGO 히터 (독립 PID)", 416, 86),
        (86,  "#38bdf8", "Outer / Inner 이중 석영 반응관 (Quartz Tube)", 392, 118),
        (122, "#22d3ee", "Multi-Hole 석영 인젝터 (상·중·하 유량 분할)", 202, 152),
        (158, "#f472b6", "300mm 웨이퍼 100~150매 + 상·하 Dummy 슬롯", 285, 186),
        (194, "#c084fc", "Side Plasma / Radical Box (저온 ALD NH₃*)", 408, 212),
        (230, "#fbbf24", "Cascade Profile / Spike TC (열전대 온도 피드백)", 384, 246),
        (266, "#94a3b8", "단열 페데스탈(Pedestal) &amp; 저속 회전축 (1~5 rpm)", 285, 314),
        (302, "#34d399", "Auto-Shutter &amp; N₂ 진공 Loadlock (O₂ &lt; 1~2 ppm)", 285, 376),
        (338, "#fb923c", "150~180°C 히팅 배기관 (NH₄Cl 고체 석출 방지)", 444, 318),
        (374, "#60a5fa", "APC 스로틀 밸브 (압력 PID · 막힘 FDC 감시)", 478, 356),
        (410, "#2dd4bf", "수랭식 NH₄Cl Cold Trap → Dry Pump · ClF₃ 세정", 506, 404),
    ]
    leaders = []
    for ly, col, label, sx, sy in callouts:
        leaders.append(
            f'<polyline points="{sx},{sy} 574,{sy} 592,{ly} 606,{ly}" fill="none" stroke="{col}" stroke-width="1.25" stroke-opacity="0.85"/>'
            f'<circle cx="{sx}" cy="{sy}" r="3.2" fill="{col}"/>'
            f'<rect x="610" y="{ly - 10}" width="10" height="10" rx="2.5" fill="{col}"/>'
            f'<text x="626" y="{ly - 1}" fill="#e2e8f0" font-size="11.2" font-weight="700">{label}</text>'
        )

    # Wafer stack lines inside quartz boat (x=224..346, y=106..278)
    wafers = []
    for i in range(23):
        wy = 108 + i * 7.4
        is_dummy = i < 2 or i > 20
        wcol = "#64748b" if is_dummy else ("#22d3ee" if i % 2 == 0 else "#f472b6")
        wafers.append(
            f'<line x1="228" y1="{wy:.1f}" x2="342" y2="{wy:.1f}" stroke="{wcol}" stroke-width="2.2" stroke-opacity="0.9"/>'
        )

    # Multi-zone heater blocks on left & right of outer tube
    heaters = []
    zone_names = ["TOP", "C-TOP", "CTR", "C-BTM", "BTM"]
    for idx, zname in enumerate(zone_names):
        hy = 82 + idx * 42
        heaters.append(
            f'<rect x="132" y="{hy}" width="24" height="36" rx="4" fill="rgba(239,68,68,0.28)" stroke="#ef4444" stroke-width="1.2"/>'
            f'<text x="144" y="{hy + 21}" text-anchor="middle" fill="#fecaca" font-size="7.2" font-weight="800">{zname}</text>'
            f'<rect x="414" y="{hy}" width="24" height="36" rx="4" fill="rgba(239,68,68,0.28)" stroke="#ef4444" stroke-width="1.2"/>'
        )

    # Horizontal laminar cross-flow arrows
    flows = []
    for fy in (126, 162, 198, 234, 266):
        flows.append(
            f'<line x1="206" y1="{fy}" x2="362" y2="{fy}" stroke="#67e8f9" stroke-width="1.1" stroke-dasharray="4,3" stroke-opacity="0.75"/>'
            f'<polygon points="362,{fy - 2.5} 368,{fy} 362,{fy + 2.5}" fill="#67e8f9" opacity="0.8"/>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 520" width="1880" height="1040" font-family="{_FONT}">
      <defs>
        <linearGradient id="keBg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#0b1220"/>
          <stop offset="100%" stop-color="#13203b"/>
        </linearGradient>
        <pattern id="keGrid" width="24" height="24" patternUnits="userSpaceOnUse">
          <path d="M 24 0 L 0 0 0 24" fill="none" stroke="rgba(148,163,184,0.08)" stroke-width="0.8"/>
        </pattern>
      </defs>
      <rect width="940" height="520" fill="url(#keBg)"/>
      <rect width="940" height="520" fill="url(#keGrid)"/>

      <!-- Top Header -->
      <text x="24" y="24" fill="#38bdf8" font-size="11" font-weight="800" letter-spacing="1.0">KOKUSAI ELECTRIC · QUIXACE-II / AdvancedAce (300mm LARGE-BATCH 100~150W)</text>
      <text x="916" y="24" text-anchor="end" fill="#94a3b8" font-size="10.2" font-weight="600">LP-CVD &amp; Batch ALD 종형 퍼니스 구조도</text>

      <!-- Left Diagram Frame -->
      <rect x="24" y="34" width="534" height="404" rx="8" fill="rgba(2,6,23,0.46)" stroke="rgba(148,163,184,0.20)" stroke-width="1"/>

      <!-- Forced Air Cooling Jacket -->
      <rect x="118" y="54" width="334" height="248" rx="16" fill="none" stroke="rgba(56,189,248,0.24)" stroke-width="1.2" stroke-dasharray="5,4"/>
      <text x="110" y="72" text-anchor="end" fill="#7dd3fc" font-size="8.5" font-weight="700">급속 냉각</text>
      <text x="110" y="84" text-anchor="end" fill="#94a3b8" font-size="7.8">Air Blower</text>

      <!-- 5-Zone Heaters -->
      {"".join(heaters)}

      <!-- Outer Quartz Tube (Domed top) -->
      <path d="M 170 296 L 170 96 Q 170 60 285 60 Q 400 60 400 96 L 400 296" fill="rgba(56,189,248,0.06)" stroke="#38bdf8" stroke-width="2.4"/>
      <!-- Inner Quartz Tube -->
      <rect x="186" y="84" width="198" height="210" rx="6" fill="rgba(15,23,42,0.45)" stroke="#7dd3fc" stroke-width="1.5" stroke-dasharray="6,2"/>

      <!-- Multi-Hole Quartz Injector (left inside inner tube) -->
      <rect x="196" y="96" width="8" height="212" rx="3" fill="rgba(34,211,238,0.35)" stroke="#22d3ee" stroke-width="1.5"/>
      <!-- Gas supply bottom manifold -->
      <polyline points="62,324 199,324 199,308" fill="none" stroke="#22d3ee" stroke-width="2.2"/>
      <rect x="38" y="308" width="92" height="32" rx="5" fill="rgba(6,182,212,0.16)" stroke="#22d3ee" stroke-width="1"/>
      <text x="84" y="322" text-anchor="middle" fill="#67e8f9" font-size="8.2" font-weight="800">MFC 가스박스</text>
      <text x="84" y="334" text-anchor="middle" fill="#cbd5e1" font-size="7.4">DCS/HCDS·NH₃·SiH₄·PH₃</text>

      <!-- ClF3 / NF3 In-situ Dry Clean Branch -->
      <rect x="38" y="266" width="84" height="28" rx="5" fill="rgba(244,63,94,0.16)" stroke="#fb7185" stroke-width="1"/>
      <text x="80" y="279" text-anchor="middle" fill="#fda4af" font-size="8.0" font-weight="800">In-situ 세정</text>
      <text x="80" y="289" text-anchor="middle" fill="#fecdd3" font-size="7.3">ClF₃ / NF₃</text>
      <polyline points="122,280 156,280 156,324" fill="none" stroke="#fb7185" stroke-width="1.4" stroke-dasharray="3,2"/>

      <!-- Quartz Boat Pillars + Wafers -->
      <line x1="224" y1="98" x2="224" y2="288" stroke="#cbd5e1" stroke-width="2.2"/>
      <line x1="346" y1="98" x2="346" y2="288" stroke="#cbd5e1" stroke-width="2.2"/>
      {"".join(wafers)}
      {"".join(flows)}

      <!-- Side Remote Plasma / Radical Unit (right side of tube) -->
      <rect x="400" y="182" width="32" height="62" rx="5" fill="rgba(192,132,252,0.22)" stroke="#c084fc" stroke-width="1.6"/>
      <text x="416" y="211" text-anchor="middle" fill="#e9d5ff" font-size="7.6" font-weight="800">RF</text>
      <text x="416" y="222" text-anchor="middle" fill="#e9d5ff" font-size="7.0" font-weight="700">NH₃*</text>

      <!-- Profile Thermocouple (TC) Rod -->
      <line x1="380" y1="92" x2="380" y2="292" stroke="#fbbf24" stroke-width="1.8" stroke-dasharray="2,2"/>

      <!-- Heat-Insulating Pedestal & Magnetic Rotation Seal -->
      <rect x="242" y="290" width="86" height="36" rx="4" fill="#475569" stroke="#94a3b8" stroke-width="1.2"/>
      <text x="285" y="311" text-anchor="middle" fill="#f1f5f9" font-size="8.4" font-weight="700">단열 Pedestal</text>
      <rect x="276" y="326" width="18" height="22" fill="#64748b"/>
      <text x="285" y="341" text-anchor="middle" fill="#fde047" font-size="7.5" font-weight="800">↻</text>

      <!-- Auto-Shutter & N2 Vacuum Loadlock Chamber -->
      <rect x="170" y="348" width="230" height="8" rx="2" fill="#10b981"/>
      <rect x="162" y="358" width="246" height="68" rx="6" fill="rgba(16,185,129,0.10)" stroke="#34d399" stroke-width="1.3"/>
      <text x="285" y="382" text-anchor="middle" fill="#a7f3d0" font-size="9.8" font-weight="800">N₂ Purge / Vacuum Loadlock (L/L)</text>
      <text x="285" y="398" text-anchor="middle" fill="#cbd5e1" font-size="8.4">산소 O₂ &lt; 1~2 ppm 유지 · 자연산화막 억제 · Boat Elevator</text>
      <text x="285" y="414" text-anchor="middle" fill="#6ee7b7" font-size="8.0" font-weight="700">↕ FOUP 로더 고속 이재 (QTAT)</text>

      <!-- Heated Exhaust Pipe -> APC -> Cold Trap -> Dry Pump -->
      <polyline points="400,286 456,286 456,356 518,356 518,414" fill="none" stroke="#fb923c" stroke-width="5.5" stroke-linecap="round"/>
      <polyline points="400,286 456,286 456,356 518,356 518,414" fill="none" stroke="#0f172a" stroke-width="2.5" stroke-linecap="round"/>
      <!-- APC Valve symbol -->
      <rect x="466" y="343" width="28" height="24" rx="4" fill="#1e3a8a" stroke="#60a5fa" stroke-width="1.4"/>
      <text x="480" y="358" text-anchor="middle" fill="#dbeafe" font-size="7.8" font-weight="800">APC</text>
      <!-- NH4Cl Cold Trap & Pump -->
      <rect x="484" y="386" width="64" height="38" rx="5" fill="rgba(45,212,191,0.18)" stroke="#2dd4bf" stroke-width="1.4"/>
      <text x="516" y="403" text-anchor="middle" fill="#99f6e4" font-size="8.0" font-weight="800">Cold Trap</text>
      <text x="516" y="416" text-anchor="middle" fill="#cbd5e1" font-size="7.2">NH₄Cl 포집</text>

      <!-- Right Callout Leaders -->
      {"".join(leaders)}

      <!-- Dedicated Bottom Engineering Summary Bar (cleanly below y=440) -->
      <rect x="24" y="452" width="892" height="52" rx="8" fill="rgba(15,23,42,0.90)" stroke="rgba(56,189,248,0.34)" stroke-width="1"/>
      <text x="40" y="472" fill="#38bdf8" font-size="10.2" font-weight="800">🔧 기계공학 핵심 포인트:</text>
      <text x="172" y="472" fill="#f1f5f9" font-size="9.8" font-weight="600">Cross-Flow 층류 분사(Multi-Injector) + 5-Zone 온도 구배(Temp Tilt) + 보트 회전(1~5 rpm)으로 150매 산포(&lt; ±1%) 달성</text>
      <text x="40" y="491" fill="#fb923c" font-size="10.0" font-weight="800">⚠️ NIT 배기 열역학:</text>
      <text x="154" y="491" fill="#cbd5e1" font-size="9.6">DCS/HCDS + NH₃ 부산물(NH₄Cl)은 150°C 이하에서 고체 파우더로 석출 → 배관 165~180°C 보온 후 Cold Trap에서 집중 포집</text>
    </svg>"""
    return svg


def render_ke_quixace_cutaway_html() -> str:
    b64 = base64.b64encode(build_ke_quixace_cutaway_svg().encode("utf-8")).decode("ascii")
    return _compact(f"""
    <div class="glass-card" style="padding:18px 20px; margin:10px 0 16px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:11px;">
        <div>
          <span style="font-size:0.80rem; font-weight:800; color:#0e7490; background:rgba(6,182,212,0.14); border:1px solid rgba(6,182,212,0.38); padding:3px 10px; border-radius:999px; margin-right:8px;">KE LARGE-BATCH MANUAL</span>
          <span style="font-size:1.14rem; font-weight:800; color:#1c1917;">🏭 Kokusai Electric QUIXACE-II / AdvancedAce 내부 하드웨어 단면도</span>
        </div>
        <span style="font-size:0.88rem; color:#57534e; font-weight:600;">300mm 100~150매급 · LP-CVD &amp; Batch ALD 겸용 (우클릭 → 이미지 확대/저장)</span>
      </div>
      <img src="data:image/svg+xml;base64,{b64}" alt="KE QUIXACE-II Vertical Furnace Cutaway"
           style="width:100%; max-width:1480px; margin:0 auto; height:auto; display:block; border-radius:10px; border:1px solid rgba(56,189,248,0.28); box-shadow:0 8px 22px rgba(2,6,23,0.18);"/>
    </div>
    """)


KE_SUBSYSTEM_MANUAL: list[dict] = [
    {
        "module": "1. 이중 석영 반응관 (Outer / Inner Quartz Tube)",
        "spec": "고순도 합성 석영 · 공정 압력 0.1 ~ 10 Torr (LP-CVD / ALD)",
        "role": "외관은 진공 압력 하중을 버티는 압력용기, 내관(Liner)은 가스가 웨이퍼 사이로만 수평 층류(Cross-Flow)로 흐르게 가두는 풍동 가이드입니다.",
        "fdc": "적산 막두께(Accum Thickness μm) 상한 관리 — SiN 누적 인장응력 초과 시 박리 파티클 급증, PM 시 불산 습식세정 후 두께/핀홀 검사",
    },
    {
        "module": "2. Multi-Hole 석영 인젝터 & MFC 가스 박스",
        "spec": "Top / Mid / Btm 다단 분사 노즐 · 고속 응답 MFC & ALD 밸브",
        "role": "100~150매 상·중·하 위치별 전구체 소모(Depletion)를 보상하도록 높이별 분사 유량을 독립 배분합니다. ALD 모드에선 초단위 Pulse/Purge 교차 분사를 수행합니다.",
        "fdc": "MFC 유량 편차 · 노즐 홀 막힘/세정 확장에 따른 특정 슬롯 구간 두께 튐(Slot Trend 이상) 모니터링",
    },
    {
        "module": "3. 5~7 Zone Fast-Ramp LGO 히터 & Cascade TC",
        "spec": "400 ~ 800°C 운전 · 히터 Spike TC + 내부 Profile TC 이중 루프",
        "role": "QTAT(고속 승·강온) 저열용량 히터와 강제 공랭 블로워로 대기 시간을 줄이고, 상·하단 열손실을 독립 보상해 ±0.3°C급 평탄도 또는 의도적 Temp Tilt(1~3°C)를 구현합니다.",
        "fdc": "Ramp-Up 중 Over-shoot 유무, 존별 Power Output(%) 비정상 편차(단열재 열화 또는 TC 위치 틀어짐 신호)",
    },
    {
        "module": "4. 석영 보트(Boat) 회전 기구 & 단열 Pedestal",
        "spec": "100~150매 적재 + 상·하 Dummy/Filler · 1~5 rpm 자성유체 진공 씰 회전",
        "role": "인젝터가 한쪽 벽에 있어 생기는 원주 방향 비대칭을 보트 회전으로 평균화(WIW 균일화)하고, 하부 단열통(Pedestal)이 도어 쪽 열 유출을 차단합니다.",
        "fdc": "보트 회전 모터 토크(Torque) 헌팅, 보트 슬롯(링) 마모에 따른 웨이퍼 에지 스크래치 및 고온 Slip 결함",
    },
    {
        "module": "5. N₂ Purge / Vacuum Loadlock (L/L) & Auto-Shutter",
        "spec": "투입 전 잔류 산소 O₂ < 1~2 ppm · 수분(H₂O) 차단 이재실",
        "role": "대기 중 산소가 뜨거운 튜브로 빨려 들어가 실리콘 표면에 자연산화막(Native Oxide)을 만드는 것을 원천 차단합니다(특히 SNC1/BLC Poly 접촉 저항 R_c에 직결).",
        "fdc": "L/L O₂ Analyzer 농도 인터락, 보트 다운 시 노구 자동 셔터(Auto-Shutter) 실링 및 L/L 차압 안정성",
    },
    {
        "module": "6. Side Plasma / Radical Box (저온 Batch ALD NIT)",
        "spec": "13.56 MHz RF 용량결합/리모트 라디칼 · 450~580°C 저온 질화",
        "role": "저온에서 열분해되지 않는 NH₃를 반응관 측면 플라즈마 박스에서 활성 라디칼(NH*, N*)로 쪼개 공급해, 이온 충격 없이 깊은 트렌치/홀 내부를 치밀하게 질화시킵니다.",
        "fdc": "RF Forward / Reflected Power 매칭 상태, 플라즈마 방전관 석영 마모에 따른 파티클 및 라디칼 효율 저하(WER 상승)",
    },
    {
        "module": "7. 히팅 배기 라인 · APC 밸브 · NH₄Cl Cold Trap",
        "spec": "배관 보온 150~180°C · APC 압력 PID · 수랭식 포집 트랩",
        "role": "NIT(DCS/HCDS + NH₃) 부산물인 NH₄Cl이 배관이나 APC 밸브에 고체 파우더로 끼지 않도록 기체 상태로 통과시킨 뒤, 펌프 직전 Cold Trap에서 한꺼번에 응축·포집합니다.",
        "fdc": "동일 가스 유량 대비 APC 밸브 개도율(Position %) 점진 상승 여부(= 배관/트랩 파우더 막힘 조기 경보!), Base Pressure & Leak Rate(mTorr/min)",
    },
]


KE_RECIPE_STEPS: list[tuple[str, str, str, str]] = [
    ("STEP 1", "N₂ L/L 퍼지 & 웨이퍼 이재", "FOUP에서 보트로 100~150매(상·하 더미 포함) 적재 후 L/L 진공 배기·N₂ 치환 (O₂ < 1~2 ppm)", "더미 웨이퍼 코팅 이력 불일치 시 끝단 슬롯 산포 흔들림"),
    ("STEP 2", "Boat-In (스탠바이 온도 투입)", "Auto-Shutter 오픈 후 스탠바이 온도(예: 400~550°C) 반응관 내부로 보트 상승·밀폐", "고온 급속 투입 시 웨이퍼 내외부 열응력 차이로 Slip/Warpage 주의"),
    ("STEP 3", "Pump-Down & Leak Check", "고진공 배기 후 밸브를 잠가 압력 상승률(Leak Rate, mTorr/min)로 미세 외기 누설 검증", "O-링 열화 미세 리크 시 SiO₂ 혼입 → Poly 저항 폭등 · SiN WER 악화"),
    ("STEP 4", "Fast Ramp-Up & Temp 안정화", "목표 공정 온도로 승온(QTAT 2단 램프) 후 내부 Profile TC가 ±0.3°C 이내 수렴할 때까지 대기", "안정화 부족 시 초기 핵생성 두께 편차 / 과다 시 TPT(생산성) 손실"),
    ("STEP 5", "Pre-Purge / 표면 컨디셔닝", "고순도 N₂/H₂ 또는 NH₃ 프리플로우로 웨이퍼 표면 흡착 수분 제거 및 질화 시드면 형성", "SNC1/BLC Poly는 계면 자연산화막 2~3Å만 남아도 접촉저항 불량"),
    ("STEP 6", "Main Deposition (증착 본 공정)", "💎 NIT ALD: [DCS/HCDS 도징 → N₂ 퍼지 → NH₃* 라디칼 → N₂ 퍼지] × N사이클 / 🟣 POLY CVD: SiH₄(Si₂H₆) + PH₃ 연속·스텝 유입", "Multi-Injector 유량비 · 압력(확산성) · Temp Tilt 3박자가 산포/갭필 결정"),
    ("STEP 7", "Post-Purge & 치밀화 어닐", "미반응 전구체·잔류 Cl/H 가스를 완전 배기하고 필요 시 N₂/NH₃ 분위기로 막질 치밀화", "퍼지 부족 시 막 내 Cl 잔류 → 후속 불산(HF) 세정에서 WER 폭발"),
    ("STEP 8", "Fast Ramp-Down & N₂ Backfill", "강제 공랭 블로워를 가동해 스탠바이 온도로 강온 후 N₂로 상압(Atm) 복귀", "급격한 N₂ 퍼지 시 배기구/바닥 파티클 비산(Turbulence) 방지용 Soft-Vent 필수"),
    ("STEP 9", "Boat-Out · 냉각 & 주기적 건식세정", "L/L에서 냉각 후 FOUP 반출 · 적산 두께 도달 시 빈 보트 넣은 채 ClF₃ / NF₃ In-situ Dry Clean 수행", "ClF₃ 세정 초기 발열 피크(Exothermic) 제어 실패 시 석영 인젝터 노즐 손상"),
]


KE_PI_ITEMS: list[dict] = [
    {
        "id": "PI-01",
        "cat": "🎯 산포 개선 (W2W/WIW)",
        "target": "NIT & POLY 공통",
        "title": "Multi-Zone Injector 유량 분할비 선행 튜닝으로 Temp Tilt 최소화",
        "problem": "100~150매 배치에서 상류→하류 가스 고갈(Depletion)을 잡으려고 히터 온도 구배(Temp Tilt 3~5°C)만 크게 주면, 두께는 맞아도 상단·하단 웨이퍼의 막질(SiN WER, Poly 결정립·도핑 농도)이 달라지는 부작용 발생.",
        "action": "Top / Mid / Btm 분리 인젝터의 MFC 유량 배분비(Flow Split Ratio)로 가스 분압을 먼저 평탄화하고, 히터 Temp Tilt는 ±1.0°C 이내 미세 보정용으로만 제한.",
        "effect": "보트 전 슬롯 두께 산포(W2W < ±0.8%) + 상·하단 막질(WER·면저항 Rs) 동시 균일화",
    },
    {
        "id": "PI-02",
        "cat": "🎯 산포 개선 (W2W/WIW)",
        "target": "NIT & POLY 공통",
        "title": "웨이퍼 에지 과증착(Bull's-eye · Edge Thick) 개선 — 저압 확산 & Ring Boat 차폐",
        "problem": "웨이퍼 간격(Pitch)이 좁은 대량 적재에서는 반응 가스가 웨이퍼 가장자리(Edge)에서 먼저 소모되어 중심부가 얇게 나오는 WIW 동심원 불균일 발생.",
        "action": "① 공정 압력을 낮춰 가스 평균자유행로(Mean Free Path)를 확대해 웨이퍼 중심부 확산성 향상, ② 전구체 분압 하향(표면반응 율속 영역 운전), ③ 보트 지지부(Ring-type Boat) 형상으로 에지 유량 차폐.",
        "effect": "웨이퍼 내 산포(WIW) 30~50% 개선 → 300mm 에지 다이(Edge Die) 수율 확보",
    },
    {
        "id": "PI-03",
        "cat": "🎯 산포 개선 (W2W/WIW)",
        "target": "NIT & POLY 공통",
        "title": "상·하단 Dummy Wafer 표면 코팅 이력 표준화 (End-Slot Loading Effect 제거)",
        "problem": "세정 직후 새 Bare-Si 더미를 넣었을 때와 두껍게 코팅된 더미를 넣었을 때 표면적·흡착률 차이로 양산 최상단/최하단 5~10매 두께가 2~4% 튀는 현상.",
        "action": "더미 교체 후 의무 Pre-Coating 최소 두께 기준 수립 + 더미 적산 두께 상한 도달 시 자동 교체 인터락(MES 연동) 표준화.",
        "effect": "PM/세정 직후 첫 런(1st Run) 산포 안정화 및 Test/Monitor 웨이퍼 소모 절감",
    },
    {
        "id": "PI-04",
        "cat": "💎 막질·수율 (WER/Gap-fill/Stress)",
        "target": "💎 NIT (SNC2·LP·Supporter)",
        "title": "저온 Batch ALD SiN의 불산 습식식각률(WER) 개선 — Cl 불순물 퍼지 & 2단 라디칼 질화",
        "problem": "열예산 때문에 550°C 이하로 낮춘 DCS/HCDS SiN 막 내부에 미반응 염소(-Cl)와 N-H 결합이 남으면, 후속 HF 세정 때 SNC Fence나 Supporter의 Seam이 녹아 브릿지·기둥 쓰러짐 발생.",
        "action": "전구체 퍼지 효율 최적화 + NH₃* 플라즈마 라디칼 스텝을 [저압 침투 → 고파워 표면 치밀화] 2단 분할하거나 마지막에 N₂/NH₃ In-situ 플라즈마 치밀화(MARORA 원리) 추가.",
        "effect": "막 내 Cl 함량 급감 → HF WER 20~35% 감소, SNC2 Fence 브릿지 및 Supporter 손상 방어",
    },
    {
        "id": "PI-05",
        "cat": "💎 막질·수율 (WER/Gap-fill/Stress)",
        "target": "💎 NIT & 🟣 POLY",
        "title": "BG Flush Cap · LP Iso · SNC1 미세 Seam / Void 제거 — 2-Step Seed & 저분압 Gap-fill",
        "problem": "고종횡비 트렌치/홀 입구 모서리(Overhang)가 먼저 자라 닫히면서 중앙에 세로 빈틈(Seam/Keyhole)이 형성 → CMP 후 열려 세정액 침투 및 단락 유발.",
        "action": "① 초기 저온·고압 초박막 균일 핵생성(Seed Layer) 스텝 후 ② 본 증착은 저압·저분압(Sticking Coefficient 낮춤) 스텝으로 분리, 필요 시 Depo-Etch-Depo 사이클 적용.",
        "effect": "1cnm 미세 패턴 Seam 열림 불량 제거 및 CMP 후 표면 디펙트 급감",
    },
    {
        "id": "PI-06",
        "cat": "💎 막질·수율 (WER/Gap-fill/Stress)",
        "target": "🟣 POLY (SNC1 · BLC)",
        "title": "In-situ Doped Poly(SiP) 접촉 저항(R_c) 개선 — L/L O₂ 극저 제어 & PH₃ Step-Grading",
        "problem": "보트 투입 시 계면에 3~5Å 자연산화막만 끼어도 SNC1-ACT 접촉 저항이 치솟고, 초기부터 PH₃ 가스를 과다 주입하면 실리콘 핵생성이 방해받아 표면 거칠기(Roughness)와 핀홀 악화.",
        "action": "① Loadlock N₂ 퍼지 시퀀스 강화(O₂ < 1 ppm 확인 후 저온 Boat-In), ② 계면 초박막 무도핑/저도핑 Seed 형성 직후 PH₃ 유량을 단계적으로 올리는 Step-Grading 레시피 적용.",
        "effect": "계면 산화막 억제 + 매끈한 결정립 확보 → 콘택 저항(R_c) 하향 안정화 및 tREF Tail 개선",
    },
    {
        "id": "PI-07",
        "cat": "💎 막질·수율 (WER/Gap-fill/Stress)",
        "target": "💎 NIT (3단 Supporter)",
        "title": "60층 SN Supporter SiN 막 응력(Film Stress) 타겟팅으로 Leaning & Warpage 동시 제어",
        "problem": "SiN 인장 응력(Tensile Stress)이 과하면 300mm 웨이퍼가 휘어(Bow/Warpage) EUV 노광 정렬(Overlay)이 틀어지고, 응력이 부족하면 Wet Dip-out 후 SN 기둥이 도미노처럼 쓰러짐(Leaning).",
        "action": "전구체/NH₃ 유량비, 증착 온도, RF 라디칼 파워에 따른 Si-H / N-H 결합비 곡선을 매핑해 웨이퍼 휨 허용치 내 최적 인장 응력(Sweet Spot MPa) 레시피 고정.",
        "effect": "CAP 공정 최대 수율 킬러인 SN Leaning 불량 감소 + 후속 포토 Overlay 마진 확보",
    },
    {
        "id": "PI-08",
        "cat": "🛡️ 파티클·PM 연장",
        "target": "💎 NIT 전용 (배기계)",
        "title": "NH₄Cl 파우더 배관 막힘 제로화 — 열화상 Cold-Spot 단열 보강 & APC 개도율 FDC 예지보전",
        "problem": "배기 벨로우즈·플랜지 이음새(150°C 이하 냉점)에 NH₄Cl 흰색 결정이 쌓이면 압력이 흔들리고(APC 헌팅), 덩어리가 역류해 대량 파티클 사고 유발.",
        "action": "① 열화상 카메라로 배기 라인 전 구간 스캔 후 플랜지 히팅 자켓 보강(165~180°C 유지), ② 동일 가스 유량 스텝의 ‘APC 밸브 개도율(%) 추세 기울기’에 FDC 사전 경고를 걸어 막히기 전 Cold Trap 선제 교체.",
        "effect": "돌발 압력 알람(Unscheduled Down) 제로화 및 대형 파티클 로트 사고 예방",
    },
    {
        "id": "PI-09",
        "cat": "🛡️ 파티클·PM 연장",
        "target": "NIT & POLY 공통",
        "title": "ClF₃ / NF₃ In-situ Dry Clean 2단 희석 레시피로 석영 인젝터 부식 억제 & PM 주기 연장",
        "problem": "튜브 누적막 제거용 ClF₃ 건식 세정 초반에 격렬한 발열 반응(Exothermic Peak)이 일어나면 석영 인젝터 노즐 분사구 가장자리가 함께 깎여 넓어지며 슬롯 산포가 망가짐.",
        "action": "세정 초반에는 N₂ 고희석·저유량 ClF₃로 표면 다공성 층만 부드럽게 깎아 발열 피크를 누른 뒤 본 세정으로 넘기는 2-Step Soft Clean 적용 + 노즐 내부 N₂ 역퍼지 밸런싱.",
        "effect": "고가 석영 인젝터/튜브 수명 25%+ 연장(원가 절감) 및 세정 후 파티클 안정화 시간 단축",
    },
    {
        "id": "PI-10",
        "cat": "⚡ 생산성 (QTAT/TPT)",
        "target": "QUIXACE-II 생산성",
        "title": "수율 영향 없는 TPT(런타임) 다이어트 — 2단 가변 Ramp-Rate & RGA 기반 Idle Purge 단축",
        "problem": "100~150매 배치 1런당 수 시간이 걸려 라인 병목(Bottleneck) 발생. 관행적으로 넣어둔 과도한 온도 안정화 대기 시간과 여유 퍼지 시간이 누적 손실 유발.",
        "action": "① 열응력 슬립 위험이 없는 중저온 구간(~600°C 이하)은 최대 Ramp-Up 속도 적용 후 목표점 30°C 전 감속(오버슈트 방지), ② 실제 압력/잔류가스 도달 데이터 기반으로 비핵심 Purge·Stabilize 스텝 초 단위 최적화.",
        "effect": "막질·산포 동등 수준 유지하면서 런당 Cycle Time 7~12% 단축 → 장비당 일간 처리량(WPD) 증대",
    },
]


def render_ke_kpi_strip_html() -> str:
    items = [
        ("주력 모델 (Large-Batch)", "QUIXACE-II / AdvancedAce", "300mm 100~150매 + 상·하 Dummy", "#0e7490"),
        ("Batch ALD 글로벌 점유율", "약 65 ~ 70% (1위)", "TEL(TELINDY)과 종형 퍼니스 양강", "#1d4ed8"),
        ("온도 · 산소 정밀도", "5~7 Zone (±0.3°C)", "N₂ Loadlock O₂ < 1~2 ppm", "#7e22ce"),
        ("핵심 공정개선 4대 축", "산포 · 막질 · 파티클 · TPT", "Injector 분할 · WER · NH₄Cl · QTAT", "#b45309"),
    ]
    cards = [
        f'<div class="glass-card" style="padding:15px 18px; border-top:3.5px solid {col};">'
        f'<div style="font-size:0.84rem; font-weight:700; color:#57534e;">{k}</div>'
        f'<div style="font-size:1.22rem; font-weight:800; color:{col}; margin:5px 0 3px 0;">{v}</div>'
        f'<div style="font-size:0.86rem; color:#57534e;">{s}</div>'
        f'</div>'
        for k, v, s, col in items
    ]
    return _compact(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:13px; margin:8px 0 14px 0;">
      {"".join(cards)}
    </div>
    """)


def render_ke_hardware_manual_html() -> str:
    rows = [
        f'<tr style="border-bottom:1px solid rgba(28,25,23,0.08); vertical-align:top;">'
        f'<td style="padding:11px 12px; font-weight:800; color:#0e7490; min-width:210px;">{m["module"]}'
        f'<div style="font-size:0.82rem; color:#57534e; font-weight:600; margin-top:3px;">{m["spec"]}</div></td>'
        f'<td style="padding:11px 12px; color:#1c1917; line-height:1.6;">{m["role"]}</td>'
        f'<td style="padding:11px 12px; color:#b91c1c; font-weight:600; line-height:1.58;">{m["fdc"]}</td>'
        f'</tr>'
        for m in KE_SUBSYSTEM_MANUAL
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:14px 0; overflow-x:auto;">
      <div style="font-weight:800; font-size:1.14rem; color:#1c1917; margin-bottom:5px;">📘 QUIXACE-II / AdvancedAce 7대 하드웨어 모듈 매뉴얼 &amp; FDC 감시 포인트</div>
      <div style="font-size:0.92rem; color:#57534e; margin-bottom:12px;">기계·열·유체 설계 원리와 현업 인터락/FDC(Fault Detection &amp; Classification) 핵심 관리 항목</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.93rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.15); color:#44403c; font-size:0.85rem;">
            <th style="padding:9px 12px; text-align:left;">하드웨어 모듈 · 기본 스펙</th>
            <th style="padding:9px 12px; text-align:left;">기계·유체적 동작 원리</th>
            <th style="padding:9px 12px; text-align:left;">현장 FDC 감시 · PM 체크포인트</th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
    """)


def render_ke_recipe_sequence_html() -> str:
    rows = [
        f'<div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-left:4.5px solid #0284c7; border-radius:11px; padding:13px 15px;">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px; margin-bottom:5px;">'
        f'<span style="font-size:0.98rem; font-weight:800; color:#1c1917;"><span style="color:#0284c7; margin-right:7px;">{st_no}</span>{name}</span>'
        f'</div>'
        f'<div style="font-size:0.92rem; color:#1c1917; line-height:1.58; margin-bottom:7px;">{desc}</div>'
        f'<div style="font-size:0.86rem; color:#92400e; background:rgba(245,158,11,0.11); padding:6px 10px; border-radius:7px; line-height:1.5;">⚠️ <b>실무 주의:</b> {warn}</div>'
        f'</div>'
        for st_no, name, desc, warn in KE_RECIPE_STEPS
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:14px 0;">
      <div style="font-weight:800; font-size:1.14rem; color:#1c1917; margin-bottom:5px;">⏱️ 표준 Recipe 9단계 운전 시퀀스 매뉴얼 (Boat-In → 증착 → Dry Clean)</div>
      <div style="font-size:0.92rem; color:#57534e; margin-bottom:12px;">NIT(시간분할 Batch ALD)와 POLY(연속/스텝 LP-CVD) 공통 런 시퀀스 및 단계별 사고 포인트</div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(340px, 1fr)); gap:12px;">
        {"".join(rows)}
      </div>
    </div>
    """)


def render_ke_pi_cards_html(category: str = "전체", keyword: str = "") -> str:
    kw = keyword.strip().lower()
    filtered = [
        it for it in KE_PI_ITEMS
        if (category == "전체" or it["cat"] == category)
        and (
            not kw
            or kw in it["title"].lower()
            or kw in it["problem"].lower()
            or kw in it["action"].lower()
            or kw in it["effect"].lower()
            or kw in it["target"].lower()
        )
    ]
    if not filtered:
        return '<div class="glass-card" style="padding:16px; color:#57534e;">조건에 맞는 공정개선 아이템이 없습니다.</div>'

    cat_colors = {
        "🎯 산포 개선 (W2W/WIW)": "#1d4ed8",
        "💎 막질·수율 (WER/Gap-fill/Stress)": "#0e7490",
        "🛡️ 파티클·PM 연장": "#b91c1c",
        "⚡ 생산성 (QTAT/TPT)": "#15803d",
    }
    cards = []
    for it in filtered:
        col = cat_colors.get(it["cat"], "#1d4ed8")
        cards.append(
            f'<div class="glass-card" style="padding:18px 20px; border-left:5px solid {col}; margin-bottom:13px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">'
            f'<div>'
            f'<span style="font-size:0.82rem; font-weight:800; color:{col}; background:{col}14; padding:3px 10px; border-radius:999px; margin-right:8px;">{it["id"]} · {it["cat"]}</span>'
            f'<span style="font-size:1.08rem; font-weight:800; color:#1c1917;">{it["title"]}</span>'
            f'</div>'
            f'<span style="font-size:0.84rem; font-weight:700; color:#44403c; background:rgba(28,25,23,0.06); padding:3px 10px; border-radius:6px;">적용: {it["target"]}</span>'
            f'</div>'
            f'<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(310px, 1fr)); gap:11px; font-size:0.94rem; line-height:1.62;">'
            f'<div style="background:rgba(185,28,28,0.05); border:1px solid rgba(185,28,28,0.16); border-radius:9px; padding:11px 13px;">'
            f'<b style="color:#b91c1c;">🔍 현상 · 원인 (Pain Point)</b><br/><span style="color:#1c1917;">{it["problem"]}</span></div>'
            f'<div style="background:rgba(14,116,144,0.06); border:1px solid rgba(14,116,144,0.18); border-radius:9px; padding:11px 13px;">'
            f'<b style="color:#0e7490;">🛠️ 개선 레시피 · 하드웨어 솔루션</b><br/><span style="color:#1c1917;">{it["action"]}</span></div>'
            f'<div style="background:rgba(21,128,61,0.06); border:1px solid rgba(21,128,61,0.18); border-radius:9px; padding:11px 13px;">'
            f'<b style="color:#15803d;">📈 기대 효과 (KPI 개선)</b><br/><span style="color:#1c1917; font-weight:600;">{it["effect"]}</span></div>'
            f'</div>'
            f'</div>'
        )
    return _compact("".join(cards))
