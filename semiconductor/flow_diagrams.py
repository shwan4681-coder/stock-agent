"""Color-coded SK Hynix DRAM cross-section & Front/Middle/End 8-step diagrams rendered as crisp 2x HiDPI SVG images."""

from __future__ import annotations

import base64
from xml.sax.saxutils import escape as _esc

DIAGRAM_REV = "d7_skhynix_newsroom_8step_m0"

_FONT = "-apple-system, BlinkMacSystemFont, 'Pretendard', 'Segoe UI', 'Apple SD Gothic Neo', sans-serif"

_BG_DEFS = """
  <defs>
    <linearGradient id="cadBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1220"/>
      <stop offset="100%" stop-color="#13203b"/>
    </linearGradient>
    <pattern id="cadGrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="rgba(148,163,184,0.08)" stroke-width="0.8"/>
    </pattern>
    <filter id="glowCyan" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.0" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="glowMag" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.0" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="metalW" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#fbbf24"/>
      <stop offset="100%" stop-color="#d97706"/>
    </linearGradient>
    <linearGradient id="metalCu" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#fb923c"/>
      <stop offset="100%" stop-color="#ea580c"/>
    </linearGradient>
    <linearGradient id="snGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#059669"/>
      <stop offset="50%" stop-color="#34d399"/>
      <stop offset="100%" stop-color="#047857"/>
    </linearGradient>
    <linearGradient id="polyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f472b6"/>
      <stop offset="100%" stop-color="#be185d"/>
    </linearGradient>
    <linearGradient id="nitGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#67e8f9"/>
      <stop offset="100%" stop-color="#0891b2"/>
    </linearGradient>
    <linearGradient id="mufGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="rgba(251,191,36,0.42)"/>
      <stop offset="100%" stop-color="rgba(180,83,9,0.52)"/>
    </linearGradient>
  </defs>
"""


def _compact(html: str) -> str:
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def _svg_to_img_html(svg: str, alt: str, max_w: str = "100%") -> str:
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{alt}" '
        f'style="width:100%; max-width:{max_w}; margin:0 auto; height:auto; display:block; border-radius:10px; '
        f'border:1px solid rgba(56,189,248,0.28); box-shadow:0 8px 22px rgba(2,6,23,0.18);"/>'
    )


def _wrap_svg(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width * 2}" height="{height * 2}" font-family="{_FONT}">'
        f'{_BG_DEFS}'
        f'<rect width="{width}" height="{height}" fill="url(#cadBg)"/>'
        f'<rect width="{width}" height="{height}" fill="url(#cadGrid)"/>'
        f'{body}'
        f'</svg>'
    )


def build_newsroom_8step_overview_svg() -> str:
    """Build a crisp vector recreation of SK Hynix's official Front -> Middle -> End 8-step SEM/CAD process map."""
    # Helper patterns inside circular clipPaths matching the 8 actual SEM/CAD photos
    iso_pills = []
    for r in range(5):
        for c in range(5):
            px = 148 + c * 21 + (r % 2) * 10
            py = 114 + r * 20
            iso_pills.append(
                f'<rect x="{px}" y="{py}" width="9" height="24" rx="4.5" fill="#f1f5f9" '
                f'transform="rotate(20 {px + 4.5} {py + 12})"/>'
            )

    bg_boxes = []
    for r in range(4):
        for c in range(4):
            bx = 152 + c * 24
            by = 236 + r * 22
            col = "#a21caf" if (r + c) % 2 == 0 else "#0284c7"
            bg_boxes.append(f'<rect x="{bx}" y="{by}" width="13" height="13" fill="{col}" opacity="0.86"/>')

    blc_bars = []
    for r in range(5):
        for c in range(4):
            bx = 150 + c * 25 + (r % 2) * 8
            by = 358 + r * 18
            blc_bars.append(
                f'<rect x="{bx}" y="{by}" width="20" height="8" rx="2" fill="none" stroke="#d97706" stroke-width="1.3" '
                f'transform="rotate(-18 {bx + 10} {by + 4})"/>'
                f'<circle cx="{bx + 10}" cy="{by + 4}" r="2.2" fill="#fbbf24"/>'
            )

    gbl_grid = []
    for i in range(5):
        gx = 548 + i * 21
        gy = 116 + i * 20
        gbl_grid.append(f'<rect x="{gx}" y="104" width="7" height="106" fill="#15803d" opacity="0.72"/>')
        gbl_grid.append(f'<line x1="534" y1="{gy}" x2="646" y2="{gy - 14}" stroke="#b45309" stroke-width="3" opacity="0.65"/>')

    snc_cells = []
    for i in range(5):
        gx = 548 + i * 21
        snc_cells.append(f'<rect x="{gx}" y="226" width="6" height="106" fill="#166534" opacity="0.75"/>')
    for r in range(4):
        for c in range(4):
            sx = 556 + c * 21
            sy = 238 + r * 22
            snc_cells.append(f'<rect x="{sx}" y="{sy}" width="11" height="13" rx="2" fill="#991b1b" stroke="#f87171" stroke-width="0.9"/>')

    sn_pillars = []
    for i in range(9):
        px = 939 + i * 11.5
        sn_pillars.append(f'<rect x="{px:.1f}" y="170" width="6.5" height="84" fill="#475569"/>')

    body = f"""
      <defs>
        <clipPath id="cIso"><circle cx="196" cy="156" r="48"/></clipPath>
        <clipPath id="cBg"><circle cx="196" cy="278" r="48"/></clipPath>
        <clipPath id="cBlc"><circle cx="196" cy="400" r="48"/></clipPath>
        <clipPath id="cGbl"><circle cx="590" cy="156" r="48"/></clipPath>
        <clipPath id="cSnc"><circle cx="590" cy="278" r="48"/></clipPath>
        <clipPath id="cM0"><circle cx="590" cy="400" r="48"/></clipPath>
        <clipPath id="cSn"><circle cx="984" cy="212" r="50"/></clipPath>
        <clipPath id="cMlm"><circle cx="984" cy="350" r="50"/></clipPath>
      </defs>

      <text x="24" y="25" fill="#38bdf8" font-size="13.8" font-weight="900">📸 SK하이닉스 공식 DRAM 3구간 · 8대 핵심 공정 체계 (Front → Middle → End)</text>
      <text x="1156" y="25" text-anchor="end" fill="#94a3b8" font-size="11" font-weight="700">출처: SK하이닉스 뉴스룸 Etch기술담당 공식 프로세스 &amp; SEM/CAD 패턴 반영</text>

      <!-- COLUMN 1: FRONT (ISO -> BG -> BLC) -->
      <rect x="24" y="42" width="356" height="428" rx="12" fill="rgba(30,41,59,0.55)" stroke="#6366f1" stroke-width="1.6"/>
      <rect x="24" y="42" width="356" height="42" rx="12" fill="rgba(99,102,241,0.22)"/>
      <text x="202" y="68" text-anchor="middle" fill="#c7d2fe" font-size="15" font-weight="900">1. Front 구간 (ISO → BG → BLC)</text>

      <!-- ISO SEM Circle -->
      <g clip-path="url(#cIso)">
        <rect x="144" y="104" width="104" height="104" fill="#334155"/>
        {"".join(iso_pills)}
      </g>
      <circle cx="196" cy="156" r="48" fill="none" stroke="#818cf8" stroke-width="2.4"/>
      <text x="44" y="148" fill="#ffffff" font-size="13" font-weight="900">① ISO</text>
      <text x="44" y="166" fill="#a5b4fc" font-size="10.5" font-weight="700">(Isolation)</text>
      <text x="256" y="145" fill="#e2e8f0" font-size="10.6" font-weight="700">실리콘(Si) 식각해</text>
      <text x="256" y="161" fill="#67e8f9" font-size="10.6" font-weight="800">대각선 셀 액티브</text>
      <text x="256" y="177" fill="#cbd5e1" font-size="10.2">알약 섬 생성 (SEM)</text>

      <!-- BG CAD Circle -->
      <g clip-path="url(#cBg)">
        <rect x="144" y="226" width="104" height="104" fill="#090d16"/>
        <line x1="144" y1="252" x2="248" y2="252" stroke="#eab308" stroke-width="3" opacity="0.6"/>
        <line x1="144" y1="278" x2="248" y2="278" stroke="#eab308" stroke-width="3" opacity="0.6"/>
        <line x1="144" y1="304" x2="248" y2="304" stroke="#eab308" stroke-width="3" opacity="0.6"/>
        {"".join(bg_boxes)}
      </g>
      <circle cx="196" cy="278" r="48" fill="none" stroke="#818cf8" stroke-width="2.4"/>
      <text x="44" y="270" fill="#ffffff" font-size="13" font-weight="900">② BG</text>
      <text x="44" y="288" fill="#fcd34d" font-size="10.5" font-weight="700">(Buried Gate)</text>
      <text x="256" y="267" fill="#e2e8f0" font-size="10.6" font-weight="700">워드라인(WL)과</text>
      <text x="256" y="283" fill="#fde047" font-size="10.6" font-weight="800">전자 이동 채널</text>
      <text x="256" y="299" fill="#cbd5e1" font-size="10.2">땅속 매립 게이트</text>

      <!-- BLC CAD Circle -->
      <g clip-path="url(#cBlc)">
        <rect x="144" y="348" width="104" height="104" fill="#090d16"/>
        {"".join(blc_bars)}
      </g>
      <circle cx="196" cy="400" r="48" fill="none" stroke="#818cf8" stroke-width="2.4"/>
      <text x="44" y="392" fill="#ffffff" font-size="13" font-weight="900">③ BLC</text>
      <text x="44" y="410" fill="#fda4af" font-size="10.2" font-weight="700">(Bit Line Contact)</text>
      <text x="256" y="389" fill="#e2e8f0" font-size="10.6" font-weight="700">셀 액티브 중앙과</text>
      <text x="256" y="405" fill="#fda4af" font-size="10.6" font-weight="800">비트라인 연결점</text>
      <text x="256" y="421" fill="#cbd5e1" font-size="10.2">수직 콘택 형성</text>

      <!-- Arrow Col 1 -> Col 2 -->
      <polygon points="404,256 388,246 388,266" fill="#38bdf8"/>

      <!-- COLUMN 2: MIDDLE (GBL -> SNC -> M0) -->
      <rect x="412" y="42" width="356" height="428" rx="12" fill="rgba(30,41,59,0.55)" stroke="#0284c7" stroke-width="1.6"/>
      <rect x="412" y="42" width="356" height="42" rx="12" fill="rgba(2,132,199,0.24)"/>
      <text x="590" y="68" text-anchor="middle" fill="#bae6fd" font-size="15" font-weight="900">2. Middle 구간 (GBL → SNC → M0)</text>

      <!-- GBL CAD Circle -->
      <g clip-path="url(#cGbl)">
        <rect x="538" y="104" width="104" height="104" fill="#090d16"/>
        {"".join(gbl_grid)}
      </g>
      <circle cx="590" cy="156" r="48" fill="none" stroke="#38bdf8" stroke-width="2.4"/>
      <text x="430" y="146" fill="#ffffff" font-size="13" font-weight="900">④ GBL</text>
      <text x="430" y="163" fill="#fca5a5" font-size="9.6" font-weight="700">(Peri Gate +</text>
      <text x="430" y="177" fill="#fca5a5" font-size="9.6" font-weight="700">Cell Bit Line)</text>
      <text x="648" y="145" fill="#e2e8f0" font-size="10.5" font-weight="700">셀 비트라인과</text>
      <text x="648" y="161" fill="#fca5a5" font-size="10.5" font-weight="800">페리(Peri) 게이트</text>
      <text x="648" y="177" fill="#cbd5e1" font-size="10.2">동시 통합 형성!</text>

      <!-- SNC CAD Circle -->
      <g clip-path="url(#cSnc)">
        <rect x="538" y="226" width="104" height="104" fill="#090d16"/>
        {"".join(snc_cells)}
      </g>
      <circle cx="590" cy="278" r="48" fill="none" stroke="#38bdf8" stroke-width="2.4"/>
      <text x="430" y="268" fill="#ffffff" font-size="13" font-weight="900">⑤ SNC</text>
      <text x="430" y="285" fill="#d8b4fe" font-size="9.6" font-weight="700">(Storage Node</text>
      <text x="430" y="299" fill="#d8b4fe" font-size="9.6" font-weight="700">Contact 1·2)</text>
      <text x="648" y="267" fill="#e2e8f0" font-size="10.5" font-weight="700">셀 액티브 양끝과</text>
      <text x="648" y="283" fill="#d8b4fe" font-size="10.5" font-weight="800">스토리지 노드(SN)</text>
      <text x="648" y="299" fill="#cbd5e1" font-size="10.2">연결점 구축</text>

      <!-- M0 CAD Circle (Left Green Cell + Right Orange Peri [X] lines, exact Newsroom layout!) -->
      <g clip-path="url(#cM0)">
        <rect x="538" y="348" width="104" height="104" fill="#090d16"/>
        <!-- Left Cell array -->
        <rect x="544" y="352" width="5" height="96" fill="#16a34a" opacity="0.8"/>
        <rect x="556" y="352" width="5" height="96" fill="#16a34a" opacity="0.8"/>
        <rect x="568" y="352" width="5" height="96" fill="#16a34a" opacity="0.8"/>
        <rect x="580" y="352" width="5" height="96" fill="#16a34a" opacity="0.8"/>
        <circle cx="550" cy="378" r="4" fill="#dc2626" opacity="0.85"/>
        <circle cx="564" cy="396" r="4" fill="#dc2626" opacity="0.85"/>
        <circle cx="576" cy="414" r="4" fill="#dc2626" opacity="0.85"/>
        <!-- Right Peri M0 horizontal orange straps + yellow [X] S/D contacts -->
        <rect x="592" y="368" width="48" height="7" fill="#b45309"/>
        <rect x="592" y="388" width="48" height="7" fill="#b45309"/>
        <rect x="592" y="408" width="48" height="7" fill="#b45309"/>
        <rect x="592" y="428" width="48" height="7" fill="#b45309"/>
        <rect x="614" y="369" width="6" height="5" fill="#fde047"/>
        <rect x="614" y="389" width="6" height="5" fill="#fde047"/>
        <rect x="614" y="409" width="6" height="5" fill="#fde047"/>
        <rect x="614" y="429" width="6" height="5" fill="#fde047"/>
      </g>
      <circle cx="590" cy="400" r="48" fill="none" stroke="#facc15" stroke-width="2.6"/>
      <text x="430" y="392" fill="#fde047" font-size="13.5" font-weight="900">⑥ M0 ★</text>
      <text x="430" y="410" fill="#fef08a" font-size="10.2" font-weight="800">(Metal 0)</text>
      <text x="648" y="386" fill="#fde047" font-size="10.4" font-weight="900">★SN 직전 시공!</text>
      <text x="648" y="402" fill="#e2e8f0" font-size="10.2" font-weight="700">페리 S/D·BL 연결점</text>
      <text x="648" y="418" fill="#cbd5e1" font-size="10.2">+ 셀 SN 연결점(LP)</text>

      <!-- Arrow Col 2 -> Col 3 -->
      <polygon points="792,256 776,246 776,266" fill="#38bdf8"/>

      <!-- COLUMN 3: END (SN -> MLM) -->
      <rect x="800" y="42" width="356" height="428" rx="12" fill="rgba(30,41,59,0.55)" stroke="#0ea5e9" stroke-width="1.6"/>
      <rect x="800" y="42" width="356" height="42" rx="12" fill="rgba(14,165,233,0.24)"/>
      <text x="978" y="68" text-anchor="middle" fill="#e0f2fe" font-size="15" font-weight="900">3. End 구간 (SN → MLM)</text>

      <!-- SN Cross-section SEM Circle (exact greyscale tall pillars + horizontal Supporter bands!) -->
      <g clip-path="url(#cSn)">
        <rect x="932" y="160" width="104" height="104" fill="#e2e8f0"/>
        {"".join(sn_pillars)}
        <rect x="932" y="175" width="104" height="5.5" fill="#94a3b8"/>
        <rect x="932" y="198" width="104" height="5.5" fill="#94a3b8"/>
      </g>
      <circle cx="984" cy="212" r="50" fill="none" stroke="#34d399" stroke-width="2.6"/>
      <text x="818" y="204" fill="#ffffff" font-size="13.5" font-weight="900">⑦ SN</text>
      <text x="818" y="222" fill="#6ee7b7" font-size="10.2" font-weight="700">(Storage Node)</text>
      <text x="1042" y="198" fill="#6ee7b7" font-size="10.5" font-weight="800">셀 캐퍼시티 완성</text>
      <text x="1042" y="214" fill="#e2e8f0" font-size="10.2">고종횡비 하부전극</text>
      <text x="1042" y="230" fill="#cbd5e1" font-size="10.0">+ Supporter(단면SEM)</text>

      <!-- MLM CAD Circle (purple left via dots + grey thick metal straps + yellow [X] pads) -->
      <g clip-path="url(#cMlm)">
        <rect x="932" y="298" width="104" height="104" fill="#090d16"/>
        <rect x="940" y="314" width="6" height="6" fill="#c084fc"/>
        <rect x="940" y="328" width="6" height="6" fill="#c084fc"/>
        <rect x="940" y="342" width="6" height="6" fill="#c084fc"/>
        <rect x="940" y="356" width="6" height="6" fill="#c084fc"/>
        <rect x="940" y="370" width="6" height="6" fill="#c084fc"/>
        <rect x="954" y="312" width="78" height="12" rx="2" fill="#475569" stroke="#94a3b8" stroke-width="0.8"/>
        <rect x="954" y="334" width="78" height="12" rx="2" fill="#475569" stroke="#94a3b8" stroke-width="0.8"/>
        <rect x="954" y="356" width="78" height="12" rx="2" fill="#475569" stroke="#94a3b8" stroke-width="0.8"/>
        <rect x="954" y="378" width="78" height="12" rx="2" fill="#475569" stroke="#94a3b8" stroke-width="0.8"/>
        <rect x="1008" y="336" width="10" height="7" fill="#fde047"/>
        <rect x="1008" y="380" width="10" height="7" fill="#fde047"/>
      </g>
      <circle cx="984" cy="350" r="50" fill="none" stroke="#fb923c" stroke-width="2.6"/>
      <text x="818" y="342" fill="#ffffff" font-size="13.5" font-weight="900">⑧ MLM</text>
      <text x="818" y="360" fill="#fdba74" font-size="9.8" font-weight="700">(Multi Layer</text>
      <text x="818" y="374" fill="#fdba74" font-size="9.8" font-weight="700">Metal)</text>
      <text x="1042" y="338" fill="#fdba74" font-size="10.5" font-weight="800">외부 공급 전원 &amp;</text>
      <text x="1042" y="354" fill="#e2e8f0" font-size="10.2">내부 다층 배선으로</text>
      <text x="1042" y="370" fill="#cbd5e1" font-size="10.0">전공정 최종 마무리</text>
    """
    return _wrap_svg(1180, 484, body)


def render_newsroom_8step_overview_html() -> str:
    """Render SK Hynix Newsroom's official Front/Middle/End 8-step DRAM process map card."""
    img = _svg_to_img_html(
        build_newsroom_8step_overview_svg(),
        "SK하이닉스 공식 DRAM Front-Middle-End 8대 공정 프로세스",
        max_w="100%",
    )
    return _compact(f"""
    <div class="glass-card" style="padding:16px 20px; margin:10px 0 16px 0; border-left:5px solid #0284c7;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
        <div style="font-size:1.14rem; font-weight:800; color:#1c1917;">🏢 SK하이닉스 현업 3구간 · 8대 공정 표준 프로세스 (이천 DRAM Front · Middle · End 기준)</div>
        <span style="font-size:0.84rem; font-weight:800; color:#0369a1; background:rgba(2,132,199,0.12); padding:3px 11px; border-radius:999px;">ISO – BG – BLC – GBL – SNC – M0 – SN – MLM</span>
      </div>
      <div style="font-size:0.93rem; color:#44403c; margin-bottom:11px; line-height:1.6;">
        SK하이닉스 실제 Fab에서는 교과서식(FEOL/MOL/BEOL) 대신 <b>Front(ISO·BG·BLC) → Middle(GBL·SNC·M0) → End(SN·MLM)</b> 8단계로 구분합니다. 특히 <b>M0(Metal 0)</b>는 60층 커패시터(SN) 위가 아니라 <b>SN을 올리기 직전(Middle 마지막)</b>에 페리 S/D·비트라인·셀 SN 연결점을 먼저 만드는 핵심 공정입니다.
      </div>
      {img}
    </div>
    """)


def build_full_dram_cutaway_svg() -> str:
    """Return full-stack vertical cutaway SVG of SK Hynix DRAM with M0 in its true Middle position before SN."""
    dy = 44
    callouts = [
        ("#fb923c", "[End·MLM] 17층 M2 · 외부 공급 전원 다층배선 (Cu)", "외부 공급 전원과 클럭을 칩 전역에 분배하며 전공정을 마무리하는 배선", 538, 47 + dy),
        ("#f97316", "[End·MLM] 16층 M1 · 내부 다층배선 (Cu) & Passivation", "칩 내부 신호를 고속 연결하는 구리 배선 + 최상층 방수 질화막 코팅", 506, 75 + dy),
        ("#cbd5e1", "[End·MLM] 15층 MC / MLC · 상부 수직 메탈 콘택 (W)", "커패시터 상부(PL) 및 하부 페리 M0 배선에서 옥상 MLM으로 뽑은 콘택", 516, 112 + dy),
        ("#f472b6", "[End·SN] 14층 PL · 커패시터 상부전극 (🟣 SiGe/Poly)", "60층 스토리지 노드 사이를 100% 메워 셀 캐퍼시티를 완성하는 공통 지붕", 476, 136 + dy),
        ("#22d3ee", "[End·SN] 11층 Supporter · 💎 3단 질화막 수평 지지대", "뉴스룸 SN 단면 사진 속 상·중단 수평 버팀망 — 기둥 Bridge(붙음) 방지", 476, 159 + dy),
        ("#34d399", "[End·SN] 12~13층 SN (Storage Node) & 유전체 (ZAZ)", "데이터를 저장하는 유전체의 하부 전극(SN TiN)과 3중 고유전 저장막", 454, 196 + dy),
        ("#fde047", "[Middle·M0] 10층 M0 (Metal 0) · 페리 S/D & SN 연결점", "★SN 직전! 페리 S/D 연결점·비트라인 연결점·셀 SN 연결패드 동시 형성", 532, 247 + dy),
        ("#22d3ee", "[Middle·SNC] 08~09층 SNC2 & 💎 Fence · Spacer SiN", "셀 액티브~스토리지 노드 연결점 상부 금속관 + 앞뒤·옆집 차단 질화막", 446, 271 + dy),
        ("#22d3ee", "[Middle·GBL] 06층 GBL (Peri Gate + Cell Bit Line)", "셀 비트라인과 페리(주변부 회로) 게이트 동시 형성 + 💎 SAC·NAN SiN", 334, 308 + dy),
        ("#f472b6", "[Middle·SNC] 07층 SNC1 · 하부 연결점 (🟣 Poly/SiP)", "셀 액티브 손상(누설)을 막기 위해 아랫절반을 채운 폴리실리콘 완충관", 442, 318 + dy),
        ("#f472b6", "[Front·BLC] 05층 BLC (Bit Line Contact)", "셀 액티브 중앙과 비트라인의 연결점 형성 (🟣 Poly + 💎 측벽 SiN Liner)", 306, 338 + dy),
        ("#fbbf24", "[Front·BG] 04층 BG (Buried Gate · Word Line)", "워드라인과 전자 이동 채널(U자)을 땅속에 구현 (🟣 Poly + 💎 SiN Cap)", 392, 364 + dy),
        ("#22d3ee", "[Front·ISO] 01~03층 P-Si 기판 · 💎 ISO · 셀 액티브", "실리콘(Si)을 식각해 대각선 알약 모양의 셀 액티브 영역(S/D)을 생성", 542, 408 + dy),
    ]
    leader_xml = []
    for idx, (col, title, desc, sx, sy) in enumerate(callouts):
        y0 = 36 + idx * 37
        ly = y0 + 17
        elbow_x = 572 + (idx % 3) * 6
        leader_xml.append(
            f'<polyline points="{sx},{sy} {elbow_x},{sy} 602,{ly:.1f} 611,{ly:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="1.8" stroke-opacity="0.92" stroke-linejoin="round"/>'
            f'<circle cx="{sx}" cy="{sy}" r="4.2" fill="#0f172a" stroke="{col}" stroke-width="2"/>'
            f'<polygon points="620,{ly:.1f} 610,{ly - 4.8:.1f} 610,{ly + 4.8:.1f}" fill="{col}"/>'
            f'<rect x="622" y="{y0}" width="534" height="33.5" rx="6" fill="rgba(15,23,42,0.90)" stroke="{col}" stroke-opacity="0.50" stroke-width="1.1"/>'
            f'<rect x="622" y="{y0}" width="5" height="33.5" rx="2.5" fill="{col}"/>'
            f'<text x="636" y="{y0 + 13.5:.1f}" fill="#ffffff" font-size="11.4" font-weight="900">{_esc(title)}</text>'
            f'<text x="636" y="{y0 + 27.5:.1f}" fill="#cbd5e1" font-size="10.1" font-weight="600">{_esc(desc)}</text>'
        )

    body = f"""
      <!-- Header -->
      <text x="24" y="24" fill="#38bdf8" font-size="13.2" font-weight="900" letter-spacing="0.5">SK HYNIX DRAM · 전체 수직 단면도 (셀 Cell + 페리 Peri M0 실제 위치 반영 &amp; 화살표 해설)</text>
      <text x="1156" y="24" text-anchor="end" fill="#94a3b8" font-size="11" font-weight="700">Front(ISO·BG·BLC) → Middle(GBL·SNC·M0) → End(SN·MLM)</text>

      <!-- Cross-section viewport frame -->
      <rect x="24" y="36" width="538" height="478" rx="9" fill="rgba(2,6,23,0.48)" stroke="rgba(148,163,184,0.22)" stroke-width="1.2"/>
      <text x="252" y="61" text-anchor="middle" fill="#7dd3fc" font-size="10.3" font-weight="800">◀ 셀(Cell) 데이터 저장 영역</text>
      <text x="514" y="61" text-anchor="middle" fill="#fde047" font-size="10.1" font-weight="800">페리(Peri) ▶</text>
      <line x1="478" y1="50" x2="478" y2="492" stroke="rgba(250,204,21,0.28)" stroke-dasharray="4,3"/>

      <g transform="translate(0, {dy})">
        <!-- P-Si Substrate -->
        <rect x="34" y="396" width="518" height="24" rx="2" fill="#334155"/>
        <text x="260" y="412" text-anchor="middle" fill="#cbd5e1" font-size="10.2" font-weight="700">01층 · P-type Si 기판 (V_BB 음전압 인가)</text>

        <!-- ISO Oxide Trenches (left / cell-peri divider) -->
        <rect x="34" y="348" width="60" height="48" fill="#0369a1" opacity="0.65"/>
        <rect x="464" y="348" width="26" height="48" fill="#0369a1" opacity="0.65"/>
        <path d="M 92 348 L 92 395 L 36 395" fill="none" stroke="#22d3ee" stroke-width="3.2" filter="url(#glowCyan)"/>
        <path d="M 464 348 L 464 395 L 490 395 L 490 348" fill="none" stroke="#22d3ee" stroke-width="2.8" filter="url(#glowCyan)"/>

        <!-- Peri Active S/D on far right (x=492..550) -->
        <rect x="492" y="348" width="58" height="48" fill="#1e40af"/>
        <rect x="492" y="348" width="58" height="18" fill="#38bdf8"/>
        <text x="521" y="360" text-anchor="middle" fill="#082f49" font-size="7.8" font-weight="900">Peri S/D</text>
        <!-- Peri Gate formed simultaneously with GBL! -->
        <rect x="506" y="308" width="26" height="40" rx="2" fill="#ef4444" opacity="0.88"/>
        <text x="519" y="331" text-anchor="middle" fill="#fff" font-size="7.0" font-weight="800">Peri G</text>

        <!-- Continuous Saddle-Fin Cell ACT p-Body + 3 upper n+ segments -->
        <rect x="96" y="366" width="368" height="30" fill="#1d4ed8"/>
        <rect x="96" y="348" width="80" height="22" fill="#3b82f6"/>
        <rect x="224" y="348" width="114" height="22" fill="#3b82f6"/>
        <rect x="386" y="348" width="78" height="22" fill="#3b82f6"/>
        <text x="136" y="362" text-anchor="middle" fill="#e0f2fe" font-size="8.8" font-weight="800">n+</text>
        <text x="281" y="362" text-anchor="middle" fill="#e0f2fe" font-size="8.8" font-weight="800">n+ (BLC)</text>
        <text x="425" y="362" text-anchor="middle" fill="#e0f2fe" font-size="8.8" font-weight="800">n+</text>
        <text x="281" y="391" text-anchor="middle" fill="#bfdbfe" font-size="8.5" font-weight="700">03층 셀 액티브 영역 (Cell Active · Saddle-Fin)</text>

        <!-- 2 Recessed Buried Gate (BG) Trenches -->
        <rect x="176" y="348" width="48" height="30" fill="#fef08a" opacity="0.55"/>
        <rect x="182" y="361" width="36" height="13" fill="url(#metalW)"/>
        <rect x="182" y="354" width="36" height="7" fill="url(#polyGrad)"/>
        <rect x="178" y="347" width="44" height="7" fill="url(#nitGrad)"/>
        <text x="200" y="371" text-anchor="middle" fill="#1c1917" font-size="7.5" font-weight="800">BG</text>

        <rect x="338" y="348" width="48" height="30" fill="#fef08a" opacity="0.55"/>
        <rect x="344" y="361" width="36" height="13" fill="url(#metalW)"/>
        <rect x="344" y="354" width="36" height="7" fill="url(#polyGrad)"/>
        <rect x="340" y="347" width="44" height="7" fill="url(#nitGrad)"/>
        <text x="362" y="371" text-anchor="middle" fill="#1c1917" font-size="7.5" font-weight="800">BG</text>

        <!-- BLC (Center Bit Line Contact + Sidewall SiN Liner) -->
        <rect x="263" y="324" width="36" height="25" fill="url(#polyGrad)"/>
        <line x1="262" y1="324" x2="262" y2="349" stroke="#22d3ee" stroke-width="2.6" filter="url(#glowCyan)"/>
        <line x1="300" y1="324" x2="300" y2="349" stroke="#22d3ee" stroke-width="2.6" filter="url(#glowCyan)"/>
        <rect x="263" y="322" width="36" height="4" fill="#f5d0fe"/>

        <!-- GBL (Cell BL + NAN + SiN SAC Cap) -->
        <rect x="237" y="294" width="16" height="36" rx="3" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="2.2" filter="url(#glowCyan)"/>
        <rect x="309" y="294" width="16" height="36" rx="3" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="2.2" filter="url(#glowCyan)"/>
        <rect x="255" y="308" width="52" height="18" rx="2" fill="#ef4444"/>
        <rect x="255" y="294" width="52" height="14" rx="2" fill="url(#nitGrad)"/>
        <text x="281" y="321" text-anchor="middle" fill="#fff" font-size="9" font-weight="800">GBL</text>
        <text x="281" y="304" text-anchor="middle" fill="#083344" font-size="7.5" font-weight="800">SiN Cap</text>

        <!-- 10층 M0 (Metal 0) Level at y=240..256 BEFORE SN Capacitor! -->
        <rect x="38" y="240" width="436" height="16" fill="url(#nitGrad)" opacity="0.58"/>
        <!-- Peri S/D Contact + M0 (Metal 0) Tungsten Line at y=238..256 -->
        <rect x="536" y="256" width="10" height="92" fill="#cbd5e1"/>
        <rect x="484" y="238" width="66" height="18" rx="3" fill="#fde047" stroke="#ffffff" stroke-width="1.2"/>
        <text x="517" y="250" text-anchor="middle" fill="#1c1917" font-size="8.2" font-weight="900">10층 M0</text>

        <!-- Left & Right Split Contacts: SNC1 -> TiSi2 -> SNC2 -> Cell M0/SNLP -->
        <rect x="122" y="290" width="32" height="58" fill="url(#polyGrad)"/>
        <rect x="120" y="286" width="36" height="5" fill="#f5d0fe"/>
        <rect x="122" y="256" width="32" height="30" fill="#a855f7"/>
        <line x1="120" y1="256" x2="120" y2="286" stroke="#22d3ee" stroke-width="3.0" filter="url(#glowCyan)"/>
        <line x1="156" y1="256" x2="156" y2="286" stroke="#22d3ee" stroke-width="3.0" filter="url(#glowCyan)"/>
        <polygon points="102,240 174,240 166,256 110,256" fill="#d8b4fe"/>
        <text x="138" y="322" text-anchor="middle" fill="#fff" font-size="8.2" font-weight="800">SNC1</text>
        <text x="138" y="274" text-anchor="middle" fill="#fff" font-size="8.2" font-weight="800">SNC2</text>
        <text x="138" y="251" text-anchor="middle" fill="#3b0764" font-size="8.0" font-weight="900">SNLP(M0)</text>

        <rect x="410" y="290" width="32" height="58" fill="url(#polyGrad)"/>
        <rect x="408" y="286" width="36" height="5" fill="#f5d0fe"/>
        <rect x="410" y="256" width="32" height="30" fill="#a855f7"/>
        <line x1="408" y1="256" x2="408" y2="286" stroke="#22d3ee" stroke-width="3.0" filter="url(#glowCyan)"/>
        <line x1="444" y1="256" x2="444" y2="286" stroke="#22d3ee" stroke-width="3.0" filter="url(#glowCyan)"/>
        <polygon points="390,240 462,240 454,256 398,256" fill="#d8b4fe"/>
        <text x="426" y="322" text-anchor="middle" fill="#fff" font-size="8.2" font-weight="800">SNC1</text>
        <text x="426" y="274" text-anchor="middle" fill="#fff" font-size="8.2" font-weight="800">SNC2</text>
        <text x="426" y="251" text-anchor="middle" fill="#3b0764" font-size="8.0" font-weight="900">SNLP(M0)</text>

        <!-- End Phase: Capacitor Array Region ONLY in Cell area (x=38..474, y=128..240) -->
        <rect x="38" y="128" width="436" height="112" rx="4" fill="rgba(236,72,153,0.16)" stroke="rgba(244,114,182,0.55)" stroke-width="1.2"/>
        <rect x="38" y="128" width="436" height="18" rx="3" fill="#10b981" opacity="0.45"/>
        <rect x="38" y="128" width="436" height="6" rx="2" fill="url(#polyGrad)"/>

        <!-- 3-Tier SiN Supporter Mesh -->
        <rect x="38" y="156" width="436" height="6" fill="url(#nitGrad)" opacity="0.92"/>
        <rect x="38" y="186" width="436" height="6" fill="url(#nitGrad)" opacity="0.92"/>
        <rect x="38" y="216" width="436" height="6" fill="url(#nitGrad)" opacity="0.92"/>

        <!-- SN Pillars + Diel(ZAZ) Wrap -->
        <rect x="110" y="146" width="56" height="94" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
        <rect x="116" y="150" width="44" height="90" rx="2" fill="url(#snGrad)"/>
        <text x="138" y="198" text-anchor="middle" fill="#022c22" font-size="11" font-weight="900">SN</text>

        <rect x="253" y="146" width="56" height="94" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5" opacity="0.55"/>
        <rect x="259" y="150" width="44" height="90" rx="2" fill="url(#snGrad)" opacity="0.55"/>

        <rect x="398" y="146" width="56" height="94" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
        <rect x="404" y="150" width="44" height="90" rx="2" fill="url(#snGrad)"/>
        <text x="426" y="198" text-anchor="middle" fill="#022c22" font-size="11" font-weight="900">SN</text>

        <!-- End Phase: MLM (MC/MLC rising from BOTH PL roof AND 10층 Peri M0 up to M1 -> M2!) -->
        <rect x="130" y="92" width="14" height="36" fill="#cbd5e1"/>
        <rect x="418" y="92" width="14" height="36" fill="#cbd5e1"/>
        <!-- Deep Peri MC/MLC plug rising straight from 10층 M0 (y=238) up to M1 (y=92)! -->
        <rect x="510" y="92" width="14" height="146" fill="#cbd5e1" stroke="#38bdf8" stroke-width="0.8"/>

        <!-- M1 (MLM internal wiring Cu) -->
        <rect x="64" y="72" width="480" height="20" rx="3" fill="url(#metalCu)"/>
        <text x="293" y="86" text-anchor="middle" fill="#fff" font-size="9" font-weight="800">16층 M1 (MLM 내부 다층 금속배선 · Cu)</text>

        <!-- V1 + M2 (MLM external power bus Cu) -->
        <rect x="196" y="55" width="18" height="17" fill="#fb923c"/>
        <rect x="386" y="55" width="18" height="17" fill="#fb923c"/>
        <rect x="44" y="38" width="504" height="18" rx="3" fill="url(#metalCu)"/>
        <text x="293" y="50" text-anchor="middle" fill="#fff" font-size="9.2" font-weight="800">17층 M2 (MLM 외부 공급 전원 배선 · Cu)</text>
      </g>

      {"".join(leader_xml)}

      <!-- Dedicated Bottom Legend Strip -->
      <rect x="24" y="524" width="1132" height="48" rx="8" fill="rgba(15,23,42,0.90)" stroke="rgba(56,189,248,0.34)" stroke-width="1"/>
      <text x="40" y="543" fill="#f8fafc" font-size="11" font-weight="800">🔥 SK하이닉스 실제 공정 순서 반영: ISO → BG → BLC → GBL → SNC → M0(페리 S/D·BL·SN 연결) → SN → MLM</text>
      <text x="40" y="562" fill="#94a3b8" font-size="10.1" font-weight="600">우측 페리(Peri) 영역 M0 배선을 60층 커패시터(SN) 시공 전에 먼저 완성해 두고, 마지막 MLM에서 깊은 콘택(MC)으로 뽑아 올립니다.</text>
      <rect x="688" y="531" width="13" height="13" rx="3" fill="#22d3ee" filter="url(#glowCyan)"/>
      <text x="707" y="542" fill="#67e8f9" font-size="10.6" font-weight="800">💎 NIT (SiN)</text>
      <text x="786" y="542" fill="#e2e8f0" font-size="10.0">ISO · BG/GBL Cap · NAN · Fence/Spacer · ESL · Supporter</text>
      <rect x="688" y="551" width="13" height="13" rx="3" fill="#f472b6" filter="url(#glowMag)"/>
      <text x="707" y="562" fill="#f9a8d4" font-size="10.6" font-weight="800">🟣 POLY</text>
      <text x="786" y="562" fill="#e2e8f0" font-size="10.0">BG Low-GIDL Poly · BLC Poly/SiP · SNC1 Poly/SiP · PL SiGe/Poly</text>
    """
    return _wrap_svg(1180, 582, body)


def render_full_dram_cutaway_html() -> str:
    """Render the full-stack SK Hynix DRAM vertical cutaway card for the Process Flow tab."""
    img = _svg_to_img_html(
        build_full_dram_cutaway_svg(),
        "SK하이닉스 DRAM 전체 수직 단면 구조도 (셀+페리 M0 실제 위치 및 화살표 상세 해설)",
        max_w="100%",
    )
    return _compact(f"""
    <div class="glass-card" style="padding:16px 20px; margin:12px 0 16px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:11px;">
        <div style="font-size:1.14rem; font-weight:800; color:#1c1917;">📐 SK하이닉스 DRAM 전체 17층 수직 단면도 (셀 + 페리 M0 실제 층위 &amp; 화살표 해설)</div>
        <div style="font-size:0.88rem; color:#57534e; font-weight:600;">💎 청록 = NIT (SiN) · 🟣 자홍 = POLY (Poly·SiP·SiGe) · 우클릭 → 새 탭에서 크게 보기 가능</div>
      </div>
      {img}
    </div>
    """)


def build_step_diagram_svg(step_no: int) -> str:
    """Return a color-coded progressive cutaway SVG (460×270) for SK Hynix's 8 core steps + Step 9 HBM."""
    if step_no == 1:
        body = """
          <text x="16" y="22" fill="#38bdf8" font-size="10.5" font-weight="800">STEP 1 [Front] · ISO (Isolation · 셀 액티브 영역 생성)</text>
          <rect x="20" y="185" width="420" height="58" rx="3" fill="#334155"/>
          <text x="230" y="220" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="700">P-type Si Substrate</text>
          <rect x="20" y="112" width="66" height="75" fill="#0369a1" opacity="0.72"/>
          <rect x="190" y="112" width="80" height="75" fill="#0369a1" opacity="0.72"/>
          <rect x="374" y="112" width="66" height="75" fill="#0369a1" opacity="0.72"/>
          <path d="M 86 112 L 86 186 L 22 186" fill="none" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <path d="M 190 112 L 190 186 L 270 186 L 270 112" fill="none" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <path d="M 374 112 L 374 186 L 438 186" fill="none" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <rect x="88" y="112" width="100" height="74" rx="2" fill="#2563eb"/>
          <rect x="272" y="112" width="100" height="74" rx="2" fill="#2563eb"/>
          <rect x="88" y="100" width="100" height="12" fill="url(#nitGrad)"/>
          <rect x="272" y="100" width="100" height="12" fill="url(#nitGrad)"/>
          <text x="138" y="152" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="800">Cell Active</text>
          <text x="322" y="152" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="800">Cell Active</text>
          <text x="230" y="146" text-anchor="middle" fill="#e0f2fe" font-size="10.5" font-weight="800">ISO</text>
          <text x="230" y="160" text-anchor="middle" fill="#bae6fd" font-size="8.5">(SiO₂)</text>
          <text x="138" y="109" text-anchor="middle" fill="#083344" font-size="8" font-weight="800">Hard-mask SiN</text>
          <text x="230" y="258" text-anchor="middle" fill="#67e8f9" font-size="9.3" font-weight="700">💎 실리콘(Si)을 식각해 알약 모양 셀 액티브 생성 (SiN Liner + Hard-mask)</text>
          <!-- Mini inset matching Newsroom ISO SEM white diagonal capsules -->
          <rect x="304" y="32" width="138" height="60" rx="6" fill="#334155" stroke="#818cf8" stroke-width="1.3"/>
          <text x="373" y="45" text-anchor="middle" fill="#e2e8f0" font-size="8.0" font-weight="800">뉴스룸 ISO SEM 패턴</text>
          <rect x="320" y="54" width="24" height="8" rx="4" fill="#f8fafc" transform="rotate(-18 332 58)"/>
          <rect x="358" y="54" width="24" height="8" rx="4" fill="#f8fafc" transform="rotate(-18 370 58)"/>
          <rect x="396" y="54" width="24" height="8" rx="4" fill="#f8fafc" transform="rotate(-18 408 58)"/>
          <rect x="336" y="72" width="24" height="8" rx="4" fill="#f8fafc" transform="rotate(-18 348 76)"/>
          <rect x="374" y="72" width="24" height="8" rx="4" fill="#f8fafc" transform="rotate(-18 386 76)"/>
        """
    elif step_no == 2:
        body = """
          <text x="16" y="22" fill="#fbbf24" font-size="10.5" font-weight="800">STEP 2 [Front] · BG (Buried Gate · Word Line &amp; 채널 구현)</text>
          <rect x="20" y="192" width="420" height="50" fill="#334155"/>
          <text x="230" y="222" text-anchor="middle" fill="#cbd5e1" font-size="10.5" font-weight="700">P-type Si Sub</text>
          <rect x="44" y="152" width="372" height="42" fill="#1d4ed8"/>
          <rect x="44" y="96" width="84" height="58" fill="#3b82f6"/>
          <rect x="192" y="96" width="76" height="58" fill="#3b82f6"/>
          <rect x="332" y="96" width="84" height="58" fill="#3b82f6"/>
          <text x="86" y="128" text-anchor="middle" fill="#e0f2fe" font-size="9.5" font-weight="800">S/D (n+)</text>
          <text x="230" y="128" text-anchor="middle" fill="#e0f2fe" font-size="9.5" font-weight="800">S/D (중앙)</text>
          <text x="374" y="128" text-anchor="middle" fill="#e0f2fe" font-size="9.5" font-weight="800">S/D (n+)</text>
          <path d="M 106 146 Q 160 198 214 146" fill="none" stroke="#fde047" stroke-width="2.2" stroke-dasharray="4,2"/>
          <text x="160" y="185" text-anchor="middle" fill="#fef08a" font-size="8.2" font-weight="800">전자 이동 채널</text>
          <rect x="128" y="96" width="64" height="72" fill="#fef08a" opacity="0.62"/>
          <rect x="136" y="138" width="48" height="26" fill="url(#metalW)"/>
          <rect x="136" y="120" width="48" height="18" fill="url(#polyGrad)"/>
          <rect x="131" y="96" width="58" height="24" fill="url(#nitGrad)"/>
          <text x="160" y="154" text-anchor="middle" fill="#1c1917" font-size="8" font-weight="800">W / Mo</text>
          <text x="160" y="132" text-anchor="middle" fill="#fff" font-size="7.5" font-weight="800">Poly</text>
          <text x="160" y="111" text-anchor="middle" fill="#083344" font-size="7.8" font-weight="800">SiN Cap</text>
          <rect x="268" y="96" width="64" height="72" fill="#fef08a" opacity="0.62"/>
          <rect x="276" y="138" width="48" height="26" fill="url(#metalW)"/>
          <rect x="276" y="120" width="48" height="18" fill="url(#polyGrad)"/>
          <rect x="271" y="96" width="58" height="24" fill="url(#nitGrad)"/>
          <text x="300" y="154" text-anchor="middle" fill="#1c1917" font-size="8" font-weight="800">W / Mo</text>
          <text x="300" y="132" text-anchor="middle" fill="#fff" font-size="7.5" font-weight="800">Poly</text>
          <text x="300" y="111" text-anchor="middle" fill="#083344" font-size="7.8" font-weight="800">SiN Cap</text>
          <line x1="20" y1="96" x2="440" y2="96" stroke="#38bdf8" stroke-width="1.2" stroke-dasharray="5,3"/>
          <text x="230" y="84" text-anchor="middle" fill="#7dd3fc" font-size="8.8" font-weight="700">워드라인(Word Line) 완전 매립 마감</text>
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="9" font-weight="700">
            <tspan fill="#f9a8d4">🟣 Low-GIDL Poly</tspan>  ·  <tspan fill="#67e8f9">💎 Flush SiN Cap</tspan>
          </text>
        """
    elif step_no == 3:
        body = """
          <text x="16" y="22" fill="#fb7185" font-size="10.5" font-weight="800">STEP 3 [Front] · BLC (Bit Line Contact · 액티브–BL 연결점)</text>
          <rect x="20" y="204" width="420" height="38" fill="#334155"/>
          <rect x="44" y="158" width="372" height="46" fill="#1d4ed8"/>
          <rect x="188" y="158" width="84" height="24" fill="#38bdf8"/>
          <rect x="118" y="158" width="54" height="30" fill="#d97706" opacity="0.68"/>
          <rect x="288" y="158" width="54" height="30" fill="#d97706" opacity="0.68"/>
          <text x="145" y="177" text-anchor="middle" fill="#fef3c7" font-size="8.2" font-weight="800">BG</text>
          <text x="315" y="177" text-anchor="middle" fill="#fef3c7" font-size="8.2" font-weight="800">BG</text>
          <text x="230" y="174" text-anchor="middle" fill="#082f49" font-size="8.5" font-weight="900">Cell Active 중앙</text>
          <rect x="44" y="86" width="150" height="72" fill="rgba(148,163,184,0.14)" stroke="rgba(148,163,184,0.28)"/>
          <rect x="266" y="86" width="150" height="72" fill="rgba(148,163,184,0.14)" stroke="rgba(148,163,184,0.28)"/>
          <!-- Dedicated BLC plug + Sidewall SiN Liner -->
          <rect x="198" y="98" width="64" height="60" fill="url(#polyGrad)" filter="url(#glowMag)"/>
          <rect x="198" y="86" width="64" height="12" fill="#fda4af"/>
          <line x1="195" y1="86" x2="195" y2="158" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <line x1="265" y1="86" x2="265" y2="158" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <text x="230" y="132" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">BLC</text>
          <text x="230" y="64" text-anchor="middle" fill="#fda4af" font-size="9.2" font-weight="800">Front Etch 마지막 단계: 비트라인 올라타기 전 연결점 단독 형성</text>
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="8.9" font-weight="700">
            <tspan fill="#f9a8d4">🟣 BLC 도핑 Poly/SiP</tspan>  ·  <tspan fill="#67e8f9">💎 BLC 측벽 SiN Liner (Not Open / Bridge 방어)</tspan>
          </text>
        """
    elif step_no == 4:
        body = """
          <text x="16" y="22" fill="#f87171" font-size="10.5" font-weight="800">STEP 4 [Middle] · GBL (Peri Gate + Cell Bit Line 동시 형성)</text>
          <rect x="20" y="206" width="420" height="36" fill="#334155"/>
          <rect x="30" y="174" width="240" height="32" fill="#1d4ed8"/>
          <rect x="296" y="174" width="134" height="32" fill="#1e40af"/>
          <text x="150" y="194" text-anchor="middle" fill="#bfdbfe" font-size="8.8" font-weight="800">◀ 셀(Cell) 영역 (BLC 위 직결)</text>
          <text x="363" y="194" text-anchor="middle" fill="#fde68a" font-size="8.8" font-weight="800">페리(Peri) 영역 ▶</text>
          <line x1="283" y1="44" x2="283" y2="238" stroke="rgba(250,204,21,0.32)" stroke-dasharray="4,3"/>
          <!-- Cell Bit Line + NAN Air-Gap -->
          <rect x="130" y="142" width="40" height="32" fill="#be185d" opacity="0.6"/>
          <rect x="82" y="64" width="28" height="78" rx="4" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="2.5" filter="url(#glowCyan)"/>
          <rect x="190" y="64" width="28" height="78" rx="4" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="2.5" filter="url(#glowCyan)"/>
          <rect x="114" y="102" width="72" height="40" rx="2" fill="#ef4444"/>
          <rect x="114" y="64" width="72" height="38" rx="2" fill="url(#nitGrad)"/>
          <text x="150" y="126" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="900">Cell BL</text>
          <text x="150" y="87" text-anchor="middle" fill="#083344" font-size="8.5" font-weight="900">SAC SiN</text>
          <!-- Peri Gate formed simultaneously! -->
          <rect x="322" y="168" width="82" height="6" fill="#fef08a"/>
          <rect x="326" y="106" width="74" height="62" rx="2" fill="#ef4444"/>
          <rect x="326" y="68" width="74" height="38" rx="2" fill="url(#nitGrad)"/>
          <text x="363" y="142" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="900">Peri Gate</text>
          <text x="363" y="91" text-anchor="middle" fill="#083344" font-size="8.5" font-weight="900">SiN Cap</text>
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="8.8" font-weight="700">셀 비트라인과 페리(주변부 회로) 게이트를 한 번에 형성해 공정·단차 최적화</text>
        """
    elif step_no == 5:
        body = """
          <text x="16" y="22" fill="#c084fc" font-size="10.5" font-weight="800">STEP 5 [Middle] · SNC (Storage Node Contact · SNC1 → SNC2)</text>
          <rect x="20" y="206" width="420" height="36" fill="#1d4ed8"/>
          <text x="230" y="228" text-anchor="middle" fill="#bfdbfe" font-size="9.5" font-weight="700">셀 액티브 영역 양끝 (스토리지 노드 연결 자리)</text>
          <rect x="196" y="136" width="68" height="44" fill="#ef4444" opacity="0.65"/>
          <rect x="196" y="94" width="68" height="42" fill="url(#nitGrad)" opacity="0.75"/>
          <text x="230" y="162" text-anchor="middle" fill="#fff" font-size="9" font-weight="800">GBL</text>
          <rect x="102" y="142" width="58" height="64" fill="url(#polyGrad)"/>
          <rect x="98" y="133" width="66" height="9" fill="#fde047"/>
          <rect x="102" y="80" width="58" height="53" fill="#a855f7"/>
          <line x1="99" y1="80" x2="99" y2="133" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <line x1="163" y1="80" x2="163" y2="133" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <text x="131" y="178" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">SNC1</text>
          <text x="131" y="111" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">SNC2</text>
          <rect x="300" y="142" width="58" height="64" fill="url(#polyGrad)"/>
          <rect x="296" y="133" width="66" height="9" fill="#fde047"/>
          <rect x="300" y="80" width="58" height="53" fill="#a855f7"/>
          <line x1="297" y1="80" x2="297" y2="133" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <line x1="361" y1="80" x2="361" y2="133" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <text x="329" y="178" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">SNC1</text>
          <text x="329" y="111" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">SNC2</text>
          <rect x="174" y="48" width="112" height="24" rx="4" fill="url(#nitGrad)"/>
          <text x="230" y="64" text-anchor="middle" fill="#083344" font-size="8.6" font-weight="900">💎 Fence &amp; Spacer SiN</text>
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="8.8" font-weight="700">
            <tspan fill="#f9a8d4">🟣 하부 SNC1 Poly/SiP</tspan> + <tspan fill="#fde047">TiSi₂ 오믹</tspan> + <tspan fill="#67e8f9">💎 상부 SNC2 Fence/Spacer SiN</tspan>
          </text>
        """
    elif step_no == 6:
        body = """
          <text x="16" y="22" fill="#fde047" font-size="10.5" font-weight="800">STEP 6 [Middle] · M0 (Metal 0 · 페리 S/D·BL &amp; 셀 SN 연결점)</text>
          <rect x="20" y="206" width="234" height="36" fill="#1d4ed8" opacity="0.6"/>
          <rect x="270" y="206" width="170" height="36" fill="#1e40af" opacity="0.8"/>
          <text x="137" y="228" text-anchor="middle" fill="#bfdbfe" font-size="8.8" font-weight="800">◀ 셀(Cell): SN 연결점(SNLP)</text>
          <text x="355" y="228" text-anchor="middle" fill="#fde68a" font-size="8.8" font-weight="800">페리(Peri): S/D·BL M0 ▶</text>
          <line x1="262" y1="42" x2="262" y2="240" stroke="rgba(250,204,21,0.35)" stroke-dasharray="4,3"/>
          <!-- Top SN ESL SiN waterproof floor -->
          <rect x="20" y="58" width="420" height="14" rx="2" fill="url(#nitGrad)" filter="url(#glowCyan)"/>
          <text x="230" y="50" text-anchor="middle" fill="#67e8f9" font-size="8.8" font-weight="800">💎 SN ESL SiN 덮개 — 바로 다음 STEP 7(60층 SN) 올라갈 준비 완료!</text>
          <!-- Cell SNLP pads -->
          <rect x="56" y="114" width="44" height="92" fill="#7e22ce" opacity="0.55"/>
          <rect x="172" y="114" width="44" height="92" fill="#7e22ce" opacity="0.55"/>
          <polygon points="38,74 118,74 106,114 50,114" fill="#e9d5ff" stroke="#fff" stroke-width="1.2"/>
          <polygon points="154,74 234,74 222,114 166,114" fill="#e9d5ff" stroke="#fff" stroke-width="1.2"/>
          <rect x="114" y="74" width="42" height="40" fill="url(#nitGrad)"/>
          <text x="78" y="98" text-anchor="middle" fill="#3b0764" font-size="9" font-weight="900">SN 연결점</text>
          <text x="194" y="98" text-anchor="middle" fill="#3b0764" font-size="9" font-weight="900">SNLP</text>
          <!-- Peri S/D contact + BL contact + M0 Tungsten bars -->
          <rect x="300" y="108" width="22" height="98" fill="#cbd5e1"/>
          <rect x="392" y="108" width="22" height="98" fill="#cbd5e1"/>
          <rect x="278" y="74" width="154" height="34" rx="4" fill="#fde047" stroke="#fff" stroke-width="1.4"/>
          <text x="355" y="95" text-anchor="middle" fill="#1c1917" font-size="10" font-weight="900">M0 (페리 S/D · BL 배선)</text>
          <text x="230" y="258" text-anchor="middle" fill="#fef08a" font-size="8.8" font-weight="700">★뉴스룸 핵심: 커패시터(SN) 시공 전에 페리 S/D·BL 연결 M0를 먼저 형성!</text>
        """
    elif step_no == 7:
        body = """
          <text x="16" y="22" fill="#34d399" font-size="10.5" font-weight="800">STEP 7 [End] · SN (Storage Node · 셀 캐퍼시티 완성)</text>
          <rect x="66" y="216" width="66" height="18" rx="3" fill="#d8b4fe"/>
          <rect x="197" y="216" width="66" height="18" rx="3" fill="#d8b4fe"/>
          <rect x="328" y="216" width="66" height="18" rx="3" fill="#d8b4fe"/>
          <text x="230" y="229" text-anchor="middle" fill="#3b0764" font-size="8.2" font-weight="800">M0 셀 SN 연결점 (SNLP)</text>
          <rect x="28" y="48" width="404" height="168" rx="4" fill="rgba(236,72,153,0.18)" stroke="rgba(244,114,182,0.55)"/>
          <rect x="28" y="48" width="404" height="20" rx="3" fill="#10b981" opacity="0.48"/>
          <rect x="28" y="42" width="404" height="9" rx="2" fill="url(#polyGrad)"/>
          <text x="230" y="61" text-anchor="middle" fill="#fff" font-size="9.2" font-weight="800">PL (상부전극 · TiN + 퍼니스 SiGe/Poly Gap-fill)</text>
          <rect x="28" y="92" width="404" height="8" fill="url(#nitGrad)"/>
          <rect x="28" y="138" width="404" height="8" fill="url(#nitGrad)"/>
          <rect x="28" y="182" width="404" height="8" fill="url(#nitGrad)"/>
          <rect x="75" y="68" width="48" height="148" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
          <rect x="81" y="72" width="36" height="144" rx="2" fill="url(#snGrad)"/>
          <rect x="206" y="68" width="48" height="148" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
          <rect x="212" y="72" width="36" height="144" rx="2" fill="url(#snGrad)"/>
          <rect x="337" y="68" width="48" height="148" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
          <rect x="343" y="72" width="36" height="144" rx="2" fill="url(#snGrad)"/>
          <text x="99" y="124" text-anchor="middle" fill="#022c22" font-size="10" font-weight="900">SN</text>
          <text x="230" y="124" text-anchor="middle" fill="#022c22" font-size="10" font-weight="900">SN</text>
          <text x="361" y="124" text-anchor="middle" fill="#022c22" font-size="10" font-weight="900">SN</text>
          <text x="296" y="87" text-anchor="middle" fill="#67e8f9" font-size="7.6" font-weight="800">3단 Supporter SiN</text>
          <text x="164" y="169" text-anchor="middle" fill="#a5f3fc" font-size="7.8" font-weight="700">유전체(ZAZ)</text>
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="8.8" font-weight="700">
            <tspan fill="#67e8f9">💎 3단 Supporter</tspan> · <tspan fill="#f9a8d4">🟣 PL SiGe/Poly</tspan> · Not Open / Bridge 마진 정밀 제어
          </text>
        """
    elif step_no == 8:
        body = """
          <text x="16" y="22" fill="#fb923c" font-size="10.5" font-weight="800">STEP 8 [End] · MLM (Multi Layer Metal · 외부 전원 &amp; 내부 배선)</text>
          <!-- Left PL Roof + Right lower STEP 6 M0 pad! -->
          <rect x="24" y="178" width="256" height="58" rx="3" fill="#065f46" opacity="0.7"/>
          <rect x="24" y="174" width="256" height="6" fill="url(#polyGrad)"/>
          <text x="152" y="210" text-anchor="middle" fill="#ecfdf5" font-size="9.2" font-weight="800">셀 커패시터 상부 (PL)</text>
          <rect x="298" y="212" width="138" height="24" rx="3" fill="#fde047"/>
          <text x="367" y="228" text-anchor="middle" fill="#1c1917" font-size="8.8" font-weight="900">하부 페리 M0 배선</text>
          <!-- MC / MLC vertical contacts rising from PL and from lower M0 -->
          <rect x="96" y="132" width="22" height="42" fill="#cbd5e1"/>
          <rect x="210" y="132" width="22" height="42" fill="#cbd5e1"/>
          <rect x="356" y="132" width="22" height="80" fill="#cbd5e1" stroke="#38bdf8" stroke-width="1"/>
          <text x="318" y="174" fill="#cbd5e1" font-size="8.2" font-weight="800">MC/MLC →</text>
          <!-- M1 internal wiring -->
          <rect x="44" y="106" width="372" height="26" rx="3" fill="url(#metalCu)"/>
          <text x="230" y="123" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">M1 (MLM 내부 다층 배선 · Cu)</text>
          <!-- V1 + M2 external power supply -->
          <rect x="142" y="80" width="24" height="26" fill="#fb923c"/>
          <rect x="304" y="80" width="24" height="26" fill="#fb923c"/>
          <rect x="32" y="48" width="396" height="32" rx="4" fill="url(#metalCu)"/>
          <text x="230" y="68" text-anchor="middle" fill="#fff" font-size="10.2" font-weight="800">M2+ (MLM 외부 공급 전원 배선 · Cu)</text>
          <rect x="32" y="36" width="396" height="9" rx="2" fill="url(#nitGrad)"/>
          <text x="230" y="258" text-anchor="middle" fill="#fdba74" font-size="8.9" font-weight="700">외부 공급 전원과 내부 다층 배선(Cu) + Passivation SiN으로 전공정 마무리</text>
        """
    else:
        dies = []
        for i in range(6):
            y = 170 - i * 22
            dies.append(
                f'<rect x="78" y="{y}" width="304" height="13" rx="2" fill="#2563eb" stroke="#60a5fa" stroke-width="0.8"/>'
                f'<text x="122" y="{y + 10}" fill="#dbeafe" font-size="7.5" font-weight="800">DRAM {i+1}단</text>'
            )
        tsvs = "".join(
            f'<rect x="{tx}" y="58" width="9" height="148" fill="url(#metalCu)" opacity="0.95"/>'
            for tx in (198, 226, 254, 282)
        )
        body = f"""
          <text x="16" y="22" fill="#2dd4bf" font-size="10.5" font-weight="800">STEP 9 [PKG] · HBM 적층 (TSV + SK하이닉스 MR-MUF)</text>
          <rect x="58" y="42" width="344" height="162" rx="8" fill="url(#mufGrad)" stroke="#fbbf24" stroke-width="1.3"/>
          <text x="378" y="56" text-anchor="end" fill="#fef08a" font-size="8.2" font-weight="800">MR-MUF 방열 액상 봉지재</text>
          <rect x="64" y="198" width="332" height="32" rx="4" fill="#0f766e" stroke="#2dd4bf" stroke-width="1.3"/>
          <text x="230" y="218" text-anchor="middle" fill="#ccfbf1" font-size="10" font-weight="800">Base Logic Die (HBM4 맞춤형 컨트롤러)</text>
          {"".join(dies)}
          {tsvs}
          <text x="328" y="138" fill="#fed7aa" font-size="8.8" font-weight="800">← TSV</text>
          <text x="328" y="150" fill="#fde68a" font-size="7.5" font-weight="700">(구리 관통)</text>
          <text x="230" y="258" text-anchor="middle" fill="#5eead4" font-size="9" font-weight="700">1024 / 2048-bit 초고속 데이터 통로 · 방열 · 휨(Warpage) 억제</text>
        """
    return _wrap_svg(460, 270, body)


def render_step_diagram_img_html(step_no: int) -> str:
    """Return a clean inline image block for a Process Flow step card."""
    svg = build_step_diagram_svg(step_no)
    return _svg_to_img_html(svg, f"SK하이닉스 DRAM Process Flow Step {step_no} 구조 단면도")


def build_6f2_tile_explainer_svg() -> str:
    """Return a 3-panel visual explainer SVG (900×252) teaching F, 1F², 6F² diagonal sharing, and 4F² VG."""
    p2_tiles = []
    for r in range(3):
        for c in range(2):
            tx = 336 + c * 38
            ty = 68 + r * 38
            p2_tiles.append(
                f'<rect x="{tx}" y="{ty}" width="36" height="36" rx="4" '
                f'fill="rgba(245,158,11,0.22)" stroke="#fbbf24" stroke-width="1.4"/>'
            )
    p3_tiles = []
    for r in range(2):
        for c in range(2):
            tx = 664 + c * 38
            ty = 86 + r * 38
            p3_tiles.append(
                f'<rect x="{tx}" y="{ty}" width="36" height="36" rx="4" '
                f'fill="rgba(168,85,247,0.24)" stroke="#c084fc" stroke-width="1.4"/>'
            )

    body = f"""
      <text x="20" y="23" fill="#38bdf8" font-size="11" font-weight="800" letter-spacing="0.8">비전공자 30초 그림 해설 · F 와 6F² · 4F² 가 대체 뭔가요? (바닥 타일 넓이 계산법)</text>

      <!-- PANEL 1 -->
      <rect x="20" y="36" width="262" height="204" rx="9" fill="rgba(2,6,23,0.55)" stroke="rgba(56,189,248,0.32)"/>
      <text x="34" y="57" fill="#7dd3fc" font-size="11" font-weight="800">① 1F = 공장에서 그리는 가장 가는 선 폭</text>
      <rect x="105" y="84" width="64" height="64" rx="6" fill="rgba(56,189,248,0.24)" stroke="#38bdf8" stroke-width="2.2"/>
      <text x="137" y="115" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="900">1F²</text>
      <text x="137" y="132" text-anchor="middle" fill="#bae6fd" font-size="9.2" font-weight="700">타일 1장</text>
      <line x1="105" y1="73" x2="169" y2="73" stroke="#38bdf8" stroke-width="1.4"/>
      <text x="137" y="69" text-anchor="middle" fill="#38bdf8" font-size="9.2" font-weight="800">가로 1F (~11nm)</text>
      <line x1="180" y1="84" x2="180" y2="148" stroke="#38bdf8" stroke-width="1.4"/>
      <text x="187" y="120" fill="#38bdf8" font-size="9.2" font-weight="800">세로 1F</text>
      <text x="151" y="175" text-anchor="middle" fill="#e2e8f0" font-size="9.6" font-weight="700">F = Feature Size (최소 선폭 1칸)</text>
      <text x="151" y="193" text-anchor="middle" fill="#94a3b8" font-size="9.0">1cnm 공정 기준 1F ≈ 약 11~12나노미터</text>
      <text x="151" y="210" text-anchor="middle" fill="#94a3b8" font-size="9.0">(머리카락 굵기의 약 8,000분의 1)</text>
      <text x="151" y="227" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="700">타일 1장 넓이 = 1F × 1F = 1F²</text>

      <!-- PANEL 2 -->
      <rect x="296" y="36" width="308" height="204" rx="9" fill="rgba(2,6,23,0.55)" stroke="rgba(251,191,36,0.38)"/>
      <text x="310" y="57" fill="#fcd34d" font-size="11" font-weight="800">② 6F² = 타일 6장 (가로 2F × 세로 3F)에 1셀!</text>
      {"".join(p2_tiles)}
      <g transform="rotate(-24 374 125)">
        <rect x="318" y="114" width="112" height="22" rx="11" fill="rgba(241,245,249,0.92)" stroke="#38bdf8" stroke-width="1.6"/>
        <circle cx="334" cy="125" r="5.5" fill="#a855f7" stroke="#0f172a" stroke-width="1"/>
        <circle cx="374" cy="125" r="6.0" fill="#fb7185" stroke="#0f172a" stroke-width="1"/>
        <circle cx="414" cy="125" r="5.5" fill="#a855f7" stroke="#0f172a" stroke-width="1"/>
      </g>
      <text x="433" y="84" fill="#fde68a" font-size="9.5" font-weight="800">가로 2칸 (2F)</text>
      <text x="433" y="101" fill="#fde68a" font-size="9.5" font-weight="800">× 세로 3칸 (3F)</text>
      <text x="433" y="119" fill="#ffffff" font-size="10.5" font-weight="900">= 타일 6장 (6F²)</text>
      <text x="433" y="142" fill="#fda4af" font-size="8.7" font-weight="700">● 중앙 BLC(비트라인) 1개를</text>
      <text x="433" y="156" fill="#c4b5fd" font-size="8.7" font-weight="700">● 양끝 SNC(스토리지노드) 2집 공유!</text>
      <text x="450" y="196" text-anchor="middle" fill="#fef3c7" font-size="9.1" font-weight="700">왜 알약 모양 액티브를 대각선으로 눕혔나요?</text>
      <text x="450" y="213" text-anchor="middle" fill="#cbd5e1" font-size="8.7">반듯하게 놓으면 타일 8장(8F²)이 필요한데,</text>
      <text x="450" y="228" text-anchor="middle" fill="#cbd5e1" font-size="8.7">대각선으로 눕혀 중앙 BLC를 공유하면 6장(6F²)으로 줄어듭니다!</text>

      <!-- PANEL 3 -->
      <rect x="618" y="36" width="262" height="204" rx="9" fill="rgba(2,6,23,0.55)" stroke="rgba(192,132,252,0.38)"/>
      <text x="632" y="57" fill="#e9d5ff" font-size="11" font-weight="800">③ 차세대 4F² VG = 타일 4장 (2F × 2F)</text>
      {"".join(p3_tiles)}
      <circle cx="702" cy="124" r="14" fill="#7c3aed" stroke="#f5d0fe" stroke-width="2"/>
      <text x="702" y="128" text-anchor="middle" fill="#fff" font-size="8.5" font-weight="900">수직</text>
      <text x="754" y="106" fill="#e9d5ff" font-size="9.5" font-weight="800">2F × 2F</text>
      <text x="754" y="124" fill="#ffffff" font-size="10.5" font-weight="900">= 타일 4장!</text>
      <text x="754" y="144" fill="#86efac" font-size="8.8" font-weight="700">땅 33% 절약</text>
      <text x="749" y="196" text-anchor="middle" fill="#e9d5ff" font-size="9.1" font-weight="700">누워있던 액티브(Active)를 수직으로 세움!</text>
      <text x="749" y="214" text-anchor="middle" fill="#cbd5e1" font-size="8.8">SK하이닉스 4F² VG: 같은 웨이퍼에</text>
      <text x="749" y="228" text-anchor="middle" fill="#cbd5e1" font-size="8.8">셀을 약 1.5배 더 많이 짓는 차세대 기술</text>
    """
    return _wrap_svg(900, 252, body)


def render_6f2_tile_explainer_img_html() -> str:
    """Return inline base64 SVG image explaining F, 6F², and 4F² VG for complete beginners."""
    return _svg_to_img_html(
        build_6f2_tile_explainer_svg(),
        "비전공자를 위한 F, 6F², 4F² 바닥 타일 넓이 그림 설명",
        max_w="1560px",
    )
