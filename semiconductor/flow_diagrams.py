"""Color-coded SK Hynix 1cnm 6F² DRAM cross-section diagrams rendered as crisp base64 SVG images."""

from __future__ import annotations

import base64

DIAGRAM_REV = "d6_arrow_explained_cutaway"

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


def build_full_dram_cutaway_svg() -> str:
    """Return full-stack vertical cutaway SVG of SK Hynix 1cnm 6F² DRAM with side-by-side arrow explanations."""
    from xml.sax.saxutils import escape as _esc

    dy = 44  # vertical shift of left cross-section scene inside expanded 1180x584 blueprint
    callouts = [
        ("#fb923c", "17층 M2 · MLM 상부 메인 구리 송전선", "외부 전력과 초고속 데이터를 칩 끝까지 뿌리는 왕복 8차선 구리 도로", 540, 47 + dy),
        ("#f97316", "17층 M1 · 1차 구리 고속도로 & Passivation SiN", "로컬 신호를 모아 고속 전송하는 구리 배선 + 최상층 방수 질화막 코팅", 506, 75 + dy),
        ("#cbd5e1", "15~16층 M0 로컬 도로(W) & MLC 수직 전선 기둥", "물탱크 지붕과 지하 제어실에서 옥상으로 뽑아 올린 1차 텅스텐 배선", 508, 102 + dy),
        ("#f472b6", "14층 PL 공통 지붕 · 🟣 퍼니스 SiGe / Poly 매립", "60층 물탱크 사이 빈틈을 100% 메우고 절반 전압(VDD/2)을 거는 지붕", 548, 136 + dy),
        ("#22d3ee", "11층 Supporter · 💎 3단 퍼니스 질화막 철골 버팀망", "거푸집을 녹여 없애도 60층 물탱크가 도미노처럼 안 쓰러지게 지지", 548, 159 + dy),
        ("#34d399", "12~13층 SN (60층 물탱크 TiN) & Diel (ZAZ 방수막)", "0·1 전하를 담는 초고층 금속 물통과 전기가 안 새는 3중 나노 고무막", 470, 196 + dy),
        ("#22d3ee", "10층 SNLP 벌집 받침판 & 💎 LP Iso · SN ESL SiN", "물탱크 자리를 벌집으로 넓혀주는 금속 패드 + 60층 약품 방수 바닥판", 482, 246 + dy),
        ("#22d3ee", "08~09층 SNC2 고속 금속관 & 💎 Fence · Spacer SiN", "오믹 용접 링(TiSi₂) 위 저저항 금속관 + 앞뒤·옆집 차단 질화막 격벽", 462, 271 + dy),
        ("#f472b6", "07층 SNC1 1단 완충관 · 🟣 퍼니스 도핑 Poly / SiP", "실리콘 땅이 다쳐 물이 새지 않도록 아랫절반을 채운 폴리실리콘 쿠션", 458, 315 + dy),
        ("#22d3ee", "06층 GBL 메인 수도관 & 💎 SAC 헬멧 · NAN 공기벽", "데이터를 나르는 비트라인 + 식각 방탄헬멧 + 빈 공기 진공 단열벽", 338, 312 + dy),
        ("#f472b6", "05층 BLC 중앙 직결 파이프 · 🟣 Poly + 💎 SiN Liner", "두 집이 공유하는 밸브 중앙 입구와 수도관을 잇는 완충 연결 기둥", 313, 338 + dy),
        ("#fbbf24", "04층 BG 땅속 스위치(WL) · 🟣 Poly + 💎 SiN Cap", "실리콘 땅속에 파묻어 U자 물길로 누수를 막는 4층 매립 게이트 레버", 402, 364 + dy),
        ("#22d3ee", "01~03층 P-Si 기판 · 💎 ISO 방수벽 · ACT 밸브 몸통", "음전압 기초 암반 위에 방수벽을 치고 대각선(6F²)으로 깎은 밸브 섬", 548, 408 + dy),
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
            f'<text x="636" y="{y0 + 13.5:.1f}" fill="#ffffff" font-size="11.5" font-weight="900">{_esc(title)}</text>'
            f'<text x="636" y="{y0 + 27.5:.1f}" fill="#cbd5e1" font-size="10.2" font-weight="600">{_esc(desc)}</text>'
        )

    body = f"""
      <!-- Header -->
      <text x="24" y="24" fill="#38bdf8" font-size="13.2" font-weight="900" letter-spacing="0.6">SK HYNIX 1cnm 6F² DRAM · 전체 17층 수직 단면도 &amp; 화살표 쉬운 해설</text>
      <text x="1156" y="24" text-anchor="end" fill="#94a3b8" font-size="11" font-weight="700">좌측 단면 부위 ──▶ 우측 화살표 쉬운 풀이 (컬러 = 3D CAD 뷰어 동일)</text>

      <!-- Cross-section viewport frame -->
      <rect x="24" y="36" width="538" height="478" rx="9" fill="rgba(2,6,23,0.48)" stroke="rgba(148,163,184,0.22)" stroke-width="1.2"/>
      <text x="293" y="62" text-anchor="middle" fill="#7dd3fc" font-size="10.5" font-weight="800">지상 17층(옥상 구리배선) ⬆ 60층 물탱크(CAP) ⬆ 지하 01층(실리콘 암반)</text>

      <g transform="translate(0, {dy})">
        <!-- P-Si Substrate -->
        <rect x="34" y="396" width="518" height="24" rx="2" fill="#334155"/>
        <text x="293" y="412" text-anchor="middle" fill="#cbd5e1" font-size="10.2" font-weight="700">01층 · P-type Si 기판 (V_BB 음전압 인가)</text>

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
        <text x="293" y="391" text-anchor="middle" fill="#bfdbfe" font-size="8.6" font-weight="700">03층 ACT · U자 물길 (Saddle-Fin 밸브 몸통)</text>

        <!-- 2 Recessed Buried Gate (BG) Trenches -->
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
      </g>

      {"".join(leader_xml)}

      <!-- Dedicated Bottom Legend Strip (cleanly below y=514, ZERO overlap with callouts!) -->
      <rect x="24" y="524" width="1132" height="48" rx="8" fill="rgba(15,23,42,0.90)" stroke="rgba(56,189,248,0.34)" stroke-width="1"/>
      <text x="40" y="543" fill="#f8fafc" font-size="11" font-weight="800">🔥 KE 퍼니스 (LP-CVD / Batch ALD) 하이라이트 색상 범례</text>
      <text x="40" y="562" fill="#94a3b8" font-size="10.2" font-weight="600">전하 이동 경로: GBL(수도관) ↔ BLC ↔ ACT(BG 스위치) ↔ SNC1·SNC2·SNLP ↔ SN·Diel·PL(60층 물탱크)</text>
      <rect x="590" y="531" width="13" height="13" rx="3" fill="#22d3ee" filter="url(#glowCyan)"/>
      <text x="609" y="542" fill="#67e8f9" font-size="10.8" font-weight="800">💎 NIT (SiN)</text>
      <text x="692" y="542" fill="#e2e8f0" font-size="10.2">ISO Liner · BG/GBL Cap · NAN 공기벽 · SNC2 Fence/Spacer · LP ESL · 3단 Supporter</text>
      <rect x="590" y="551" width="13" height="13" rx="3" fill="#f472b6" filter="url(#glowMag)"/>
      <text x="609" y="562" fill="#f9a8d4" font-size="10.8" font-weight="800">🟣 POLY</text>
      <text x="692" y="562" fill="#e2e8f0" font-size="10.2">BG Low-GIDL Poly · BLC 도핑 Poly/SiP · SNC1 도핑 Poly/SiP · PL 저온 SiGe/Poly</text>
    """
    return _wrap_svg(1180, 582, body)


def render_full_dram_cutaway_html() -> str:
    """Render the full-stack SK Hynix DRAM vertical cutaway card for the Process Flow tab."""
    img = _svg_to_img_html(
        build_full_dram_cutaway_svg(),
        "SK하이닉스 1cnm 6F² DRAM 전체 수직 단면 구조도 (화살표 상세 해설)",
        max_w="100%",
    )
    return _compact(f"""
    <div class="glass-card" style="padding:16px 20px; margin:12px 0 16px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:11px;">
        <div style="font-size:1.14rem; font-weight:800; color:#1c1917;">📐 SK하이닉스 1cnm 6F² DRAM 전체 17층 수직 단면도 (부위별 화살표 해설)</div>
        <div style="font-size:0.88rem; color:#57534e; font-weight:600;">💎 청록 = NIT (SiN) · 🟣 자홍 = POLY (Poly·SiP·SiGe) · 우클릭 → 새 탭에서 원본 크게 보기 가능</div>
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


def build_6f2_tile_explainer_svg() -> str:
    """Return a 3-panel visual explainer SVG (900×255) teaching F, 1F², 6F² diagonal sharing, and 4F² VG."""
    # Panel 2: 2x3 = 6 tiles grid (each tile 36x36) at x=336, y=68
    p2_tiles = []
    for r in range(3):
        for c in range(2):
            tx = 336 + c * 38
            ty = 68 + r * 38
            p2_tiles.append(
                f'<rect x="{tx}" y="{ty}" width="36" height="36" rx="4" '
                f'fill="rgba(245,158,11,0.22)" stroke="#fbbf24" stroke-width="1.4"/>'
            )
    # Panel 3: 2x2 = 4 tiles grid (each tile 36x36) at x=664, y=86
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

      <!-- PANEL 1: What is 1F and 1F²? -->
      <rect x="20" y="36" width="262" height="204" rx="9" fill="rgba(2,6,23,0.55)" stroke="rgba(56,189,248,0.32)"/>
      <text x="34" y="57" fill="#7dd3fc" font-size="11" font-weight="800">① 1F = 공장에서 그리는 가장 가는 선 폭</text>
      <!-- Single 1F x 1F tile -->
      <rect x="105" y="84" width="64" height="64" rx="6" fill="rgba(56,189,248,0.24)" stroke="#38bdf8" stroke-width="2.2"/>
      <text x="137" y="115" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="900">1F²</text>
      <text x="137" y="132" text-anchor="middle" fill="#bae6fd" font-size="9.2" font-weight="700">타일 1장</text>
      <!-- Dimension arrows -->
      <line x1="105" y1="73" x2="169" y2="73" stroke="#38bdf8" stroke-width="1.4"/>
      <text x="137" y="69" text-anchor="middle" fill="#38bdf8" font-size="9.2" font-weight="800">가로 1F (~11nm)</text>
      <line x1="180" y1="84" x2="180" y2="148" stroke="#38bdf8" stroke-width="1.4"/>
      <text x="187" y="120" fill="#38bdf8" font-size="9.2" font-weight="800">세로 1F</text>
      <text x="151" y="175" text-anchor="middle" fill="#e2e8f0" font-size="9.6" font-weight="700">F = Feature Size (최소 선폭 1칸)</text>
      <text x="151" y="193" text-anchor="middle" fill="#94a3b8" font-size="9.0">1cnm 공정 기준 1F ≈ 약 11~12나노미터</text>
      <text x="151" y="210" text-anchor="middle" fill="#94a3b8" font-size="9.0">(머리카락 굵기의 약 8,000분의 1)</text>
      <text x="151" y="227" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="700">타일 1장 넓이 = 1F × 1F = 1F²</text>

      <!-- PANEL 2: What is 6F²? -->
      <rect x="296" y="36" width="308" height="204" rx="9" fill="rgba(2,6,23,0.55)" stroke="rgba(251,191,36,0.38)"/>
      <text x="310" y="57" fill="#fcd34d" font-size="11" font-weight="800">② 6F² = 타일 6장 (가로 2F × 세로 3F)에 1셀!</text>
      {"".join(p2_tiles)}
      <!-- Diagonal ACT island sharing center BLC -->
      <g transform="rotate(-24 374 125)">
        <rect x="318" y="114" width="112" height="22" rx="9" fill="rgba(37,99,235,0.88)" stroke="#93c5fd" stroke-width="1.5"/>
        <circle cx="334" cy="125" r="5.5" fill="#a855f7" stroke="#fff" stroke-width="1"/>
        <circle cx="374" cy="125" r="6.0" fill="#fb7185" stroke="#fff" stroke-width="1"/>
        <circle cx="414" cy="125" r="5.5" fill="#a855f7" stroke="#fff" stroke-width="1"/>
      </g>
      <text x="433" y="84" fill="#fde68a" font-size="9.5" font-weight="800">가로 2칸 (2F)</text>
      <text x="433" y="101" fill="#fde68a" font-size="9.5" font-weight="800">× 세로 3칸 (3F)</text>
      <text x="433" y="119" fill="#ffffff" font-size="10.5" font-weight="900">= 타일 6장 (6F²)</text>
      <text x="433" y="142" fill="#fda4af" font-size="8.7" font-weight="700">● 중앙 BLC(수도관) 1개를</text>
      <text x="433" y="156" fill="#c4b5fd" font-size="8.7" font-weight="700">● 양끝 SNC(물탱크) 2집이 공유!</text>
      <text x="450" y="196" text-anchor="middle" fill="#fef3c7" font-size="9.1" font-weight="700">왜 대각선으로 비스듬히 눕혔나요?</text>
      <text x="450" y="213" text-anchor="middle" fill="#cbd5e1" font-size="8.7">반듯하게 놓으면 타일 8장(8F²)이 필요한데,</text>
      <text x="450" y="228" text-anchor="middle" fill="#cbd5e1" font-size="8.7">대각선으로 눕혀 중앙 현관(BLC)을 공유하면 6장(6F²)으로 줄어듭니다!</text>

      <!-- PANEL 3: Next-Gen 4F² VG -->
      <rect x="618" y="36" width="262" height="204" rx="9" fill="rgba(2,6,23,0.55)" stroke="rgba(192,132,252,0.38)"/>
      <text x="632" y="57" fill="#e9d5ff" font-size="11" font-weight="800">③ 차세대 4F² VG = 타일 4장 (2F × 2F)</text>
      {"".join(p3_tiles)}
      <!-- Upright vertical pillar in center of 2x2 -->
      <circle cx="702" cy="124" r="14" fill="#7c3aed" stroke="#f5d0fe" stroke-width="2"/>
      <text x="702" y="128" text-anchor="middle" fill="#fff" font-size="8.5" font-weight="900">수직</text>
      <text x="754" y="106" fill="#e9d5ff" font-size="9.5" font-weight="800">2F × 2F</text>
      <text x="754" y="124" fill="#ffffff" font-size="10.5" font-weight="900">= 타일 4장!</text>
      <text x="754" y="144" fill="#86efac" font-size="8.8" font-weight="700">땅 33% 절약</text>
      <text x="749" y="196" text-anchor="middle" fill="#e9d5ff" font-size="9.1" font-weight="700">누워있던 밸브(ACT)를 전봇대처럼 세움!</text>
      <text x="749" y="214" text-anchor="middle" fill="#cbd5e1" font-size="8.8">SK하이닉스 4F² VG: 같은 웨이퍼에</text>
      <text x="749" y="228" text-anchor="middle" fill="#cbd5e1" font-size="8.8">집(셀)을 약 1.5배 더 많이 짓는 기술</text>
    """
    return _wrap_svg(900, 252, body)


def render_6f2_tile_explainer_img_html() -> str:
    """Return inline base64 SVG image explaining F, 6F², and 4F² VG for complete beginners."""
    return _svg_to_img_html(
        build_6f2_tile_explainer_svg(),
        "비전공자를 위한 F, 6F², 4F² 바닥 타일 넓이 그림 설명",
        max_w="1560px",
    )
