"""Color-coded SK Hynix 1cnm 6F² DRAM cross-section diagrams rendered as crisp base64 SVG images."""

from __future__ import annotations

import base64

DIAGRAM_REV = "d3_fix_legend_overlap"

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


def _svg_to_img_html(svg: str, alt: str) -> str:
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{alt}" '
        f'style="width:100%; height:auto; display:block; border-radius:10px; '
        f'border:1px solid rgba(56,189,248,0.28); box-shadow:0 8px 22px rgba(2,6,23,0.18);"/>'
    )


def _wrap_svg(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="{_FONT}">'
        f'{_BG_DEFS}'
        f'<rect width="{width}" height="{height}" fill="url(#cadBg)"/>'
        f'<rect width="{width}" height="{height}" fill="url(#cadGrid)"/>'
        f'{body}'
        f'</svg>'
    )


def build_full_dram_cutaway_svg() -> str:
    """Return full-stack vertical cutaway SVG of SK Hynix 1cnm 6F² DRAM (BG · GBL · SNC1/2 · SN · PL · MLM)."""
    callouts = [
        (48,  "#fb923c", "M2 (MLM 상부 구리 전원선)", 540, 47),
        (77,  "#f97316", "M1 (MLM 1차 구리 배선)", 506, 75),
        (106, "#cbd5e1", "M0 (로컬 W) · MLC (M0C)", 508, 102),
        (135, "#f472b6", "PL (Plate) · SiGe/Poly Gap-fill", 548, 136),
        (164, "#22d3ee", "Supporter · 3단 SiN 지지망", 548, 159),
        (196, "#34d399", "SN (TiN) · Diel (ZAZ) 고종횡비", 470, 196),
        (228, "#22d3ee", "SNLP · LP Iso / SN ESL SiN", 482, 246),
        (258, "#22d3ee", "SNC2 · Fence / Spacer SiN", 462, 271),
        (288, "#f472b6", "SNC1 · In-situ Doped Poly/SiP", 458, 315),
        (318, "#22d3ee", "GBL · SAC Cap · NAN Seal SiN", 338, 312),
        (348, "#f472b6", "BLC · Poly/SiP + SiN Liner", 313, 338),
        (378, "#fbbf24", "BG (매립 WL) · Dual-WF · SiN Cap", 402, 364),
        (408, "#22d3ee", "ISO (SiN Liner) · ACT · P-Si Sub", 548, 408),
    ]
    leader_xml = []
    for ly, col, txt, sx, sy in callouts:
        leader_xml.append(
            f'<polyline points="{sx},{sy} 584,{sy} 600,{ly} 612,{ly}" fill="none" stroke="{col}" stroke-width="1.2" stroke-opacity="0.82"/>'
            f'<circle cx="{sx}" cy="{sy}" r="3" fill="{col}"/>'
            f'<rect x="615" y="{ly - 10}" width="10" height="10" rx="2.5" fill="{col}"/>'
            f'<text x="631" y="{ly - 1}" fill="#e2e8f0" font-size="11.3" font-weight="700">{txt}</text>'
        )

    body = f"""
      <!-- Header -->
      <text x="24" y="24" fill="#38bdf8" font-size="11" font-weight="800" letter-spacing="1.1">SK HYNIX 1cnm 6F² DRAM · VERTICAL CROSS-SECTION</text>
      <text x="896" y="24" text-anchor="end" fill="#94a3b8" font-size="10.5" font-weight="600">컬러 매칭 = 3D CAD 뷰어 동일</text>

      <!-- Cross-section viewport frame -->
      <rect x="24" y="34" width="538" height="394" rx="8" fill="rgba(2,6,23,0.45)" stroke="rgba(148,163,184,0.18)" stroke-width="1"/>

      <!-- P-Si Substrate -->
      <rect x="34" y="396" width="518" height="24" rx="2" fill="#334155"/>
      <text x="293" y="412" text-anchor="middle" fill="#cbd5e1" font-size="10.2" font-weight="700">P-type Si Substrate (V_BB 음전압 인가)</text>

      <!-- ISO Oxide Trenches (left / right outer) -->
      <rect x="34" y="348" width="66" height="48" fill="#0369a1" opacity="0.65"/>
      <rect x="486" y="348" width="66" height="48" fill="#0369a1" opacity="0.65"/>
      <!-- Glowing ISO SiN Liner -->
      <path d="M 98 348 L 98 395 L 36 395" fill="none" stroke="#22d3ee" stroke-width="3.2" filter="url(#glowCyan)"/>
      <path d="M 488 348 L 488 395 L 550 395" fill="none" stroke="#22d3ee" stroke-width="3.2" filter="url(#glowCyan)"/>

      <!-- Continuous Saddle-Fin ACT p-Body + 3 upper n+ segments -->
      <rect x="100" y="366" width="386" height="30" fill="#1d4ed8"/>
      <rect x="100" y="348" width="84" height="22" fill="#3b82f6"/>
      <rect x="232" y="348" width="122" height="22" fill="#3b82f6"/>
      <rect x="402" y="348" width="84" height="22" fill="#3b82f6"/>
      <text x="142" y="362" text-anchor="middle" fill="#e0f2fe" font-size="9" font-weight="800">n+</text>
      <text x="293" y="362" text-anchor="middle" fill="#e0f2fe" font-size="9" font-weight="800">n+ (BLC)</text>
      <text x="444" y="362" text-anchor="middle" fill="#e0f2fe" font-size="9" font-weight="800">n+</text>
      <text x="293" y="391" text-anchor="middle" fill="#bfdbfe" font-size="8.6" font-weight="700">ACT · Saddle-Fin U-Channel (p-Body)</text>

      <!-- 2 Recessed Buried Gate (BG) Trenches (bottom y=378 cleanly above p-Body label y=391) -->
      <!-- Left BG -->
      <rect x="184" y="348" width="48" height="30" fill="#fef08a" opacity="0.55"/>
      <rect x="190" y="361" width="36" height="13" fill="url(#metalW)"/>
      <rect x="190" y="354" width="36" height="7" fill="url(#polyGrad)"/>
      <rect x="186" y="347" width="44" height="7" fill="url(#nitGrad)"/>
      <text x="208" y="371" text-anchor="middle" fill="#1c1917" font-size="7.5" font-weight="800">BG</text>
      <!-- Right BG -->
      <rect x="354" y="348" width="48" height="30" fill="#fef08a" opacity="0.55"/>
      <rect x="360" y="361" width="36" height="13" fill="url(#metalW)"/>
      <rect x="360" y="354" width="36" height="7" fill="url(#polyGrad)"/>
      <rect x="356" y="347" width="44" height="7" fill="url(#nitGrad)"/>
      <text x="378" y="371" text-anchor="middle" fill="#1c1917" font-size="7.5" font-weight="800">BG</text>

      <!-- BLC (Center Bit Line Contact + Sidewall SiN Liner) -->
      <rect x="275" y="324" width="36" height="25" fill="url(#polyGrad)"/>
      <line x1="274" y1="324" x2="274" y2="349" stroke="#22d3ee" stroke-width="2.6" filter="url(#glowCyan)"/>
      <line x1="312" y1="324" x2="312" y2="349" stroke="#22d3ee" stroke-width="2.6" filter="url(#glowCyan)"/>
      <rect x="275" y="322" width="36" height="4" fill="#f5d0fe"/>

      <!-- GBL (BL) + NAN(SiN-Air-SiN) + Air-Gap Sealing SiN + SiN SAC Cap -->
      <rect x="249" y="294" width="16" height="36" rx="3" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="2.2" filter="url(#glowCyan)"/>
      <rect x="321" y="294" width="16" height="36" rx="3" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="2.2" filter="url(#glowCyan)"/>
      <rect x="267" y="308" width="52" height="18" rx="2" fill="#ef4444"/>
      <rect x="267" y="294" width="52" height="14" rx="2" fill="url(#nitGrad)"/>
      <text x="293" y="321" text-anchor="middle" fill="#fff" font-size="9" font-weight="800">GBL</text>
      <text x="293" y="304" text-anchor="middle" fill="#083344" font-size="7.5" font-weight="800">SiN Cap</text>

      <!-- SNLP Isolation & SN ESL SiN layer across y=240..256 -->
      <rect x="38" y="240" width="510" height="16" fill="url(#nitGrad)" opacity="0.58"/>

      <!-- Left & Right Split Contacts: SNC1 -> TiSi2 -> SNC2 (+ Spacer/Fence SiN) -> SNLP(LP) -->
      <!-- Left -->
      <rect x="128" y="290" width="32" height="58" fill="url(#polyGrad)"/>
      <rect x="126" y="286" width="36" height="5" fill="#f5d0fe"/>
      <rect x="128" y="256" width="32" height="30" fill="#a855f7"/>
      <line x1="126" y1="256" x2="126" y2="286" stroke="#22d3ee" stroke-width="3.0" filter="url(#glowCyan)"/>
      <line x1="162" y1="256" x2="162" y2="286" stroke="#22d3ee" stroke-width="3.0" filter="url(#glowCyan)"/>
      <polygon points="108,240 180,240 172,256 116,256" fill="#d8b4fe"/>
      <text x="144" y="322" text-anchor="middle" fill="#fff" font-size="8.2" font-weight="800">SNC1</text>
      <text x="144" y="274" text-anchor="middle" fill="#fff" font-size="8.2" font-weight="800">SNC2</text>
      <text x="144" y="251" text-anchor="middle" fill="#3b0764" font-size="8.2" font-weight="800">SNLP</text>
      <!-- Right -->
      <rect x="426" y="290" width="32" height="58" fill="url(#polyGrad)"/>
      <rect x="424" y="286" width="36" height="5" fill="#f5d0fe"/>
      <rect x="426" y="256" width="32" height="30" fill="#a855f7"/>
      <line x1="424" y1="256" x2="424" y2="286" stroke="#22d3ee" stroke-width="3.0" filter="url(#glowCyan)"/>
      <line x1="460" y1="256" x2="460" y2="286" stroke="#22d3ee" stroke-width="3.0" filter="url(#glowCyan)"/>
      <polygon points="406,240 478,240 470,256 414,256" fill="#d8b4fe"/>
      <text x="442" y="322" text-anchor="middle" fill="#fff" font-size="8.2" font-weight="800">SNC1</text>
      <text x="442" y="274" text-anchor="middle" fill="#fff" font-size="8.2" font-weight="800">SNC2</text>
      <text x="442" y="251" text-anchor="middle" fill="#3b0764" font-size="8.2" font-weight="800">SNLP</text>

      <!-- Capacitor Array Region (PL SiGe/Poly fill background) -->
      <rect x="38" y="128" width="510" height="112" rx="4" fill="rgba(236,72,153,0.16)" stroke="rgba(244,114,182,0.55)" stroke-width="1.2"/>
      <!-- Top PL(Plate) Roof -->
      <rect x="38" y="128" width="510" height="18" rx="3" fill="#10b981" opacity="0.45"/>
      <rect x="38" y="128" width="510" height="6" rx="2" fill="url(#polyGrad)"/>

      <!-- 3-Tier SiN Supporter Mesh -->
      <rect x="38" y="156" width="510" height="6" fill="url(#nitGrad)" opacity="0.92"/>
      <rect x="38" y="186" width="510" height="6" fill="url(#nitGrad)" opacity="0.92"/>
      <rect x="38" y="216" width="510" height="6" fill="url(#nitGrad)" opacity="0.92"/>

      <!-- Twin High-AR SN Pillars + Diel(ZAZ) Wrap -->
      <!-- Left SN -->
      <rect x="116" y="146" width="56" height="94" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
      <rect x="122" y="150" width="44" height="90" rx="2" fill="url(#snGrad)"/>
      <text x="144" y="198" text-anchor="middle" fill="#022c22" font-size="11" font-weight="900">SN</text>
      <!-- Center Dummy/Neighbor SN -->
      <rect x="265" y="146" width="56" height="94" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5" opacity="0.55"/>
      <rect x="271" y="150" width="44" height="90" rx="2" fill="url(#snGrad)" opacity="0.55"/>
      <!-- Right SN -->
      <rect x="414" y="146" width="56" height="94" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
      <rect x="420" y="150" width="44" height="90" rx="2" fill="url(#snGrad)"/>
      <text x="442" y="198" text-anchor="middle" fill="#022c22" font-size="11" font-weight="900">SN</text>

      <!-- MLC(M0C) + M0 + V0 + M1(MLM) + V1 + M2(MLM) -->
      <rect x="136" y="106" width="16" height="22" fill="#94a3b8"/>
      <rect x="434" y="106" width="16" height="22" fill="#94a3b8"/>
      <rect x="78" y="96" width="430" height="12" rx="2" fill="#cbd5e1"/>
      <text x="293" y="105" text-anchor="middle" fill="#0f172a" font-size="8.2" font-weight="800">M0 (W)</text>

      <rect x="190" y="80" width="14" height="17" fill="#f97316"/>
      <rect x="380" y="80" width="14" height="17" fill="#f97316"/>
      <rect x="82" y="68" width="424" height="14" rx="2" fill="url(#metalCu)"/>
      <text x="293" y="78" text-anchor="middle" fill="#fff" font-size="8.5" font-weight="800">M1 (MLM · Cu)</text>

      <rect x="284" y="54" width="18" height="15" fill="#fb923c"/>
      <rect x="48" y="39" width="492" height="16" rx="3" fill="url(#metalCu)"/>
      <text x="293" y="50" text-anchor="middle" fill="#fff" font-size="9" font-weight="800">M2 (MLM · Power Bus Cu)</text>

      {"".join(leader_xml)}

      <!-- Dedicated Bottom Legend Strip (cleanly below y=428, ZERO overlap with callouts!) -->
      <rect x="24" y="436" width="874" height="44" rx="8" fill="rgba(15,23,42,0.88)" stroke="rgba(56,189,248,0.34)" stroke-width="1"/>
      <text x="40" y="454" fill="#f8fafc" font-size="10.2" font-weight="800">🔥 Furnace (LP-CVD / Batch ALD) 하이라이트 범례</text>
      <text x="40" y="471" fill="#94a3b8" font-size="9.4" font-weight="600">전류 경로: GBL ↔ BLC ↔ ACT(BG) ↔ SNC1·SNC2·SNLP ↔ SN·Diel·PL</text>
      <rect x="456" y="443" width="12" height="12" rx="3" fill="#22d3ee" filter="url(#glowCyan)"/>
      <text x="474" y="453" fill="#67e8f9" font-size="10.0" font-weight="800">NIT (SiN)</text>
      <text x="530" y="453" fill="#e2e8f0" font-size="9.3">ISO · BG/BL Cap · NAN · SNC2 Fence/Spacer · LP ESL · Supporter</text>
      <rect x="456" y="461" width="12" height="12" rx="3" fill="#f472b6" filter="url(#glowMag)"/>
      <text x="474" y="471" fill="#f9a8d4" font-size="10.0" font-weight="800">POLY</text>
      <text x="530" y="471" fill="#e2e8f0" font-size="9.3">BG Low-GIDL Poly · BLC Poly/SiP · SNC1 Poly/SiP · PL SiGe/Poly</text>
    """
    return _wrap_svg(920, 492, body)


def render_full_dram_cutaway_html() -> str:
    """Render the full-stack SK Hynix DRAM vertical cutaway card for the Process Flow tab."""
    img = _svg_to_img_html(
        build_full_dram_cutaway_svg(),
        "SK하이닉스 1cnm 6F² DRAM 전체 수직 단면 구조도",
    )
    return _compact(f"""
    <div class="glass-card" style="padding:14px 16px; margin:10px 0 14px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:9px;">
        <div style="font-size:0.94rem; font-weight:800; color:#1c1917;">📐 SK하이닉스 1cnm 6F² DRAM 전체 수직 단면 구조도 (컬러 하이라이트)</div>
        <div style="font-size:0.72rem; color:#57534e; font-weight:600;">💎 청록 = NIT (SiN) · 🟣 자홍 = POLY (Poly·SiP·SiGe) · 우클릭 → 이미지 저장/새 탭 확대 가능</div>
      </div>
      {img}
    </div>
    """)


def build_step_diagram_svg(step_no: int) -> str:
    """Return a color-coded progressive cutaway SVG (460×270) for the given Process Flow step (1..7)."""
    if step_no == 1:
        body = """
          <text x="16" y="22" fill="#38bdf8" font-size="10.5" font-weight="800">STEP 1 · ISO &amp; 6F² ACT (소자분리 + 대각선 섬)</text>
          <!-- Cross section -->
          <rect x="20" y="185" width="420" height="58" rx="3" fill="#334155"/>
          <text x="230" y="220" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="700">P-type Si Substrate</text>
          <!-- ISO trenches -->
          <rect x="20" y="112" width="66" height="75" fill="#0369a1" opacity="0.72"/>
          <rect x="190" y="112" width="80" height="75" fill="#0369a1" opacity="0.72"/>
          <rect x="374" y="112" width="66" height="75" fill="#0369a1" opacity="0.72"/>
          <!-- Glowing SiN Liner -->
          <path d="M 86 112 L 86 186 L 22 186" fill="none" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <path d="M 190 112 L 190 186 L 270 186 L 270 112" fill="none" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <path d="M 374 112 L 374 186 L 438 186" fill="none" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <!-- ACT Islands -->
          <rect x="88" y="112" width="100" height="74" rx="2" fill="#2563eb"/>
          <rect x="272" y="112" width="100" height="74" rx="2" fill="#2563eb"/>
          <!-- Pad SiN top strip -->
          <rect x="88" y="100" width="100" height="12" fill="url(#nitGrad)"/>
          <rect x="272" y="100" width="100" height="12" fill="url(#nitGrad)"/>
          <text x="138" y="152" text-anchor="middle" fill="#fff" font-size="11" font-weight="800">ACT</text>
          <text x="322" y="152" text-anchor="middle" fill="#fff" font-size="11" font-weight="800">ACT</text>
          <text x="230" y="146" text-anchor="middle" fill="#e0f2fe" font-size="10.5" font-weight="800">ISO</text>
          <text x="230" y="160" text-anchor="middle" fill="#bae6fd" font-size="8.5">(SiO₂)</text>
          <text x="138" y="109" text-anchor="middle" fill="#083344" font-size="8" font-weight="800">Pad SiN</text>
          <text x="230" y="258" text-anchor="middle" fill="#67e8f9" font-size="9.5" font-weight="700">💎 Cyan = Furnace LP-CVD SiN Liner &amp; Pad SiN</text>
          <!-- Mini inset: 6F² top-down diagonal layout -->
          <rect x="306" y="34" width="136" height="58" rx="6" fill="rgba(15,23,42,0.9)" stroke="rgba(56,189,248,0.45)"/>
          <text x="374" y="47" text-anchor="middle" fill="#7dd3fc" font-size="8.2" font-weight="800">평면 6F² (SPT 대각선)</text>
          <rect x="322" y="57" width="46" height="9" rx="3" fill="#3b82f6" transform="rotate(-16 345 61)"/>
          <rect x="374" y="57" width="46" height="9" rx="3" fill="#3b82f6" transform="rotate(-16 397 61)"/>
          <rect x="322" y="74" width="46" height="9" rx="3" fill="#3b82f6" transform="rotate(-16 345 78)"/>
          <rect x="374" y="74" width="46" height="9" rx="3" fill="#3b82f6" transform="rotate(-16 397 78)"/>
        """
    elif step_no == 2:
        body = """
          <text x="16" y="22" fill="#fbbf24" font-size="10.5" font-weight="800">STEP 2 · BG (1cnm Dual-WF 매립 게이트 · WL)</text>
          <rect x="20" y="192" width="420" height="50" fill="#334155"/>
          <text x="230" y="222" text-anchor="middle" fill="#cbd5e1" font-size="10.5" font-weight="700">P-type Si Sub</text>
          <!-- Saddle-Fin U-body -->
          <rect x="44" y="152" width="372" height="42" fill="#1d4ed8"/>
          <rect x="44" y="96" width="84" height="58" fill="#3b82f6"/>
          <rect x="192" y="96" width="76" height="58" fill="#3b82f6"/>
          <rect x="332" y="96" width="84" height="58" fill="#3b82f6"/>
          <text x="86" y="128" text-anchor="middle" fill="#e0f2fe" font-size="10" font-weight="800">n+ Drain</text>
          <text x="230" y="128" text-anchor="middle" fill="#e0f2fe" font-size="10" font-weight="800">n+ Source</text>
          <text x="374" y="128" text-anchor="middle" fill="#e0f2fe" font-size="10" font-weight="800">n+ Drain</text>
          <!-- U-channel arrow -->
          <path d="M 106 146 Q 160 198 214 146" fill="none" stroke="#fde047" stroke-width="2.2" stroke-dasharray="4,2"/>
          <text x="160" y="185" text-anchor="middle" fill="#fef08a" font-size="8.2" font-weight="800">U자 채널</text>
          <!-- Left BG 4 layers -->
          <rect x="128" y="96" width="64" height="72" fill="#fef08a" opacity="0.62"/>
          <rect x="136" y="138" width="48" height="26" fill="url(#metalW)"/>
          <rect x="136" y="120" width="48" height="18" fill="url(#polyGrad)"/>
          <rect x="131" y="96" width="58" height="24" fill="url(#nitGrad)"/>
          <text x="160" y="154" text-anchor="middle" fill="#1c1917" font-size="8" font-weight="800">W / Mo</text>
          <text x="160" y="132" text-anchor="middle" fill="#fff" font-size="7.5" font-weight="800">Poly</text>
          <text x="160" y="111" text-anchor="middle" fill="#083344" font-size="7.8" font-weight="800">SiN Cap</text>
          <!-- Right BG 4 layers -->
          <rect x="268" y="96" width="64" height="72" fill="#fef08a" opacity="0.62"/>
          <rect x="276" y="138" width="48" height="26" fill="url(#metalW)"/>
          <rect x="276" y="120" width="48" height="18" fill="url(#polyGrad)"/>
          <rect x="271" y="96" width="58" height="24" fill="url(#nitGrad)"/>
          <text x="300" y="154" text-anchor="middle" fill="#1c1917" font-size="8" font-weight="800">W / Mo</text>
          <text x="300" y="132" text-anchor="middle" fill="#fff" font-size="7.5" font-weight="800">Poly</text>
          <text x="300" y="111" text-anchor="middle" fill="#083344" font-size="7.8" font-weight="800">SiN Cap</text>
          <!-- Flush Si surface line -->
          <line x1="20" y1="96" x2="440" y2="96" stroke="#38bdf8" stroke-width="1.2" stroke-dasharray="5,3"/>
          <text x="230" y="88" text-anchor="middle" fill="#7dd3fc" font-size="8.8" font-weight="700">Si Active 표면 (Flush CMP 마감 · 완전 매립)</text>
          <!-- Furnace legend -->
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="9" font-weight="700">
            <tspan fill="#f9a8d4">🟣 Low-GIDL Poly (누수 완화)</tspan>  ·  <tspan fill="#67e8f9">💎 Flush SiN Cap (Seam-Free)</tspan>
          </text>
        """
    elif step_no == 3:
        body = """
          <text x="16" y="22" fill="#f87171" font-size="10.5" font-weight="800">STEP 3 · BLC &amp; GBL (비트라인 콘택 · Air-Gap)</text>
          <!-- Lower substrate / ACT / buried BG -->
          <rect x="20" y="206" width="420" height="36" fill="#334155"/>
          <rect x="44" y="180" width="372" height="26" fill="#1d4ed8"/>
          <rect x="190" y="164" width="80" height="22" fill="#3b82f6"/>
          <rect x="130" y="164" width="48" height="22" fill="#d97706" opacity="0.72"/>
          <rect x="282" y="164" width="48" height="22" fill="#d97706" opacity="0.72"/>
          <text x="154" y="179" text-anchor="middle" fill="#fef3c7" font-size="8" font-weight="800">BG</text>
          <text x="306" y="179" text-anchor="middle" fill="#fef3c7" font-size="8" font-weight="800">BG</text>
          <text x="230" y="198" text-anchor="middle" fill="#bfdbfe" font-size="9" font-weight="700">ACT (중앙 BLC 접점)</text>
          <!-- BLC split plug + Sidewall SiN Liner -->
          <rect x="206" y="128" width="48" height="36" fill="url(#polyGrad)"/>
          <line x1="204" y1="128" x2="204" y2="164" stroke="#22d3ee" stroke-width="3.2" filter="url(#glowCyan)"/>
          <line x1="256" y1="128" x2="256" y2="164" stroke="#22d3ee" stroke-width="3.2" filter="url(#glowCyan)"/>
          <rect x="204" y="122" width="52" height="6" fill="#f5d0fe"/>
          <text x="230" y="150" text-anchor="middle" fill="#fff" font-size="9" font-weight="800">BLC</text>
          <text x="266" y="148" fill="#67e8f9" font-size="8.2" font-weight="700">← SiN Liner + Poly</text>
          <!-- GBL stack + NAN(SiN-Air-SiN) + Air-Gap Sealing SiN -->
          <rect x="148" y="60" width="34" height="66" rx="4" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="2.6" filter="url(#glowCyan)"/>
          <rect x="278" y="60" width="34" height="66" rx="4" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="2.6" filter="url(#glowCyan)"/>
          <rect x="146" y="56" width="38" height="7" rx="2" fill="url(#nitGrad)"/>
          <rect x="276" y="56" width="38" height="7" rx="2" fill="url(#nitGrad)"/>
          <text x="165" y="94" text-anchor="middle" fill="#67e8f9" font-size="7.5" font-weight="800">NAN</text>
          <text x="165" y="104" text-anchor="middle" fill="#67e8f9" font-size="7.5" font-weight="800">Air</text>
          <text x="295" y="94" text-anchor="middle" fill="#67e8f9" font-size="7.5" font-weight="800">NAN</text>
          <text x="295" y="104" text-anchor="middle" fill="#67e8f9" font-size="7.5" font-weight="800">Air</text>
          <rect x="184" y="92" width="92" height="30" rx="2" fill="#ef4444"/>
          <rect x="184" y="58" width="92" height="34" rx="2" fill="url(#nitGrad)"/>
          <text x="230" y="111" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="800">GBL (W / Mo)</text>
          <text x="230" y="79" text-anchor="middle" fill="#083344" font-size="9.5" font-weight="800">SiN Cap (SAC)</text>
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="8.8" font-weight="700">
            <tspan fill="#f9a8d4">🟣 BLC Poly/SiP</tspan> · <tspan fill="#67e8f9">💎 BLC Liner + BL Cap + NAN Sealing SiN</tspan>
          </text>
        """
    elif step_no == 4:
        body = """
          <text x="16" y="22" fill="#c084fc" font-size="10.5" font-weight="800">STEP 4 · SNC1 → SNC2 &amp; SNLP (2단 분할 콘택)</text>
          <rect x="20" y="206" width="420" height="36" fill="#1d4ed8"/>
          <text x="230" y="228" text-anchor="middle" fill="#bfdbfe" font-size="9.5" font-weight="700">ACT (Saddle-Fin Active · n+ 접합)</text>
          <!-- Center GBL & side GBLs -->
          <rect x="196" y="148" width="68" height="32" fill="#ef4444"/>
          <rect x="196" y="116" width="68" height="32" fill="url(#nitGrad)"/>
          <text x="230" y="168" text-anchor="middle" fill="#fff" font-size="9" font-weight="800">GBL</text>
          <text x="230" y="135" text-anchor="middle" fill="#083344" font-size="8" font-weight="800">SiN Cap</text>
          <rect x="20" y="148" width="48" height="32" fill="#ef4444" opacity="0.78"/>
          <rect x="20" y="116" width="48" height="32" fill="url(#nitGrad)" opacity="0.82"/>
          <rect x="392" y="148" width="48" height="32" fill="#ef4444" opacity="0.78"/>
          <rect x="392" y="116" width="48" height="32" fill="url(#nitGrad)" opacity="0.82"/>
          <!-- LP Isolation & SN ESL SiN filling recess trenches between SNLP pads -->
          <rect x="20" y="48" width="420" height="40" rx="3" fill="url(#nitGrad)" opacity="0.45"/>
          <rect x="174" y="54" width="112" height="38" rx="3" fill="url(#nitGrad)" filter="url(#glowCyan)"/>
          <text x="230" y="72" text-anchor="middle" fill="#083344" font-size="8.2" font-weight="900">LP Iso &amp; ESL SiN</text>
          <!-- Left Split Contact + SNC2 Sidewall/Fence SiN -->
          <rect x="102" y="138" width="58" height="68" fill="url(#polyGrad)"/>
          <rect x="98" y="130" width="66" height="8" fill="#f5d0fe"/>
          <rect x="102" y="84" width="58" height="46" fill="#a855f7"/>
          <line x1="99" y1="84" x2="99" y2="132" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <line x1="163" y1="84" x2="163" y2="132" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <polygon points="74,56 182,56 170,84 88,84" fill="#d8b4fe"/>
          <text x="131" y="176" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">SNC1</text>
          <text x="131" y="111" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">SNC2</text>
          <text x="131" y="74" text-anchor="middle" fill="#3b0764" font-size="9.5" font-weight="800">SNLP (LP)</text>
          <!-- Right Split Contact + SNC2 Sidewall/Fence SiN -->
          <rect x="300" y="138" width="58" height="68" fill="url(#polyGrad)"/>
          <rect x="296" y="130" width="66" height="8" fill="#f5d0fe"/>
          <rect x="300" y="84" width="58" height="46" fill="#a855f7"/>
          <line x1="297" y1="84" x2="297" y2="132" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <line x1="361" y1="84" x2="361" y2="132" stroke="#22d3ee" stroke-width="4" filter="url(#glowCyan)"/>
          <polygon points="278,56 386,56 372,84 288,84" fill="#d8b4fe"/>
          <text x="329" y="176" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">SNC1</text>
          <text x="329" y="111" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">SNC2</text>
          <text x="329" y="74" text-anchor="middle" fill="#3b0764" font-size="9.5" font-weight="800">SNLP (LP)</text>
          <!-- SNC2 Fence / Spacer SiN callout -->
          <text x="230" y="106" text-anchor="middle" fill="#67e8f9" font-size="7.8" font-weight="800">SNC2 Fence·Spacer SiN</text>
          <line x1="165" y1="108" x2="174" y2="104" stroke="#22d3ee" stroke-width="1.2"/>
          <line x1="295" y1="108" x2="286" y2="104" stroke="#22d3ee" stroke-width="1.2"/>
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="8.7" font-weight="700">
            <tspan fill="#f9a8d4">🟣 SNC1 Poly/SiP</tspan> · <tspan fill="#67e8f9">💎 SNC2 Fence/Spacer SiN + SNLP Iso/ESL SiN</tspan>
          </text>
        """
    elif step_no == 5:
        body = """
          <text x="16" y="22" fill="#34d399" font-size="10.5" font-weight="800">STEP 5 · SN · 3단 Supporter · Diel · PL (AR &gt; 60:1)</text>
          <!-- SNLP base -->
          <rect x="66" y="216" width="66" height="18" rx="3" fill="#d8b4fe"/>
          <rect x="197" y="216" width="66" height="18" rx="3" fill="#d8b4fe"/>
          <rect x="328" y="216" width="66" height="18" rx="3" fill="#d8b4fe"/>
          <text x="99" y="229" text-anchor="middle" fill="#3b0764" font-size="8.2" font-weight="800">SNLP</text>
          <text x="230" y="229" text-anchor="middle" fill="#3b0764" font-size="8.2" font-weight="800">SNLP</text>
          <text x="361" y="229" text-anchor="middle" fill="#3b0764" font-size="8.2" font-weight="800">SNLP</text>
          <!-- PL SiGe/Poly Gap-fill background -->
          <rect x="28" y="48" width="404" height="168" rx="4" fill="rgba(236,72,153,0.18)" stroke="rgba(244,114,182,0.55)"/>
          <rect x="28" y="48" width="404" height="20" rx="3" fill="#10b981" opacity="0.48"/>
          <rect x="28" y="42" width="404" height="9" rx="2" fill="url(#polyGrad)"/>
          <text x="230" y="61" text-anchor="middle" fill="#fff" font-size="9.2" font-weight="800">PL (Plate · TiN + Furnace SiGe/Poly Gap-fill)</text>
          <!-- 3-Tier SiN Supporter sheets -->
          <rect x="28" y="92" width="404" height="8" fill="url(#nitGrad)"/>
          <rect x="28" y="138" width="404" height="8" fill="url(#nitGrad)"/>
          <rect x="28" y="182" width="404" height="8" fill="url(#nitGrad)"/>
          <!-- 3 Tall SN pillars + ZAZ wrap -->
          <rect x="75" y="68" width="48" height="148" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
          <rect x="81" y="72" width="36" height="144" rx="2" fill="url(#snGrad)"/>
          <rect x="206" y="68" width="48" height="148" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
          <rect x="212" y="72" width="36" height="144" rx="2" fill="url(#snGrad)"/>
          <rect x="337" y="68" width="48" height="148" rx="4" fill="none" stroke="#22d3ee" stroke-width="3.5"/>
          <rect x="343" y="72" width="36" height="144" rx="2" fill="url(#snGrad)"/>
          <text x="99" y="124" text-anchor="middle" fill="#022c22" font-size="10" font-weight="900">SN</text>
          <text x="230" y="124" text-anchor="middle" fill="#022c22" font-size="10" font-weight="900">SN</text>
          <text x="361" y="124" text-anchor="middle" fill="#022c22" font-size="10" font-weight="900">SN</text>
          <!-- Supporter callout -->
          <text x="296" y="87" text-anchor="middle" fill="#67e8f9" font-size="7.6" font-weight="800">3단 SiN Supporter</text>
          <text x="164" y="169" text-anchor="middle" fill="#a5f3fc" font-size="7.8" font-weight="700">Diel(ZAZ)</text>
          <text x="230" y="258" text-anchor="middle" fill="#e2e8f0" font-size="9" font-weight="700">
            <tspan fill="#67e8f9">💎 3단 SiN Supporter (Leaning 방지)</tspan>  ·  <tspan fill="#f9a8d4">🟣 PL SiGe/Poly</tspan>
          </text>
        """
    elif step_no == 6:
        body = """
          <text x="16" y="22" fill="#fb923c" font-size="10.5" font-weight="800">STEP 6 · MLC (M0C) · M0 · MLM (M1 / M2 구리 배선)</text>
          <!-- PL Base -->
          <rect x="24" y="210" width="412" height="26" rx="3" fill="#10b981" opacity="0.58"/>
          <rect x="24" y="206" width="412" height="6" fill="url(#polyGrad)"/>
          <text x="230" y="227" text-anchor="middle" fill="#ecfdf5" font-size="9.5" font-weight="800">PL (Plate · 상부 공통전극) / Peri 회로</text>
          <!-- MLC plugs -->
          <rect x="86" y="172" width="22" height="34" fill="#94a3b8"/>
          <rect x="219" y="172" width="22" height="34" fill="#94a3b8"/>
          <rect x="352" y="172" width="22" height="34" fill="#94a3b8"/>
          <text x="148" y="193" fill="#cbd5e1" font-size="8.5" font-weight="700">MLC (M0C · W)</text>
          <!-- M0 -->
          <rect x="44" y="150" width="372" height="22" rx="3" fill="#cbd5e1"/>
          <text x="230" y="165" text-anchor="middle" fill="#0f172a" font-size="9.5" font-weight="800">M0 (로컬 W 배선)</text>
          <!-- V0 + M1 -->
          <rect x="132" y="124" width="20" height="26" fill="#f97316"/>
          <rect x="308" y="124" width="20" height="26" fill="#f97316"/>
          <rect x="58" y="102" width="344" height="22" rx="3" fill="url(#metalCu)"/>
          <text x="230" y="117" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="800">M1 (MLM · Dual Damascene Cu)</text>
          <!-- V1 + M2 -->
          <rect x="216" y="76" width="28" height="26" fill="#fb923c"/>
          <rect x="34" y="46" width="392" height="30" rx="4" fill="url(#metalCu)"/>
          <text x="230" y="65" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="800">M2 (MLM · 상부 구리 전원 버스)</text>
          <!-- Passivation -->
          <rect x="34" y="34" width="392" height="10" rx="2" fill="rgba(56,189,248,0.35)" stroke="#38bdf8" stroke-width="0.9"/>
          <text x="230" y="258" text-anchor="middle" fill="#fdba74" font-size="9" font-weight="700">저저항 Cu(구리) + TaN 확산 방지벽 → RC Delay · IR Drop 최소화</text>
        """
    else:
        # Step 7: HBM / TSV / MR-MUF 3D stack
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
          <text x="16" y="22" fill="#2dd4bf" font-size="10.5" font-weight="800">STEP 7 · HBM 적층 (TSV + SK하이닉스 MR-MUF)</text>
          <!-- Golden MR-MUF underfill encapsulation block -->
          <rect x="58" y="42" width="344" height="162" rx="8" fill="url(#mufGrad)" stroke="#fbbf24" stroke-width="1.3"/>
          <text x="378" y="56" text-anchor="end" fill="#fef08a" font-size="8.2" font-weight="800">MR-MUF 방열 액상 봉지재</text>
          <!-- Base Logic Die -->
          <rect x="64" y="198" width="332" height="32" rx="4" fill="#0f766e" stroke="#2dd4bf" stroke-width="1.3"/>
          <text x="230" y="218" text-anchor="middle" fill="#ccfbf1" font-size="10" font-weight="800">Base Logic Die (HBM4 맞춤형 파운드리 로직)</text>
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
