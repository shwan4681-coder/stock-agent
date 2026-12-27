"""17 progressive unbundled cross-section SVGs (01층 SUB -> 17층 MLM & HBM) for non-major visual DRAM learning."""

from __future__ import annotations

import base64

FLOOR_DIAG_REV = "f1_17_unbundled_floor_svgs"

_FONT = "-apple-system, BlinkMacSystemFont, 'Pretendard', 'Segoe UI', 'Apple SD Gothic Neo', sans-serif"

_DEFS = """
  <defs>
    <linearGradient id="fBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1220"/>
      <stop offset="100%" stop-color="#13203b"/>
    </linearGradient>
    <pattern id="fGrid" width="22" height="22" patternUnits="userSpaceOnUse">
      <path d="M 22 0 L 0 0 0 22" fill="none" stroke="rgba(148,163,184,0.08)" stroke-width="0.8"/>
    </pattern>
    <filter id="gCyan" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="gMag" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="nitG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#67e8f9"/>
      <stop offset="100%" stop-color="#0891b2"/>
    </linearGradient>
    <linearGradient id="polyG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f472b6"/>
      <stop offset="100%" stop-color="#be185d"/>
    </linearGradient>
    <linearGradient id="snG" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#059669"/>
      <stop offset="50%" stop-color="#34d399"/>
      <stop offset="100%" stop-color="#047857"/>
    </linearGradient>
    <linearGradient id="cuG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#fb923c"/>
      <stop offset="100%" stop-color="#ea580c"/>
    </linearGradient>
    <linearGradient id="wG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#fde047"/>
      <stop offset="100%" stop-color="#d97706"/>
    </linearGradient>
  </defs>
"""


def _frame_svg(header: str, accent: str, body: str, footer: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 295" width="1040" height="590" font-family="{_FONT}">'
        f'{_DEFS}'
        f'<rect width="520" height="295" fill="url(#fBg)"/>'
        f'<rect width="520" height="295" fill="url(#fGrid)"/>'
        f'<text x="18" y="23" fill="{accent}" font-size="11.5" font-weight="800">{header}</text>'
        f'<rect x="412" y="9" width="90" height="19" rx="9.5" fill="rgba(56,189,248,0.16)" stroke="{accent}" stroke-width="1"/>'
        f'<text x="457" y="22" text-anchor="middle" fill="#f8fafc" font-size="9.5" font-weight="800">✨ 이번 층 시공</text>'
        f'<rect x="18" y="34" width="484" height="222" rx="8" fill="rgba(2,6,23,0.42)" stroke="rgba(148,163,184,0.18)"/>'
        f'{body}'
        f'<text x="260" y="277" text-anchor="middle" fill="#e2e8f0" font-size="10.2" font-weight="700">{footer}</text>'
        f'</svg>'
    )


def build_floor_diagram_svg(floor_no: int) -> str:
    """Return a progressive single-layer cross-section SVG for floor_no in 1..17."""
    if floor_no == 1:
        body = """
          <text x="260" y="98" text-anchor="middle" fill="#64748b" font-size="11" font-weight="700">(아직 위에 아무것도 안 쌓은 깨끗한 웨이퍼 표면)</text>
          <line x1="36" y1="146" x2="484" y2="146" stroke="#38bdf8" stroke-width="2.2"/>
          <text x="260" y="138" text-anchor="middle" fill="#7dd3fc" font-size="10" font-weight="800">거울처럼 매끈하게 닦은 실리콘 원판 윗면</text>
          <rect x="36" y="147" width="448" height="92" rx="4" fill="#475569" stroke="#94a3b8" stroke-width="1.5"/>
          <text x="260" y="190" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="900">01층 · P-type Si 기판 (SUB)</text>
          <text x="260" y="210" text-anchor="middle" fill="#cbd5e1" font-size="10" font-weight="600">바닥 음압(V_BB ≈ -0.6V)을 걸어 위층 전기가 땅으로 새지 않게 잡음</text>
        """
        return _frame_svg("01층 · P-Si 기판 (SUB · 기초 암반 지반)", "#94a3b8", body, "300mm 단결정 실리콘 원판 — 모든 공사의 출발 바닥판")

    if floor_no == 2:
        body = """
          <!-- Dimmed 01층 SUB -->
          <rect x="36" y="196" width="448" height="44" rx="3" fill="#334155" opacity="0.55"/>
          <text x="260" y="223" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="700">01층 P-Si 기판 (기존 층)</text>
          <!-- Silicon remaining blocks (muted before ACT highlight) -->
          <rect x="114" y="114" width="108" height="82" fill="#1e3a8a" opacity="0.48"/>
          <rect x="298" y="114" width="108" height="82" fill="#1e3a8a" opacity="0.48"/>
          <!-- NEW: ISO trenches + glowing SiN Liner -->
          <rect x="36" y="114" width="76" height="83" fill="#0284c7" opacity="0.88"/>
          <rect x="224" y="114" width="72" height="83" fill="#0284c7" opacity="0.88"/>
          <rect x="408" y="114" width="76" height="83" fill="#0284c7" opacity="0.88"/>
          <path d="M 112 114 L 112 197 L 38 197" fill="none" stroke="#22d3ee" stroke-width="4.2" filter="url(#gCyan)"/>
          <path d="M 224 114 L 224 197 L 296 197 L 296 114" fill="none" stroke="#22d3ee" stroke-width="4.2" filter="url(#gCyan)"/>
          <path d="M 408 114 L 408 197 L 482 197" fill="none" stroke="#22d3ee" stroke-width="4.2" filter="url(#gCyan)"/>
          <text x="74" y="156" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">ISO</text>
          <text x="260" y="150" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="900">ISO 방수벽</text>
          <text x="260" y="166" text-anchor="middle" fill="#e0f2fe" font-size="9.2" font-weight="700">(유리막 SiO₂)</text>
          <text x="446" y="156" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">ISO</text>
          <line x1="36" y1="114" x2="484" y2="114" stroke="#67e8f9" stroke-width="1.4" stroke-dasharray="5,3"/>
          <text x="260" y="96" text-anchor="middle" fill="#67e8f9" font-size="10" font-weight="800">CMP 사포 연마로 윗면 수평 맞춤 · 청록 테두리 = 💎 ISO SiN Liner</text>
        """
        return _frame_svg("02층 · ISO (옆집 칸막이 방수벽 + SiN Liner)", "#38bdf8", body, "💎 퍼니스 SiN Liner 완충 시트를 바르고 절연 유리막(SiO₂)으로 칸막이 완성")

    if floor_no == 3:
        body = """
          <rect x="36" y="198" width="448" height="42" rx="3" fill="#334155" opacity="0.45"/>
          <rect x="36" y="120" width="76" height="78" fill="#0369a1" opacity="0.32"/>
          <rect x="224" y="120" width="72" height="78" fill="#0369a1" opacity="0.32"/>
          <rect x="408" y="120" width="76" height="78" fill="#0369a1" opacity="0.32"/>
          <!-- NEW: Vivid ACT islands + top n+ doped layer -->
          <rect x="114" y="142" width="108" height="56" rx="2" fill="#2563eb" stroke="#60a5fa" stroke-width="1.5"/>
          <rect x="114" y="120" width="108" height="24" rx="2" fill="#38bdf8"/>
          <rect x="298" y="142" width="108" height="56" rx="2" fill="#2563eb" stroke="#60a5fa" stroke-width="1.5"/>
          <rect x="298" y="120" width="108" height="24" rx="2" fill="#38bdf8"/>
          <text x="168" y="136" text-anchor="middle" fill="#082f49" font-size="9.5" font-weight="900">n+ 도핑 (인 P)</text>
          <text x="168" y="174" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="900">ACT 밸브 몸통</text>
          <text x="352" y="136" text-anchor="middle" fill="#082f49" font-size="9.5" font-weight="900">n+ 도핑 (인 P)</text>
          <text x="352" y="174" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="900">ACT 밸브 몸통</text>
          <!-- Mini top-down 6F2 diagonal inset -->
          <rect x="150" y="44" width="220" height="58" rx="7" fill="rgba(15,23,42,0.92)" stroke="#60a5fa" stroke-width="1.2"/>
          <text x="260" y="60" text-anchor="middle" fill="#93c5fd" font-size="9.2" font-weight="800">위에서 본 평면: 6F² 대각선 섬 (💎 SPT SiN 자 사용)</text>
          <rect x="176" y="74" width="72" height="12" rx="6" fill="#3b82f6" transform="rotate(-14 212 80)"/>
          <rect x="272" y="74" width="72" height="12" rx="6" fill="#3b82f6" transform="rotate(-14 308 80)"/>
        """
        return _frame_svg("03층 · ACT (6F² 대각선 실리콘 섬 · 밸브 몸통)", "#3b82f6", body, "💎 SPT SiN 스페이서로 가늘게 깎고 인(P)을 도핑해 전기가 통하는 밸브 몸통 완성")

    if floor_no == 4:
        body = """
          <rect x="36" y="204" width="448" height="36" fill="#334155" opacity="0.40"/>
          <!-- Muted ACT U-body -->
          <rect x="56" y="160" width="408" height="44" fill="#1d4ed8" opacity="0.55"/>
          <rect x="56" y="102" width="90" height="60" fill="#2563eb" opacity="0.55"/>
          <rect x="216" y="102" width="88" height="60" fill="#2563eb" opacity="0.55"/>
          <rect x="374" y="102" width="90" height="60" fill="#2563eb" opacity="0.55"/>
          <path d="M 118 154 Q 181 206 244 154" fill="none" stroke="#fde047" stroke-width="2.4" stroke-dasharray="4,2"/>
          <text x="181" y="196" text-anchor="middle" fill="#fef08a" font-size="9.2" font-weight="800">U자 물길 (Saddle-Fin)</text>
          <!-- NEW: Two 4-layer Buried Gates -->
          <rect x="146" y="102" width="70" height="74" fill="#fef08a" opacity="0.72"/>
          <rect x="154" y="146" width="54" height="24" fill="url(#wG)"/>
          <rect x="154" y="126" width="54" height="20" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="149" y="102" width="64" height="24" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="181" y="162" text-anchor="middle" fill="#1c1917" font-size="8.8" font-weight="900">W / Mo</text>
          <text x="181" y="140" text-anchor="middle" fill="#fff" font-size="8.5" font-weight="800">🟣 Poly</text>
          <text x="181" y="118" text-anchor="middle" fill="#083344" font-size="8.5" font-weight="900">💎 SiN Cap</text>

          <rect x="304" y="102" width="70" height="74" fill="#fef08a" opacity="0.72"/>
          <rect x="312" y="146" width="54" height="24" fill="url(#wG)"/>
          <rect x="312" y="126" width="54" height="20" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="307" y="102" width="64" height="24" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="339" y="162" text-anchor="middle" fill="#1c1917" font-size="8.8" font-weight="900">W / Mo</text>
          <text x="339" y="140" text-anchor="middle" fill="#fff" font-size="8.5" font-weight="800">🟣 Poly</text>
          <text x="339" y="118" text-anchor="middle" fill="#083344" font-size="8.5" font-weight="900">💎 SiN Cap</text>

          <line x1="36" y1="102" x2="484" y2="102" stroke="#38bdf8" stroke-width="1.4" stroke-dasharray="5,3"/>
          <text x="260" y="76" text-anchor="middle" fill="#fcd34d" font-size="10.2" font-weight="800">땅 위로 안 튀어나오게 실리콘 땅속에 100% 매립(Buried)!</text>
        """
        return _frame_svg("04층 · BG (땅속에 파묻은 4층 밸브 손잡이 · WL)", "#fbbf24", body, "하부 고속 금속(W/Mo) + 🟣 누수완화 Poly + 💎 맨홀 뚜껑 Flush SiN Cap")

    if floor_no == 5:
        body = """
          <!-- Muted lower floors 01~04 -->
          <rect x="36" y="212" width="448" height="28" fill="#334155" opacity="0.38"/>
          <rect x="56" y="172" width="408" height="40" fill="#1e3a8a" opacity="0.45"/>
          <rect x="148" y="172" width="58" height="28" fill="#b45309" opacity="0.42"/>
          <rect x="314" y="172" width="58" height="28" fill="#b45309" opacity="0.42"/>
          <text x="177" y="190" text-anchor="middle" fill="#cbd5e1" font-size="8.5" font-weight="700">04층 BG</text>
          <text x="343" y="190" text-anchor="middle" fill="#cbd5e1" font-size="8.5" font-weight="700">04층 BG</text>
          <text x="260" y="200" text-anchor="middle" fill="#93c5fd" font-size="9.2" font-weight="700">03층 ACT 중앙 (공동 현관)</text>
          <!-- Surrounding ILD oxide muted -->
          <rect x="56" y="106" width="166" height="66" fill="rgba(148,163,184,0.12)" stroke="rgba(148,163,184,0.22)"/>
          <rect x="298" y="106" width="166" height="66" fill="rgba(148,163,184,0.12)" stroke="rgba(148,163,184,0.22)"/>
          <!-- NEW: ONLY BLC plug + Sidewall SiN Liner (NO GBL yet!) -->
          <rect x="226" y="120" width="68" height="52" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="226" y="106" width="68" height="14" fill="#fb7185"/>
          <line x1="223" y1="106" x2="223" y2="172" stroke="#22d3ee" stroke-width="4.5" filter="url(#gCyan)"/>
          <line x1="297" y1="106" x2="297" y2="172" stroke="#22d3ee" stroke-width="4.5" filter="url(#gCyan)"/>
          <text x="260" y="150" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">BLC (Poly/SiP)</text>
          <text x="374" y="142" fill="#67e8f9" font-size="9.8" font-weight="800">← 💎 측벽 SiN Liner</text>
          <line x1="301" y1="138" x2="322" y2="138" stroke="#22d3ee" stroke-width="1.5"/>
          <text x="260" y="76" text-anchor="middle" fill="#fda4af" font-size="10.2" font-weight="800">위층 수도관(GBL)을 깔기 전, 중앙 직결 엘보 기둥(BLC)부터 먼저 시공!</text>
        """
        return _frame_svg("05층 · BLC (밸브 중앙 직결 파이프 + SiN Liner)", "#fb7185", body, "🟣 도핑 Poly/SiP 완충 플러그 + 💎 옆집 누전 차단용 BLC 측벽 SiN Liner")

    if floor_no == 6:
        body = """
          <!-- Muted 01~05층 -->
          <rect x="36" y="216" width="448" height="24" fill="#334155" opacity="0.35"/>
          <rect x="56" y="182" width="408" height="34" fill="#1e3a8a" opacity="0.40"/>
          <rect x="234" y="144" width="52" height="38" fill="#be185d" opacity="0.42"/>
          <text x="260" y="167" text-anchor="middle" fill="#fbcfe8" font-size="8.8" font-weight="700">05층 BLC</text>
          <!-- NEW: GBL + SAC SiN Cap + NAN Air-Gap + Sealing SiN -->
          <rect x="166" y="64" width="38" height="80" rx="5" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="3" filter="url(#gCyan)"/>
          <rect x="316" y="64" width="38" height="80" rx="5" fill="rgba(103,232,249,0.16)" stroke="#22d3ee" stroke-width="3" filter="url(#gCyan)"/>
          <rect x="163" y="58" width="44" height="9" rx="2" fill="url(#nitG)"/>
          <rect x="313" y="58" width="44" height="9" rx="2" fill="url(#nitG)"/>
          <text x="185" y="102" text-anchor="middle" fill="#67e8f9" font-size="8.5" font-weight="900">NAN</text>
          <text x="185" y="115" text-anchor="middle" fill="#e0f2fe" font-size="8.0" font-weight="700">공기층</text>
          <text x="335" y="102" text-anchor="middle" fill="#67e8f9" font-size="8.5" font-weight="900">NAN</text>
          <text x="335" y="115" text-anchor="middle" fill="#e0f2fe" font-size="8.0" font-weight="700">공기층</text>

          <rect x="208" y="104" width="104" height="38" rx="3" fill="#ef4444"/>
          <rect x="208" y="60" width="104" height="44" rx="3" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="260" y="128" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="900">GBL 수도관 (W/Mo)</text>
          <text x="260" y="86" text-anchor="middle" fill="#083344" font-size="10" font-weight="900">💎 SAC SiN 방탄헬멧</text>
          <text x="424" y="68" text-anchor="middle" fill="#67e8f9" font-size="8.8" font-weight="800">💎 상단 밀봉 SiN</text>
          <line x1="358" y1="63" x2="380" y2="65" stroke="#22d3ee" stroke-width="1.3"/>
        """
        return _frame_svg("06층 · GBL / BL (메인 수도관 + 방탄헬멧 + 공기단열벽)", "#ef4444", body, "수도관 위 💎 SAC SiN 헬멧 + 양옆 💎 NAN(질화막-빈공기-질화막) 진공 단열벽")

    if floor_no == 7:
        body = """
          <!-- Muted ACT + GBL stacks -->
          <rect x="36" y="212" width="448" height="30" fill="#1e3a8a" opacity="0.45"/>
          <text x="260" y="231" text-anchor="middle" fill="#93c5fd" font-size="9.2" font-weight="700">03층 ACT 양끝 (물탱크 연결 자리)</text>
          <rect x="220" y="138" width="80" height="40" fill="#ef4444" opacity="0.38"/>
          <rect x="220" y="96" width="80" height="42" fill="#0891b2" opacity="0.38"/>
          <text x="260" y="121" text-anchor="middle" fill="#cbd5e1" font-size="8.5" font-weight="700">06층 GBL</text>
          <rect x="36" y="96" width="52" height="82" fill="#475569" opacity="0.35"/>
          <rect x="432" y="96" width="52" height="82" fill="#475569" opacity="0.35"/>
          <!-- Empty upper holes (not filled yet!) -->
          <rect x="112" y="96" width="76" height="52" fill="none" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,3"/>
          <rect x="332" y="96" width="76" height="52" fill="none" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,3"/>
          <text x="150" y="125" text-anchor="middle" fill="#94a3b8" font-size="8.5">위쪽은 아직 빈 구멍</text>
          <text x="370" y="125" text-anchor="middle" fill="#94a3b8" font-size="8.5">위쪽은 아직 빈 구멍</text>
          <!-- NEW: ONLY SNC1 lower half Poly/SiP! -->
          <rect x="112" y="148" width="76" height="64" rx="2" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="332" y="148" width="76" height="64" rx="2" fill="url(#polyG)" filter="url(#gMag)"/>
          <text x="150" y="182" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">🟣 SNC1</text>
          <text x="150" y="198" text-anchor="middle" fill="#fce7f3" font-size="8.6" font-weight="700">(Poly / SiP)</text>
          <text x="370" y="182" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">🟣 SNC1</text>
          <text x="370" y="198" text-anchor="middle" fill="#fce7f3" font-size="8.6" font-weight="700">(Poly / SiP)</text>
          <text x="260" y="68" text-anchor="middle" fill="#f9a8d4" font-size="10" font-weight="800">실리콘 땅이 다치지 않게 아랫절반만 부드러운 🟣 폴리실리콘으로 먼저 채움!</text>
        """
        return _frame_svg("07층 · SNC1 (물탱크 쪽 1단 폴리실리콘 완충관)", "#c084fc", body, "🟣 KE 퍼니스 In-situ Doped Poly/SiP 채움 후 절반 높이까지 에치백")

    if floor_no == 8:
        body = """
          <rect x="36" y="212" width="448" height="30" fill="#1e3a8a" opacity="0.38"/>
          <rect x="220" y="96" width="80" height="82" fill="#475569" opacity="0.32"/>
          <rect x="36" y="96" width="52" height="82" fill="#475569" opacity="0.28"/>
          <rect x="432" y="96" width="52" height="82" fill="#475569" opacity="0.28"/>
          <!-- Muted 07층 SNC1 -->
          <rect x="112" y="150" width="76" height="62" fill="#831843" opacity="0.48"/>
          <rect x="332" y="150" width="76" height="62" fill="#831843" opacity="0.48"/>
          <text x="150" y="186" text-anchor="middle" fill="#f9a8d4" font-size="9.5" font-weight="700">07층 SNC1</text>
          <text x="370" y="186" text-anchor="middle" fill="#f9a8d4" font-size="9.5" font-weight="700">07층 SNC1</text>
          <!-- Empty hole above -->
          <rect x="112" y="92" width="76" height="46" fill="none" stroke="#94a3b8" stroke-width="1.1" stroke-dasharray="4,3"/>
          <rect x="332" y="92" width="76" height="46" fill="none" stroke="#94a3b8" stroke-width="1.1" stroke-dasharray="4,3"/>
          <!-- NEW: Glowing TiSi2 / TiN Ohmic Weld Ring at waist! -->
          <rect x="108" y="136" width="84" height="14" rx="3" fill="#fde047" stroke="#ffffff" stroke-width="1.5"/>
          <rect x="328" y="136" width="84" height="14" rx="3" fill="#fde047" stroke="#ffffff" stroke-width="1.5"/>
          <text x="150" y="147" text-anchor="middle" fill="#1c1917" font-size="8.8" font-weight="900">TiSi₂ 오믹층</text>
          <text x="370" y="147" text-anchor="middle" fill="#1c1917" font-size="8.8" font-weight="900">TiSi₂ 오믹층</text>
          <text x="260" y="68" text-anchor="middle" fill="#fef08a" font-size="10.2" font-weight="800">아래 실리콘(SNC1)과 위 금속(SNC2)을 이어줄 ‘전기 잘 통하는 용접 링’ 시공!</text>
        """
        return _frame_svg("08층 · TiSi₂ / TiN 오믹(Ohmic) 전도성 접착 링", "#fde047", body, "실리콘과 금속이 직접 닿아 전기가 튕기는 것을 막아주는 합금 접착층")

    if floor_no == 9:
        body = """
          <rect x="36" y="214" width="448" height="26" fill="#1e3a8a" opacity="0.35"/>
          <rect x="222" y="102" width="76" height="82" fill="#475569" opacity="0.32"/>
          <text x="260" y="148" text-anchor="middle" fill="#cbd5e1" font-size="8.5" font-weight="700">06층 GBL</text>
          <rect x="112" y="154" width="76" height="60" fill="#831843" opacity="0.38"/>
          <rect x="332" y="154" width="76" height="60" fill="#831843" opacity="0.38"/>
          <rect x="110" y="146" width="80" height="8" fill="#ca8a04" opacity="0.55"/>
          <rect x="330" y="146" width="80" height="8" fill="#ca8a04" opacity="0.55"/>
          <!-- NEW: SNC2 W/Mo + Sidewall Spacer SiN + SNC Fence SiN -->
          <rect x="114" y="86" width="72" height="60" rx="2" fill="#a855f7"/>
          <line x1="110" y1="86" x2="110" y2="146" stroke="#22d3ee" stroke-width="5" filter="url(#gCyan)"/>
          <line x1="190" y1="86" x2="190" y2="146" stroke="#22d3ee" stroke-width="5" filter="url(#gCyan)"/>
          <text x="150" y="118" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">SNC2 (W)</text>

          <rect x="334" y="86" width="72" height="60" rx="2" fill="#a855f7"/>
          <line x1="330" y1="86" x2="330" y2="146" stroke="#22d3ee" stroke-width="5" filter="url(#gCyan)"/>
          <line x1="410" y1="86" x2="410" y2="146" stroke="#22d3ee" stroke-width="5" filter="url(#gCyan)"/>
          <text x="370" y="118" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">SNC2 (W)</text>

          <!-- Fence SiN badge at top center -->
          <rect x="184" y="48" width="152" height="28" rx="5" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="260" y="66" text-anchor="middle" fill="#083344" font-size="9.5" font-weight="900">💎 SNC Fence &amp; Spacer SiN</text>
          <line x1="190" y1="88" x2="210" y2="76" stroke="#22d3ee" stroke-width="1.5"/>
          <line x1="330" y1="88" x2="310" y2="76" stroke="#22d3ee" stroke-width="1.5"/>
        """
        return _frame_svg("09층 · SNC2 고속 금속관 &amp; Fence·Spacer SiN", "#a855f7", body, "위쪽 절반은 저항 낮은 금속(W/Mo) + 앞뒤/옆집은 💎 Fence·Spacer SiN으로 격리")

    if floor_no == 10:
        body = """
          <!-- Muted lower SNC1 + TiSi2 + SNC2 + GBL -->
          <rect x="36" y="218" width="448" height="22" fill="#1e3a8a" opacity="0.32"/>
          <rect x="222" y="120" width="76" height="72" fill="#475569" opacity="0.28"/>
          <rect x="114" y="162" width="72" height="56" fill="#831843" opacity="0.30"/>
          <rect x="334" y="162" width="72" height="56" fill="#831843" opacity="0.30"/>
          <rect x="114" y="106" width="72" height="54" fill="#6b21a8" opacity="0.40"/>
          <rect x="334" y="106" width="72" height="54" fill="#6b21a8" opacity="0.40"/>
          <text x="150" y="138" text-anchor="middle" fill="#d8b4fe" font-size="9" font-weight="700">09층 SNC2</text>
          <text x="370" y="138" text-anchor="middle" fill="#d8b4fe" font-size="9" font-weight="700">09층 SNC2</text>

          <!-- NEW: SNLP staggered honeycomb pads + LP Isolation SiN + top SN ESL SiN -->
          <rect x="36" y="58" width="448" height="48" rx="3" fill="url(#nitG)" opacity="0.48"/>
          <rect x="196" y="64" width="128" height="42" rx="4" fill="url(#nitG)" filter="url(#gCyan)"/>
          <polygon points="74,66 192,66 178,106 90,106" fill="#e9d5ff" stroke="#ffffff" stroke-width="1.4"/>
          <polygon points="328,66 446,66 430,106 342,106" fill="#e9d5ff" stroke="#ffffff" stroke-width="1.4"/>
          <!-- Top ESL waterproof sheet -->
          <rect x="36" y="52" width="448" height="9" rx="2" fill="#22d3ee" filter="url(#gCyan)"/>
          <text x="134" y="91" text-anchor="middle" fill="#3b0764" font-size="10.5" font-weight="900">SNLP 받침판</text>
          <text x="386" y="91" text-anchor="middle" fill="#3b0764" font-size="10.5" font-weight="900">SNLP 받침판</text>
          <text x="260" y="89" text-anchor="middle" fill="#083344" font-size="9.5" font-weight="900">💎 LP Iso SiN</text>
          <text x="260" y="47" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="800">맨 위 청록 덮개 = 💎 SN ESL SiN (60층 공사 약품 방수 바닥판)</text>
        """
        return _frame_svg("10층 · SNLP 벌집 받침판 &amp; LP Iso / ESL SiN", "#d8b4fe", body, "물탱크 자리를 벌집으로 넓혀주는 금속 받침판 + 💎 줄눈 매립·방수 바닥판 SiN")

    if floor_no == 11:
        body = """
          <!-- Muted 10층 SNLP base -->
          <rect x="36" y="222" width="448" height="18" fill="#164e63" opacity="0.55"/>
          <rect x="82" y="220" width="74" height="18" rx="3" fill="#a855f7" opacity="0.55"/>
          <rect x="223" y="220" width="74" height="18" rx="3" fill="#a855f7" opacity="0.55"/>
          <rect x="364" y="220" width="74" height="18" rx="3" fill="#a855f7" opacity="0.55"/>
          <!-- NEW: 3 Mold Oxide tiers + 3 glowing SiN Supporter sheets + drilled 60:1 holes -->
          <rect x="44" y="54" width="432" height="166" rx="4" fill="rgba(56,189,248,0.16)" stroke="rgba(148,163,184,0.35)"/>
          <rect x="44" y="60" width="432" height="10" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="44" y="112" width="432" height="10" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="44" y="166" width="432" height="10" fill="url(#nitG)" filter="url(#gCyan)"/>
          <!-- 3 Drilled 60:1 HARC empty holes punching down to SNLP -->
          <rect x="96" y="52" width="46" height="168" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.4" stroke-dasharray="4,2"/>
          <rect x="237" y="52" width="46" height="168" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.4" stroke-dasharray="4,2"/>
          <rect x="378" y="52" width="46" height="168" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.4" stroke-dasharray="4,2"/>
          <text x="119" y="146" text-anchor="middle" fill="#7dd3fc" font-size="8.8" font-weight="800">60:1</text>
          <text x="119" y="159" text-anchor="middle" fill="#7dd3fc" font-size="8.2">뚫린 홀</text>
          <text x="189" y="95" text-anchor="middle" fill="#cbd5e1" font-size="9.0" font-weight="700">임시 거푸집</text>
          <text x="189" y="107" text-anchor="middle" fill="#94a3b8" font-size="8.2">(Mold 유리막)</text>
          <text x="331" y="50" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="800">💎 상 / 중 / 하 3단 Supporter SiN (철골 버팀망)</text>
        """
        return _frame_svg("11층 · 60층 임시 거푸집(Mold) &amp; 3단 Supporter SiN", "#2dd4bf", body, "유리 거푸집과 💎 3단 질화막 철골망을 60층 높이로 쌓고 수직 바늘구멍(HARC) 뚫기")

    if floor_no == 12:
        body = """
          <rect x="36" y="222" width="448" height="18" fill="#164e63" opacity="0.45"/>
          <rect x="82" y="220" width="74" height="18" rx="3" fill="#a855f7" opacity="0.50"/>
          <rect x="223" y="220" width="74" height="18" rx="3" fill="#a855f7" opacity="0.50"/>
          <rect x="364" y="220" width="74" height="18" rx="3" fill="#a855f7" opacity="0.50"/>
          <!-- Muted 3-Tier Supporter holding the pillars after Mold oxide is dissolved! -->
          <rect x="44" y="64" width="432" height="8" fill="#0891b2" opacity="0.52"/>
          <rect x="44" y="116" width="432" height="8" fill="#0891b2" opacity="0.52"/>
          <rect x="44" y="168" width="432" height="8" fill="#0891b2" opacity="0.52"/>
          <!-- NEW: 3 Standing Emerald SN (TiN) Pillars in open air! -->
          <rect x="96" y="56" width="46" height="164" rx="3" fill="url(#snG)" stroke="#6ee7b7" stroke-width="1.5"/>
          <rect x="237" y="56" width="46" height="164" rx="3" fill="url(#snG)" stroke="#6ee7b7" stroke-width="1.5"/>
          <rect x="378" y="56" width="46" height="164" rx="3" fill="url(#snG)" stroke="#6ee7b7" stroke-width="1.5"/>
          <text x="119" y="144" text-anchor="middle" fill="#022c22" font-size="11.5" font-weight="900">SN</text>
          <text x="260" y="144" text-anchor="middle" fill="#022c22" font-size="11.5" font-weight="900">SN</text>
          <text x="401" y="144" text-anchor="middle" fill="#022c22" font-size="11.5" font-weight="900">SN</text>
          <text x="189" y="146" text-anchor="middle" fill="#94a3b8" font-size="8.6" font-weight="700">거푸집 녹여낸</text>
          <text x="189" y="159" text-anchor="middle" fill="#94a3b8" font-size="8.6" font-weight="700">빈 허공</text>
          <text x="260" y="48" text-anchor="middle" fill="#6ee7b7" font-size="9.5" font-weight="800">불산 약품으로 거푸집만 녹여내면 60층 물탱크(SN) 기둥들이 우뚝 솟음!</text>
        """
        return _frame_svg("12층 · SN (0과 1 전하를 담는 60층 물탱크 본체)", "#10b981", body, "ALD TiN 초박막 금속 물탱크 완성 — 3단 Supporter 덕분에 안 쓰러지고 직립")

    if floor_no == 13:
        body = """
          <rect x="36" y="222" width="448" height="18" fill="#164e63" opacity="0.40"/>
          <rect x="44" y="64" width="432" height="7" fill="#0891b2" opacity="0.35"/>
          <rect x="44" y="116" width="432" height="7" fill="#0891b2" opacity="0.35"/>
          <rect x="44" y="168" width="432" height="7" fill="#0891b2" opacity="0.35"/>
          <!-- Muted SN pillars -->
          <rect x="100" y="60" width="38" height="160" rx="2" fill="#065f46" opacity="0.55"/>
          <rect x="241" y="60" width="38" height="160" rx="2" fill="#065f46" opacity="0.55"/>
          <rect x="382" y="60" width="38" height="160" rx="2" fill="#065f46" opacity="0.55"/>
          <!-- NEW: Bright glowing ZAZ High-k Dielectric wrap around every SN pillar! -->
          <rect x="93" y="54" width="52" height="166" rx="5" fill="none" stroke="#22d3ee" stroke-width="4.5" filter="url(#gCyan)"/>
          <rect x="234" y="54" width="52" height="166" rx="5" fill="none" stroke="#22d3ee" stroke-width="4.5" filter="url(#gCyan)"/>
          <rect x="375" y="54" width="52" height="166" rx="5" fill="none" stroke="#22d3ee" stroke-width="4.5" filter="url(#gCyan)"/>
          <text x="119" y="144" text-anchor="middle" fill="#a7f3d0" font-size="9.5" font-weight="700">12층 SN</text>
          <text x="260" y="144" text-anchor="middle" fill="#a7f3d0" font-size="9.5" font-weight="700">12층 SN</text>
          <text x="401" y="144" text-anchor="middle" fill="#a7f3d0" font-size="9.5" font-weight="700">12층 SN</text>
          <text x="189" y="96" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="900">Diel (ZAZ)</text>
          <text x="189" y="110" text-anchor="middle" fill="#e0f2fe" font-size="8.2">3중 방수 고무막</text>
          <line x1="147" y1="100" x2="156" y2="100" stroke="#22d3ee" stroke-width="1.5"/>
          <line x1="223" y1="100" x2="232" y2="100" stroke="#22d3ee" stroke-width="1.5"/>
        """
        return _frame_svg("13층 · Diel / ZAZ (물탱크 외벽 초박막 특수 방수막)", "#22d3ee", body, "물(전하)은 한 방울도 안 새면서 전기 저장량(유전율)을 극대화하는 3중 나노 코팅")

    if floor_no == 14:
        body = """
          <rect x="36" y="224" width="448" height="16" fill="#164e63" opacity="0.38"/>
          <!-- NEW: Entire inter-pillar space & roof filled with PL (TiN + Furnace SiGe/Poly)! -->
          <rect x="44" y="48" width="432" height="176" rx="5" fill="rgba(236,72,153,0.34)" stroke="#f472b6" stroke-width="2" filter="url(#gMag)"/>
          <rect x="44" y="44" width="432" height="22" rx="4" fill="url(#polyG)"/>
          <text x="260" y="59" text-anchor="middle" fill="#fff" font-size="10.2" font-weight="900">🟣 14층 PL 공통 지붕 (TiN + 퍼니스 SiGe/Poly Gap-fill)</text>
          <!-- Muted SN + Diel inside the solid block -->
          <rect x="96" y="72" width="46" height="152" rx="3" fill="#065f46" stroke="#22d3ee" stroke-width="1.5" opacity="0.62"/>
          <rect x="237" y="72" width="46" height="152" rx="3" fill="#065f46" stroke="#22d3ee" stroke-width="1.5" opacity="0.62"/>
          <rect x="378" y="72" width="46" height="152" rx="3" fill="#065f46" stroke="#22d3ee" stroke-width="1.5" opacity="0.62"/>
          <text x="189" y="142" text-anchor="middle" fill="#fce7f3" font-size="9.2" font-weight="800">🟣 기둥 사이 빈틈</text>
          <text x="189" y="156" text-anchor="middle" fill="#fce7f3" font-size="9.2" font-weight="800">100% 꽉 채움!</text>
          <text x="331" y="148" text-anchor="middle" fill="#fbcfe8" font-size="9.0" font-weight="700">절반 전압(VDD/2)</text>
        """
        return _frame_svg("14층 · PL / Plate (수억 개 물탱크를 덮는 공통 지붕)", "#f472b6", body, "🟣 KE 퍼니스 SiGe/Poly로 60층 기둥 사이 좁은 틈새까지 Void 없이 완전 매립")

    if floor_no == 15:
        body = """
          <!-- Muted 14층 PL base -->
          <rect x="36" y="206" width="448" height="32" rx="3" fill="#065f46" opacity="0.52"/>
          <rect x="36" y="202" width="448" height="6" fill="#be185d" opacity="0.55"/>
          <text x="260" y="226" text-anchor="middle" fill="#a7f3d0" font-size="10" font-weight="700">14층 PL (공통 지붕 전극) 및 아래층 Peri 제어실</text>
          <!-- Upper ILD dielectric -->
          <rect x="36" y="112" width="448" height="90" fill="rgba(148,163,184,0.12)" stroke="rgba(148,163,184,0.24)"/>
          <!-- NEW: 3 Vertical MLC (M0C) Tungsten plugs (NO M0/M1/M2 yet!) -->
          <rect x="102" y="112" width="28" height="90" rx="2" fill="#e2e8f0" stroke="#38bdf8" stroke-width="1.5"/>
          <rect x="246" y="112" width="28" height="90" rx="2" fill="#e2e8f0" stroke="#38bdf8" stroke-width="1.5"/>
          <rect x="390" y="112" width="28" height="90" rx="2" fill="#e2e8f0" stroke="#38bdf8" stroke-width="1.5"/>
          <text x="178" y="160" text-anchor="middle" fill="#f8fafc" font-size="10" font-weight="800">MLC (M0C)</text>
          <text x="178" y="175" text-anchor="middle" fill="#94a3b8" font-size="8.6">텅스텐 수직 기둥</text>
          <text x="260" y="80" text-anchor="middle" fill="#cbd5e1" font-size="10.2" font-weight="800">옥상 도로(M0)를 깔기 전, 지붕에서 위로 뽑아 올리는 수직 전선 기둥부터 시공!</text>
        """
        return _frame_svg("15층 · MLC / M0C (옥상으로 뽑아 올리는 수직 전선)", "#cbd5e1", body, "물탱크 지붕(PL)과 제어회로를 위층 배선과 이어주는 첫 번째 수직 콘택")

    if floor_no == 16:
        body = """
          <rect x="36" y="210" width="448" height="28" rx="3" fill="#065f46" opacity="0.40"/>
          <rect x="102" y="146" width="26" height="64" fill="#64748b" opacity="0.52"/>
          <rect x="247" y="146" width="26" height="64" fill="#64748b" opacity="0.52"/>
          <rect x="392" y="146" width="26" height="64" fill="#64748b" opacity="0.52"/>
          <text x="178" y="184" text-anchor="middle" fill="#94a3b8" font-size="8.8" font-weight="700">15층 MLC</text>
          <!-- NEW: M0 local tungsten interconnect bars on top of MLC! (NO M1/M2 yet!) -->
          <rect x="62" y="114" width="144" height="32" rx="4" fill="#f1f5f9" stroke="#38bdf8" stroke-width="1.8"/>
          <rect x="224" y="114" width="234" height="32" rx="4" fill="#f1f5f9" stroke="#38bdf8" stroke-width="1.8"/>
          <text x="134" y="134" text-anchor="middle" fill="#0f172a" font-size="10.5" font-weight="900">M0 로컬 도로 (W)</text>
          <text x="341" y="134" text-anchor="middle" fill="#0f172a" font-size="10.5" font-weight="900">M0 로컬 배선 (텅스텐 W)</text>
          <text x="260" y="76" text-anchor="middle" fill="#e2e8f0" font-size="10.2" font-weight="800">가까운 구역끼리 먼저 깔끔하게 묶어주는 ‘옥상 1차 단지 내 도로(M0)’ 완공!</text>
        """
        return _frame_svg("16층 · M0 (옥상 1차 단지 내 텅스텐 로컬 도로)", "#e2e8f0", body, "고속도로(M1·M2)로 올리기 전 세밀한 신호선들을 1차로 정리해 연결하는 배선층")

    # floor_no == 17: MLM (M1/M2 Cu + Passivation SiN) on left + HBM 3D stack on right
    dies = "".join(
        f'<rect x="318" y="{178 - i * 20}" width="162" height="12" rx="2" fill="#2563eb" stroke="#93c5fd" stroke-width="0.8"/>'
        for i in range(6)
    )
    tsvs = "".join(
        f'<rect x="{tx}" y="72" width="7" height="136" fill="url(#cuG)"/>'
        for tx in (368, 398, 428)
    )
    body = f"""
      <!-- Left half: MLM (M1/M2 Copper + Passivation SiN) -->
      <rect x="28" y="216" width="246" height="22" rx="2" fill="#065f46" opacity="0.38"/>
      <rect x="74" y="184" width="16" height="32" fill="#64748b" opacity="0.45"/>
      <rect x="210" y="184" width="16" height="32" fill="#64748b" opacity="0.45"/>
      <rect x="42" y="166" width="218" height="18" rx="2" fill="#94a3b8" opacity="0.52"/>
      <text x="151" y="179" text-anchor="middle" fill="#0f172a" font-size="8.5" font-weight="800">16층 M0</text>
      <!-- NEW M1 + M2 + Passivation SiN -->
      <rect x="96" y="142" width="16" height="24" fill="#f97316"/>
      <rect x="190" y="142" width="16" height="24" fill="#f97316"/>
      <rect x="42" y="118" width="218" height="24" rx="3" fill="url(#cuG)"/>
      <text x="151" y="134" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="900">M1 구리 고속도로 (Cu)</text>
      <rect x="140" y="92" width="22" height="26" fill="#fb923c"/>
      <rect x="32" y="62" width="238" height="30" rx="4" fill="url(#cuG)"/>
      <text x="151" y="81" text-anchor="middle" fill="#fff" font-size="10" font-weight="900">M2 메인 구리 송전선</text>
      <rect x="32" y="48" width="238" height="11" rx="2" fill="url(#nitG)" filter="url(#gCyan)"/>
      <text x="151" y="57" text-anchor="middle" fill="#083344" font-size="8.0" font-weight="900">💎 Passivation SiN 코팅</text>

      <!-- Divider -->
      <line x1="286" y1="44" x2="286" y2="246" stroke="rgba(148,163,184,0.28)" stroke-dasharray="4,3"/>

      <!-- Right half: HBM Stack with TSV + MR-MUF -->
      <text x="399" y="56" text-anchor="middle" fill="#fcd34d" font-size="9.5" font-weight="900">HBM 아파트 적층 (MR-MUF)</text>
      <rect x="306" y="64" width="186" height="146" rx="6" fill="rgba(245,158,11,0.24)" stroke="#fbbf24" stroke-width="1.2"/>
      <rect x="310" y="206" width="178" height="26" rx="4" fill="#0f766e" stroke="#2dd4bf" stroke-width="1.2"/>
      <text x="399" y="223" text-anchor="middle" fill="#ccfbf1" font-size="8.8" font-weight="800">Base Logic Die (두뇌 칩)</text>
      {dies}
      {tsvs}
    """
    return _frame_svg("17층 · MLM 구리 고속도로(M1·M2) &amp; HBM 아파트 완공", "#fb923c", body, "저저항 구리(Cu) 배선 + 💎 방수 보호막(SiN) 완공 → 8~16장 쌓아 TSV·MR-MUF 연결하면 HBM!")


def render_floor_diagram_img_html(floor_no: int) -> str:
    """Return a crisp 2x HiDPI inline base64 SVG image for floor_no in 1..17."""
    svg = build_floor_diagram_svg(floor_no)
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'alt="DRAM {floor_no:02d}층 단계별 적층 단면도" '
        f'style="width:100%; height:auto; display:block; border-radius:10px; '
        f'border:1px solid rgba(56,189,248,0.30); box-shadow:0 6px 18px rgba(2,6,23,0.16);"/>'
    )
