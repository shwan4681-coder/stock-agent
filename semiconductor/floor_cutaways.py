"""17 progressive unbundled cross-section SVGs (01층 SUB -> 17층 MLM & HBM) with detailed side-by-side arrow callouts."""

from __future__ import annotations

import base64
from xml.sax.saxutils import escape as _xml_esc

FLOOR_DIAG_REV = "f2_17_arrow_callout_blueprints"

_FONT = "-apple-system, BlinkMacSystemFont, 'Pretendard', 'Segoe UI', 'Apple SD Gothic Neo', sans-serif"

_DEFS = """
  <defs>
    <linearGradient id="fBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1220"/>
      <stop offset="100%" stop-color="#13203b"/>
    </linearGradient>
    <pattern id="fGrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="rgba(148,163,184,0.08)" stroke-width="0.8"/>
    </pattern>
    <filter id="gCyan" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="gMag" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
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

_CIRCLED = ("①", "②", "③", "④")


def _annotated_floor_svg(
    header: str,
    accent: str,
    left_scene_xml: str,
    callouts: list[tuple[int, int, str, str, str, list[str]]],
    footer: str,
) -> str:
    """Build a 1180x464 (2x HiDPI 2360x928) blueprint with left cross-section and right arrow callouts.

    Each callout tuple: (sx, sy, color, tag_badge, title, lines_list)
    ordered top-to-bottom by sy so leader lines never cross.
    """
    n = len(callouts)
    top_y = 40
    avail_h = 382
    gap = 14 if n == 3 else 10
    card_h = (avail_h - gap * (n - 1)) / n

    overlay_parts: list[str] = []
    for idx, (sx, sy, col, badge, title, lines) in enumerate(callouts):
        y0 = top_y + idx * (card_h + gap)
        cy = y0 + card_h / 2.0
        elbow_x = 502 + idx * 9
        num_str = str(idx + 1)
        c_num = _CIRCLED[idx]

        # Leader line + solid arrowhead from (sx, sy) -> right explanation card
        overlay_parts.append(
            f'<polyline points="{sx + 8},{sy} {elbow_x},{sy} 546,{cy:.1f} 558,{cy:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<polygon points="567,{cy:.1f} 555,{cy - 5.8:.1f} 555,{cy + 5.8:.1f}" fill="{col}"/>'
        )
        # Numbered target pin on the drawing
        overlay_parts.append(
            f'<circle cx="{sx}" cy="{sy}" r="11" fill="{col}" fill-opacity="0.24"/>'
            f'<circle cx="{sx}" cy="{sy}" r="8" fill="#0f172a" stroke="{col}" stroke-width="2.2"/>'
            f'<text x="{sx}" y="{sy + 3.4:.1f}" text-anchor="middle" fill="#ffffff" font-size="9.6" font-weight="900">{num_str}</text>'
        )

        # Right-hand detailed explanation card (x = 568 .. 1158, width = 590)
        badge_esc = _xml_esc(badge)
        title_esc = _xml_esc(title)
        title_fs = "13.8" if n == 3 else "13.3"
        line_fs = "12.1" if n == 3 else "11.8"
        title_y = y0 + (26 if n == 3 else 23)
        line_start_y = y0 + (52 if n == 3 else 47)
        line_step = 22.5 if n == 3 else 20.5

        lines_xml = "".join(
            f'<text x="588" y="{line_start_y + li * line_step:.1f}" fill="#e2e8f0" font-size="{line_fs}" font-weight="600">{_xml_esc(ln)}</text>'
            for li, ln in enumerate(lines)
        )

        overlay_parts.append(
            f'<rect x="568" y="{y0:.1f}" width="590" height="{card_h:.1f}" rx="9" '
            f'fill="rgba(15,23,42,0.92)" stroke="{col}" stroke-opacity="0.58" stroke-width="1.4"/>'
            f'<rect x="568" y="{y0:.1f}" width="6.5" height="{card_h:.1f}" rx="3" fill="{col}"/>'
            f'<text x="588" y="{title_y:.1f}" fill="#ffffff" font-size="{title_fs}" font-weight="900">{c_num} {title_esc}</text>'
            f'<rect x="1040" y="{y0 + 7:.1f}" width="108" height="21" rx="10.5" fill="rgba(2,6,23,0.75)" stroke="{col}" stroke-opacity="0.7" stroke-width="1"/>'
            f'<text x="1094" y="{y0 + 21:.1f}" text-anchor="middle" fill="{col}" font-size="10.2" font-weight="800">{badge_esc}</text>'
            f'{lines_xml}'
        )

    header_esc = _xml_esc(header)
    footer_esc = _xml_esc(footer)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 464" width="2360" height="928" font-family="{_FONT}">'
        f'{_DEFS}'
        f'<rect width="1180" height="464" fill="url(#fBg)"/>'
        f'<rect width="1180" height="464" fill="url(#fGrid)"/>'
        # Top Title Bar
        f'<text x="22" y="25" fill="{accent}" font-size="14.2" font-weight="900">{header_esc}</text>'
        f'<rect x="868" y="7" width="290" height="22" rx="11" fill="rgba(56,189,248,0.14)" stroke="{accent}" stroke-opacity="0.7" stroke-width="1"/>'
        f'<text x="1013" y="22" text-anchor="middle" fill="#f8fafc" font-size="10.6" font-weight="800">✨ 이번 층 시공 부위 ──▶ 화살표 상세 해설</text>'
        # Left Cross-Section Viewport Frame (x=22..492, y=40..422)
        f'<rect x="22" y="40" width="470" height="382" rx="10" fill="rgba(2,6,23,0.52)" stroke="rgba(148,163,184,0.24)" stroke-width="1.2"/>'
        f'{left_scene_xml}'
        f'{"".join(overlay_parts)}'
        # Bottom Summary Strip
        f'<rect x="22" y="431" width="1136" height="25" rx="6" fill="rgba(15,23,42,0.78)" stroke="rgba(148,163,184,0.18)"/>'
        f'<text x="36" y="448" fill="#fde68a" font-size="11.6" font-weight="800">💡 이 층 한줄 요약: {footer_esc}</text>'
        f'</svg>'
    )


def build_floor_diagram_svg(floor_no: int) -> str:
    """Return a progressive single-layer cross-section SVG with detailed side-by-side arrow callouts."""
    if floor_no == 1:
        scene = """
          <text x="257" y="122" text-anchor="middle" fill="#64748b" font-size="12" font-weight="700">(아직 위에 아무것도 안 쌓은 깨끗한 웨이퍼 위 허공)</text>
          <line x1="42" y1="204" x2="472" y2="204" stroke="#38bdf8" stroke-width="3.2"/>
          <text x="210" y="193" text-anchor="middle" fill="#7dd3fc" font-size="11" font-weight="800">거울처럼 매끈한 실리콘 표면</text>
          <rect x="42" y="206" width="430" height="154" rx="4" fill="#475569" stroke="#94a3b8" stroke-width="1.5"/>
          <line x1="42" y1="258" x2="472" y2="258" stroke="rgba(203,213,225,0.14)" stroke-dasharray="6,4"/>
          <line x1="42" y1="310" x2="472" y2="310" stroke="rgba(203,213,225,0.14)" stroke-dasharray="6,4"/>
          <text x="225" y="282" text-anchor="middle" fill="#f8fafc" font-size="15" font-weight="900">01층 · P-type Si 기판 (SUB)</text>
          <text x="225" y="304" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="700">초고순도 300mm 단결정 실리콘 원판</text>
          <rect x="42" y="362" width="430" height="40" rx="4" fill="#1e293b" stroke="#fbbf24" stroke-width="1.6"/>
          <text x="225" y="387" text-anchor="middle" fill="#fde68a" font-size="11.8" font-weight="800">바닥 음(-)전압 인가 (Back-Bias V_BB ≈ -0.6V)</text>
        """
        callouts = [
            (412, 204, "#38bdf8", "⚙️ 초평탄 기준면", "거울처럼 연마된 웨이퍼 윗면 (출발 기준면)", [
                "동그란 300mm 실리콘 원판의 맨 위 표면입니다.",
                "원자 몇 개 높이 오차도 없이 거울처럼 매끈해야 이 위에",
                "수십 층의 밸브와 60층 물탱크를 비뚤어짐 없이 쌓을 수 있습니다.",
            ]),
            (412, 284, "#94a3b8", "🧱 기초 암반", "P형 단결정 실리콘 암반 (P-type Si Substrate)", [
                "모래(석영)에서 뽑아낸 순도 99.999999999% 단결정 실리콘입니다.",
                "붕소(B)를 극미량 섞어 평소엔 전기가 안 통하고 멈춰 있다가,",
                "원하는 자리만 스위치(트랜지스터)로 바꿔 전기를 정밀하게 흘립니다.",
            ]),
            (422, 382, "#fbbf24", "⚡ 누전 잠금", "바닥 음(-)전압 잠금장치 (V_BB ≈ -0.6V)", [
                "칩 전원이 켜지면 바닥판 전체에 약 -0.6V의 음전압을 걸어둡니다.",
                "바닥에서 전기 알갱이들이 함부로 떠돌아다니지 못하게 꽉 잡아 두어,",
                "위층 물탱크에 담아둔 데이터가 땅속으로 새는 것을 막아줍니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "01층 · P-Si 기판 (SUB · 아파트 단지가 올라갈 기초 암반 지반)",
            "#94a3b8",
            scene,
            callouts,
            "300mm 단결정 실리콘 원판을 거울처럼 닦고 바닥 음전압(V_BB)으로 누전을 잡는 모든 공사의 출발점",
        )

    if floor_no == 2:
        scene = """
          <text x="235" y="112" text-anchor="middle" fill="#67e8f9" font-size="11" font-weight="800">CMP 연마로 수평 맞춘 윗면</text>
          <line x1="42" y1="138" x2="472" y2="138" stroke="#67e8f9" stroke-width="2" stroke-dasharray="6,3"/>
          <!-- Remaining silicon blocks (muted before 03층 ACT) -->
          <rect x="118" y="140" width="104" height="172" fill="#1e3a8a" opacity="0.45"/>
          <rect x="292" y="140" width="104" height="172" fill="#1e3a8a" opacity="0.45"/>
          <text x="170" y="232" text-anchor="middle" fill="#93c5fd" font-size="10.2" font-weight="700">남은 실리콘 땅</text>
          <text x="344" y="232" text-anchor="middle" fill="#93c5fd" font-size="10.2" font-weight="700">남은 실리콘 땅</text>
          <!-- NEW: 3 ISO oxide trenches + glowing cyan SiN Liner -->
          <rect x="42" y="140" width="74" height="174" fill="#0284c7" opacity="0.90"/>
          <rect x="224" y="140" width="66" height="174" fill="#0284c7" opacity="0.90"/>
          <rect x="398" y="140" width="74" height="174" fill="#0284c7" opacity="0.90"/>
          <path d="M 116 140 L 116 314 L 44 314" fill="none" stroke="#22d3ee" stroke-width="4.8" filter="url(#gCyan)"/>
          <path d="M 224 140 L 224 314 L 290 314 L 290 140" fill="none" stroke="#22d3ee" stroke-width="4.8" filter="url(#gCyan)"/>
          <path d="M 398 140 L 398 314 L 470 314" fill="none" stroke="#22d3ee" stroke-width="4.8" filter="url(#gCyan)"/>
          <text x="78" y="226" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">ISO</text>
          <text x="257" y="220" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">ISO 방수벽</text>
          <text x="257" y="238" text-anchor="middle" fill="#e0f2fe" font-size="9.8" font-weight="700">(유리막 SiO₂)</text>
          <text x="435" y="226" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">ISO</text>
          <!-- Dimmed 01층 SUB -->
          <rect x="42" y="316" width="430" height="86" rx="4" fill="#334155" opacity="0.52"/>
          <text x="225" y="364" text-anchor="middle" fill="#94a3b8" font-size="11.5" font-weight="700">01층 · P-Si 기판 (기존 층 · 흐리게 표시)</text>
        """
        callouts = [
            (426, 138, "#67e8f9", "⚙️ CMP 수평면", "사포(CMP)로 갈아 높이를 맞춘 평탄 기준면", [
                "도랑에 유리막을 넘치게 부은 뒤 윗면을 평평하게 갈아낸 선입니다.",
                "미리 깔아둔 질화막(Pad SiN)이 연마 스토퍼 역할을 해 실리콘을 보호합니다.",
            ]),
            (398, 198, "#22d3ee", "💎 NIT 퍼니스", "도랑 내벽 완충 시트 (ISO Wall SiN Liner)", [
                "유리(SiO₂)와 실리콘은 열팽창률이 달라 고온에서 실리콘이 찌그러집니다.",
                "KE 퍼니스로 얇은 질화막 시트를 먼저 발라 열응력과 산소 침투를 막습니다!",
            ]),
            (442, 262, "#38bdf8", "🧱 칸막이 벽", "옆집 누전 차단 방수벽 (ISO 산화막 · SiO₂)", [
                "실리콘 땅을 약 250nm 깊이로 파고 전기 안 통하는 유리 성분을 채운 벽입니다.",
                "이 방수벽이 먼저 서야 옆집 스위치를 켤 때 우리 집 전기가 안 섞입니다.",
            ]),
            (416, 360, "#64748b", "📐 층 누적 확인", "지하까지 단단히 박힌 01층 암반 결합부", [
                "이미 완성된 아래층(01층 기판)은 설계도처럼 반투명하게 깔립니다.",
                "방수벽이 01층 암반 깊숙이 박혀 있어 땅속으로 돌아가는 누전도 막습니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "02층 · ISO (옆집과 전기가 절대 안 섞이게 막는 땅속 방수 칸막이벽)",
            "#38bdf8",
            scene,
            callouts,
            "땅에 도랑을 파고 💎 KE 퍼니스 SiN Liner 완충 시트를 바른 뒤 유리 절연막(SiO₂)으로 칸막이 완성",
        )

    if floor_no == 3:
        scene = """
          <!-- Top-down 6F2 bird's-eye mini inset -->
          <rect x="52" y="54" width="408" height="84" rx="8" fill="rgba(15,23,42,0.92)" stroke="#60a5fa" stroke-width="1.4"/>
          <text x="214" y="74" text-anchor="middle" fill="#93c5fd" font-size="10.5" font-weight="800">위에서 내려다본 평면: 6F² 대각선 실리콘 섬</text>
          <rect x="92" y="96" width="118" height="18" rx="9" fill="#3b82f6" stroke="#22d3ee" stroke-width="2.5" transform="rotate(-13 151 105)"/>
          <rect x="248" y="96" width="118" height="18" rx="9" fill="#3b82f6" stroke="#22d3ee" stroke-width="2.5" transform="rotate(-13 307 105)"/>
          <!-- Cross-section below -->
          <rect x="42" y="182" width="74" height="150" fill="#0369a1" opacity="0.30"/>
          <rect x="224" y="182" width="66" height="150" fill="#0369a1" opacity="0.30"/>
          <rect x="398" y="182" width="74" height="150" fill="#0369a1" opacity="0.30"/>
          <text x="257" y="262" text-anchor="middle" fill="#7dd3fc" font-size="9.5" font-weight="700" opacity="0.8">02층 ISO</text>
          <!-- NEW: Vivid ACT islands + top n+ doped layer -->
          <rect x="118" y="224" width="104" height="108" rx="2" fill="#2563eb" stroke="#60a5fa" stroke-width="1.6"/>
          <rect x="118" y="182" width="104" height="42" rx="2" fill="#38bdf8"/>
          <rect x="292" y="224" width="104" height="108" rx="2" fill="#2563eb" stroke="#60a5fa" stroke-width="1.6"/>
          <rect x="292" y="182" width="104" height="42" rx="2" fill="#38bdf8"/>
          <text x="170" y="208" text-anchor="middle" fill="#082f49" font-size="10.8" font-weight="900">n+ 도핑 (인 P)</text>
          <text x="170" y="278" text-anchor="middle" fill="#ffffff" font-size="12.5" font-weight="900">ACT 밸브 몸통</text>
          <text x="170" y="297" text-anchor="middle" fill="#dbeafe" font-size="9.6" font-weight="700">(트랜지스터 1T)</text>
          <text x="336" y="208" text-anchor="middle" fill="#082f49" font-size="10.5" font-weight="900">n+ 도핑</text>
          <text x="336" y="278" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">ACT 몸통</text>
          <rect x="42" y="334" width="430" height="68" rx="4" fill="#334155" opacity="0.45"/>
          <text x="225" y="373" text-anchor="middle" fill="#94a3b8" font-size="11" font-weight="700">01층 · P-Si 기판 (기존 층)</text>
        """
        callouts = [
            (378, 98, "#22d3ee", "💎 NIT 퍼니스", "6F² 대각선 배치 & SPT SiN 초미세 분할 자", [
                "타일 6장(6F²) 안에 밸브를 꽉 채우려 섬을 약 15° 대각선으로 눕혔습니다.",
                "너무 가늘어 빛만으론 못 그리고 퍼니스 질화막 자(SPT)를 덧대 깎아냅니다.",
            ]),
            (384, 202, "#38bdf8", "⚡ 인(P) 도핑", "상부 전기 콘센트 층 (n+ Source / Drain 도핑)", [
                "순수 실리콘은 전기가 안 통하므로 윗부분에만 인(P) 알갱이를 심었습니다.",
                "나중에 위에서 내려올 수도관(BLC)과 물탱크 관(SNC1)이 꽂힐 자리입니다.",
            ]),
            (384, 276, "#3b82f6", "🚰 밸브 1T 본체", "수도꼭지 밸브 몸통 (ACT p-Body 실리콘 섬)", [
                "02층 방수벽(ISO) 사이에 섬처럼 남은 실리콘 기둥으로 밸브 본체입니다.",
                "평소엔 잠겨 있다가 04층 스위치(BG)에 전압이 걸릴 때만 물길을 엽니다.",
            ]),
            (436, 308, "#0284c7", "🏠 1섬 = 2집 공유", "02층 ISO 방수벽으로 둘러싸인 독립 섬 구조", [
                "섬 1개의 정중앙은 공동 수도관 입구, 양쪽 끝은 두 집의 물탱크 입구입니다.",
                "두 집이 섬 하나를 사이좋게 나눠 써서 칩 면적을 25%나 절약합니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "03층 · ACT (방수벽 사이에 섬처럼 솟은 6F² 대각선 수도꼭지 밸브 몸통)",
            "#3b82f6",
            scene,
            callouts,
            "💎 SPT SiN 스페이서로 대각선 섬을 정밀 가공하고 윗면에 인(P)을 도핑해 밸브 몸통(1T) 완성",
        )

    if floor_no == 4:
        scene = """
          <text x="235" y="108" text-anchor="middle" fill="#fcd34d" font-size="11.2" font-weight="800">땅 위로 안 튀어나오게 실리콘 섬 속으로 100% 매립!</text>
          <line x1="42" y1="134" x2="472" y2="134" stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="6,3"/>
          <!-- Muted 03층 ACT island cut along its length -->
          <rect x="56" y="246" width="402" height="92" fill="#1d4ed8" opacity="0.58"/>
          <rect x="56" y="136" width="88" height="112" fill="#2563eb" opacity="0.58"/>
          <rect x="218" y="136" width="78" height="112" fill="#2563eb" opacity="0.58"/>
          <rect x="370" y="136" width="88" height="112" fill="#2563eb" opacity="0.58"/>
          <text x="100" y="186" text-anchor="middle" fill="#bfdbfe" font-size="9.8" font-weight="800">ACT 양끝</text>
          <text x="257" y="186" text-anchor="middle" fill="#bfdbfe" font-size="9.8" font-weight="800">ACT 중앙</text>
          <!-- U-shaped Saddle-Fin channel paths -->
          <path d="M 118 238 Q 181 326 244 238" fill="none" stroke="#fde047" stroke-width="2.6" stroke-dasharray="5,3"/>
          <path d="M 272 238 Q 334 326 396 238" fill="none" stroke="#fde047" stroke-width="2.6" stroke-dasharray="5,3"/>
          <text x="181" y="322" text-anchor="middle" fill="#fef08a" font-size="10" font-weight="800">U자 우회 물길</text>

          <!-- NEW: Two 4-layer Buried Gate (BG) trenches -->
          <!-- Left BG -->
          <rect x="144" y="136" width="74" height="134" rx="3" fill="#fef08a" opacity="0.78"/>
          <rect x="152" y="218" width="58" height="44" fill="url(#wG)"/>
          <rect x="152" y="178" width="58" height="40" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="147" y="136" width="68" height="42" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="181" y="245" text-anchor="middle" fill="#1c1917" font-size="10" font-weight="900">W / Mo</text>
          <text x="181" y="203" text-anchor="middle" fill="#ffffff" font-size="9.8" font-weight="800">🟣 Poly</text>
          <text x="181" y="161" text-anchor="middle" fill="#083344" font-size="9.8" font-weight="900">💎 SiN Cap</text>
          <!-- Right BG -->
          <rect x="296" y="136" width="74" height="134" rx="3" fill="#fef08a" opacity="0.78"/>
          <rect x="304" y="218" width="58" height="44" fill="url(#wG)"/>
          <rect x="304" y="178" width="58" height="40" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="299" y="136" width="68" height="42" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="326" y="245" text-anchor="middle" fill="#1c1917" font-size="9.6" font-weight="900">W/Mo</text>
          <text x="326" y="203" text-anchor="middle" fill="#ffffff" font-size="9.4" font-weight="800">Poly</text>
          <text x="326" y="161" text-anchor="middle" fill="#083344" font-size="9.4" font-weight="900">SiN</text>

          <rect x="42" y="340" width="430" height="62" rx="4" fill="#334155" opacity="0.40"/>
          <text x="225" y="376" text-anchor="middle" fill="#94a3b8" font-size="11" font-weight="700">01층 · P-Si 기판 (기존 층)</text>
        """
        callouts = [
            (363, 156, "#22d3ee", "💎 NIT 퍼니스", "맨홀 강철 뚜껑 (BG Flush SiN Cap)", [
                "스위치를 땅속에 묻은 뒤 땅 표면과 똑같은 높이로 덮은 질화막 뚜껑입니다.",
                "바로 위 파이프(BLC·SNC)를 뚫을 때 스위치 금속이 노출돼 합선되는 걸 막습니다!",
            ]),
            (358, 198, "#f472b6", "🟣 POLY 퍼니스", "누수 완화 완충층 (상부 Low-GIDL Poly)", [
                "금속만 채우면 전기장이 너무 세서 밸브를 잠가도 물이 샙니다(GIDL 누설).",
                "KE 퍼니스로 부드러운 폴리실리콘을 금속 위에 얹어 전기장 충격을 흡수합니다.",
            ]),
            (358, 242, "#fbbf24", "⚡ 워드라인 WL", "고속 스위치 본체 & 절연막 (하부 W/Mo + Gate Ox)", [
                "수천 개 밸브를 동시에 열고 닫는 가로 방향 스위치 레버(워드라인)입니다.",
                "저항 낮은 금속을 바닥에 깔고 노란 얇은 절연막으로 실리콘과 분리합니다.",
            ]),
            (356, 304, "#fde047", "🌊 누설 방어", "땅속 U자 우회 물길 (Saddle-Fin 채널 효과)", [
                "스위치가 땅속에 박힌 덕분에 전기가 직선이 아닌 U자 곡선으로 돌아 흐릅니다.",
                "좁은 땅에서도 잠금 물길이 2배 길어져 데이터 보존 시간(tREF)이 대폭 늘어나죠!",
            ]),
        ]
        return _annotated_floor_svg(
            "04층 · BG (땅 위로 안 튀어나오게 실리콘 땅속에 파묻은 4층 스위치 레버 · WL)",
            "#fbbf24",
            scene,
            callouts,
            "하부 고속 금속(W/Mo) + 🟣 퍼니스 누수완화 Poly + 💎 퍼니스 맨홀 뚜껑(Flush SiN Cap) 4층 매립",
        )

    if floor_no == 5:
        scene = """
          <text x="257" y="92" text-anchor="middle" fill="#fda4af" font-size="11.2" font-weight="800">(06층 수도관 GBL을 올리기 전, 중앙 연결 기둥부터 단독 시공!)</text>
          <!-- Muted ILD oxide on left and right -->
          <rect x="52" y="126" width="164" height="128" rx="3" fill="rgba(148,163,184,0.13)" stroke="rgba(148,163,184,0.25)"/>
          <rect x="298" y="126" width="164" height="128" rx="3" fill="rgba(148,163,184,0.13)" stroke="rgba(148,163,184,0.25)"/>
          <text x="134" y="194" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="700">층간 절연 유리막</text>
          <!-- NEW: Center BLC plug + Sidewall SiN Liner -->
          <rect x="222" y="148" width="70" height="106" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="222" y="126" width="70" height="22" fill="#fda4af"/>
          <line x1="218" y1="126" x2="218" y2="254" stroke="#22d3ee" stroke-width="5.2" filter="url(#gCyan)"/>
          <line x1="296" y1="126" x2="296" y2="254" stroke="#22d3ee" stroke-width="5.2" filter="url(#gCyan)"/>
          <text x="257" y="198" text-anchor="middle" fill="#ffffff" font-size="12.5" font-weight="900">🟣 BLC</text>
          <text x="257" y="216" text-anchor="middle" fill="#fce7f3" font-size="9.6" font-weight="700">(Poly / SiP)</text>

          <!-- Muted lower 01~04층 -->
          <rect x="52" y="254" width="410" height="92" fill="#1e3a8a" opacity="0.48"/>
          <rect x="218" y="254" width="78" height="34" fill="#38bdf8" opacity="0.65"/>
          <rect x="146" y="254" width="66" height="58" fill="#b45309" opacity="0.45"/>
          <rect x="302" y="254" width="66" height="58" fill="#b45309" opacity="0.45"/>
          <text x="179" y="288" text-anchor="middle" fill="#cbd5e1" font-size="9.5" font-weight="700">04층 BG</text>
          <text x="335" y="288" text-anchor="middle" fill="#cbd5e1" font-size="9.5" font-weight="700">04층 BG</text>
          <text x="257" y="275" text-anchor="middle" fill="#082f49" font-size="9.2" font-weight="900">ACT 중앙 n+</text>
          <rect x="42" y="348" width="430" height="54" rx="4" fill="#334155" opacity="0.38"/>
          <text x="225" y="380" text-anchor="middle" fill="#94a3b8" font-size="10.8" font-weight="700">01~04층 기초·밸브 완공 상태 (기존 층)</text>
        """
        callouts = [
            (286, 136, "#fda4af", "⚙️ 상단 접합면", "다음 층 수도관(GBL)이 올라탈 수평 금속 접점", [
                "바로 다음 06층에서 깔릴 메인 수도관(GBL) 바닥이 맞닿을 윗면입니다.",
                "접촉 저항을 줄이려 윗면에 얇은 오믹 금속층을 얹고 평평하게 다듬습니다.",
            ]),
            (296, 182, "#22d3ee", "💎 NIT 퍼니스", "파이프 외벽 절연 테이프 (BLC 측벽 SiN Liner)", [
                "중앙 파이프(BLC) 바로 양옆 몇 나노미터 옆에 물탱크 관(SNC1)이 뚫립니다.",
                "초박막 질화막 테이프로 외벽을 감싸 옆 기둥과의 누전·합선을 원천 차단합니다!",
            ]),
            (274, 224, "#f472b6", "🟣 POLY 퍼니스", "도핑 폴리실리콘 완충 플러그 (BLC Poly / SiP)", [
                "실리콘 땅에 딱딱한 금속을 바로 박으면 땅이 상처 나고 전기가 튕깁니다.",
                "땅과 같은 성분인 인(P) 도핑 폴리실리콘을 KE 퍼니스로 채워 부드럽게 잇습니다.",
            ]),
            (286, 271, "#38bdf8", "🏠 2집 공동현관", "양쪽 두 셀이 함께 쓰는 공동 현관 (03층 ACT 중앙)", [
                "대각선 섬(ACT) 정중앙에 꽂혀 왼쪽 집과 오른쪽 집이 이 파이프 1개를 공유합니다.",
                "파이프 개수를 절반으로 줄여 6F² 초고밀도 집적을 달성한 핵심 구조입니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "05층 · BLC (땅속 밸브 중앙 입구에서 위로 뽑아 올린 직결 엘보 파이프)",
            "#fb7185",
            scene,
            callouts,
            "💎 측벽 SiN Liner 절연 테이프를 두르고 🟣 KE 퍼니스 도핑 Poly/SiP 완충 기둥을 단독 시공",
        )

    if floor_no == 6:
        scene = """
          <!-- NEW: GBL + SAC SiN Cap + NAN Air-Gap + Sealing SiN -->
          <rect x="150" y="86" width="46" height="164" rx="6" fill="rgba(103,232,249,0.15)" stroke="#22d3ee" stroke-width="3.4" filter="url(#gCyan)"/>
          <rect x="318" y="86" width="46" height="164" rx="6" fill="rgba(103,232,249,0.15)" stroke="#22d3ee" stroke-width="3.4" filter="url(#gCyan)"/>
          <rect x="146" y="74" width="54" height="14" rx="3" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="314" y="74" width="54" height="14" rx="3" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="173" y="164" text-anchor="middle" fill="#67e8f9" font-size="10" font-weight="900">NAN</text>
          <text x="173" y="180" text-anchor="middle" fill="#e0f2fe" font-size="9.2" font-weight="700">빈 공기</text>
          <text x="341" y="164" text-anchor="middle" fill="#67e8f9" font-size="10" font-weight="900">NAN</text>
          <text x="341" y="180" text-anchor="middle" fill="#e0f2fe" font-size="9.2" font-weight="700">빈 공기</text>

          <rect x="202" y="168" width="110" height="82" rx="3" fill="#ef4444"/>
          <rect x="202" y="82" width="110" height="86" rx="4" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="257" y="124" text-anchor="middle" fill="#083344" font-size="11.5" font-weight="900">💎 SAC SiN</text>
          <text x="257" y="142" text-anchor="middle" fill="#083344" font-size="10.2" font-weight="800">(방탄 헬멧)</text>
          <text x="257" y="210" text-anchor="middle" fill="#ffffff" font-size="12.5" font-weight="900">GBL 수도관</text>
          <text x="257" y="228" text-anchor="middle" fill="#fee2e2" font-size="9.8" font-weight="700">(W / Mo 금속)</text>

          <!-- Muted 01~05층 below -->
          <rect x="228" y="252" width="58" height="62" fill="#be185d" opacity="0.45"/>
          <text x="257" y="288" text-anchor="middle" fill="#fbcfe8" font-size="9.8" font-weight="700">05층 BLC</text>
          <rect x="52" y="314" width="410" height="44" fill="#1e3a8a" opacity="0.42"/>
          <rect x="42" y="358" width="430" height="44" rx="4" fill="#334155" opacity="0.36"/>
          <text x="225" y="385" text-anchor="middle" fill="#94a3b8" font-size="10.6" font-weight="700">01~05층 기초·밸브·BLC (기존 층)</text>
        """
        callouts = [
            (364, 81, "#67e8f9", "💎 NIT 퍼니스", "공기터널 상단 밀봉 뚜껑 (Air-Gap Sealing SiN)", [
                "중간 희생 유리막을 빼내 빈 공기층을 만든 직후 맨 위 입구만 막은 뚜껑입니다.",
                "뒤이어 들어올 금속 가스나 세정액이 빈 공기 터널 속으로 새는 걸 봉쇄합니다!",
            ]),
            (306, 124, "#22d3ee", "💎 NIT 퍼니스", "두꺼운 식각 방탄헬멧 (GBL SAC SiN Cap)", [
                "수도관 금속보다 오히려 더 두껍게 씌워 놓는 단단한 퍼니스 질화막 헬멧입니다.",
                "다음 07층 구멍을 위에서 뚫을 때 드릴이 빗나가도 수도관이 깎이지 않게 지킵니다.",
            ]),
            (362, 174, "#38bdf8", "💎 NIT 퍼니스", "보온병 진공 단열벽 (NAN: 질화막-빈공기-질화막)", [
                "수도관 양옆에 고체 대신 '빈 공기(유전율 k≈1.0)'를 가둔 이중 질화막 벽입니다.",
                "옆 배관과의 전기 간섭(기생용량 C_BL)을 극소화해 미세한 0·1 신호를 살려냅니다.",
            ]),
            (306, 214, "#ef4444", "⚡ 비트라인 BL", "초고속 데이터 메인 수도관 (GBL · W / Mo 금속)", [
                "05층 BLC 바로 위에 올라타 수천 개 물탱크의 데이터를 센서까지 실어 나릅니다.",
                "셀 비트라인과 주변 제어실 스위치를 통합 제작(GBL)해 단차와 공정을 줄입니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "06층 · GBL / BL (데이터를 실어 나르는 메인 수도관 + 방탄헬멧 + 공기단열벽)",
            "#ef4444",
            scene,
            callouts,
            "저저항 금속 수도관 위에 💎 SAC SiN 방탄헬멧을 씌우고 양옆은 💎 NAN 빈 공기 단열벽으로 감싸 완성",
        )

    if floor_no == 7:
        scene = """
          <!-- Muted 06층 GBL pillars forming narrow valleys -->
          <rect x="42" y="106" width="56" height="222" rx="3" fill="#475569" opacity="0.38"/>
          <rect x="216" y="188" width="82" height="140" rx="3" fill="#ef4444" opacity="0.34"/>
          <rect x="216" y="106" width="82" height="82" rx="3" fill="#0891b2" opacity="0.42"/>
          <rect x="416" y="106" width="56" height="222" rx="3" fill="#475569" opacity="0.38"/>
          <text x="257" y="150" text-anchor="middle" fill="#cbd5e1" font-size="9.8" font-weight="800">06층 GBL</text>
          <text x="257" y="166" text-anchor="middle" fill="#94a3b8" font-size="8.8" font-weight="700">(헬멧 가이드)</text>

          <!-- Empty upper holes (reserved for 09층 SNC2!) -->
          <rect x="108" y="108" width="96" height="104" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5,4"/>
          <rect x="310" y="108" width="96" height="104" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5,4"/>
          <text x="156" y="158" text-anchor="middle" fill="#94a3b8" font-size="9.8" font-weight="700">위쪽 절반은</text>
          <text x="156" y="174" text-anchor="middle" fill="#94a3b8" font-size="9.8" font-weight="700">아직 빈 구멍!</text>
          <text x="350" y="158" text-anchor="middle" fill="#94a3b8" font-size="9.5" font-weight="700">에치백으로</text>
          <text x="350" y="174" text-anchor="middle" fill="#94a3b8" font-size="9.5" font-weight="700">비워둔 윗공간</text>

          <!-- NEW: ONLY SNC1 lower half Poly/SiP! -->
          <rect x="108" y="214" width="96" height="114" rx="3" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="310" y="214" width="96" height="114" rx="3" fill="url(#polyG)" filter="url(#gMag)"/>
          <text x="156" y="268" text-anchor="middle" fill="#ffffff" font-size="13" font-weight="900">🟣 SNC1</text>
          <text x="156" y="288" text-anchor="middle" fill="#fce7f3" font-size="9.8" font-weight="700">(도핑 Poly/SiP)</text>
          <text x="350" y="268" text-anchor="middle" fill="#ffffff" font-size="12.5" font-weight="900">🟣 SNC1</text>
          <text x="350" y="288" text-anchor="middle" fill="#fce7f3" font-size="9.5" font-weight="700">(1단 완충관)</text>

          <!-- Muted 03층 ACT ends below -->
          <rect x="42" y="328" width="430" height="74" rx="4" fill="#1e3a8a" opacity="0.48"/>
          <rect x="108" y="328" width="96" height="24" fill="#38bdf8" opacity="0.62"/>
          <rect x="310" y="328" width="96" height="24" fill="#38bdf8" opacity="0.62"/>
          <text x="235" y="380" text-anchor="middle" fill="#93c5fd" font-size="10.8" font-weight="700">03층 ACT 양끝 (물탱크 쪽 입구 · 기존 층)</text>
        """
        callouts = [
            (294, 134, "#67e8f9", "🎯 SAC 자동조준", "방탄헬멧 사이로 저절로 조준된 골짜기 구멍", [
                "06층 수도관들이 두꺼운 질화막 헬멧을 쓰고 있어 위에서 파내도 안전합니다.",
                "헬멧 옆면을 타고 드릴이 미끄러지듯 안내되어 좁은 골짜기 바닥만 뚫립니다.",
            ]),
            (398, 162, "#94a3b8", "⚙️ 절반 비우기", "에치백(Etch-back)으로 비워둔 위쪽 절반 공간", [
                "처음엔 구멍 끝까지 폴리실리콘을 채운 뒤 위쪽 절반을 다시 파내 비워둡니다.",
                "이 윗자리는 09층에서 저항 낮은 고속 금속(SNC2)으로 채우기 위해 남겨둡니다.",
            ]),
            (398, 266, "#f472b6", "🟣 POLY 퍼니스", "1단 폴리실리콘 완충 파이프 (SNC1 · Poly/SiP)", [
                "KE 대용량 퍼니스로 인(P)이 섞인 폴리실리콘을 좁은 바닥까지 빈틈없이 채웁니다.",
                "한가운데 빈 기포(Seam/Void)가 안 생기게 저온 다단 증착하는 게 핵심 기술입니다!",
            ]),
            (378, 338, "#38bdf8", "🛡️ 누설 제로", "실리콘 땅이 다치지 않는 부드러운 바닥 접합면", [
                "땅에 쇠파이프(금속)를 바로 박으면 금속 가루가 스며들어 물탱크 물이 줄줄 샙니다.",
                "땅과 같은 성분인 폴리실리콘 쿠션(SNC1)을 먼저 끼워 데이터 보존력을 지킵니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "07층 · SNC1 (물탱크로 올라가는 2단 기둥 중 아랫절반 폴리실리콘 완충관)",
            "#c084fc",
            scene,
            callouts,
            "실리콘 땅 손상(tREF 누설)을 막기 위해 아랫절반만 🟣 KE 퍼니스 Doped Poly/SiP로 먼저 채움",
        )

    if floor_no == 8:
        scene = """
          <rect x="42" y="106" width="56" height="226" rx="3" fill="#475569" opacity="0.30"/>
          <rect x="216" y="106" width="82" height="226" rx="3" fill="#475569" opacity="0.34"/>
          <rect x="416" y="106" width="56" height="226" rx="3" fill="#475569" opacity="0.30"/>
          <text x="257" y="180" text-anchor="middle" fill="#94a3b8" font-size="9.5" font-weight="700">06층 GBL</text>
          <!-- Clean empty upper holes -->
          <rect x="108" y="108" width="96" height="92" fill="none" stroke="#7dd3fc" stroke-width="1.4" stroke-dasharray="5,3"/>
          <rect x="310" y="108" width="96" height="92" fill="none" stroke="#7dd3fc" stroke-width="1.4" stroke-dasharray="5,3"/>
          <text x="156" y="158" text-anchor="middle" fill="#7dd3fc" font-size="9.5" font-weight="700">세정 완료된 홀</text>
          <text x="350" y="158" text-anchor="middle" fill="#7dd3fc" font-size="9.5" font-weight="700">자연산화막 제거</text>

          <!-- NEW: Bright glowing Gold TiSi2 / TiN Ohmic Weld Ring -->
          <rect x="104" y="200" width="104" height="28" rx="4" fill="url(#wG)" stroke="#ffffff" stroke-width="1.8"/>
          <rect x="306" y="200" width="104" height="28" rx="4" fill="url(#wG)" stroke="#ffffff" stroke-width="1.8"/>
          <text x="156" y="218" text-anchor="middle" fill="#1c1917" font-size="10.5" font-weight="900">TiSi₂ 오믹 링</text>
          <text x="350" y="218" text-anchor="middle" fill="#1c1917" font-size="10.2" font-weight="900">TiSi₂ 용접 링</text>

          <!-- Muted 07층 SNC1 + 03층 ACT -->
          <rect x="108" y="230" width="96" height="102" rx="2" fill="#831843" opacity="0.50"/>
          <rect x="310" y="230" width="96" height="102" rx="2" fill="#831843" opacity="0.50"/>
          <text x="156" y="286" text-anchor="middle" fill="#f9a8d4" font-size="10.5" font-weight="700">07층 SNC1</text>
          <text x="350" y="286" text-anchor="middle" fill="#f9a8d4" font-size="10.5" font-weight="700">07층 SNC1</text>
          <rect x="42" y="334" width="430" height="68" rx="4" fill="#1e3a8a" opacity="0.40"/>
          <text x="235" y="374" text-anchor="middle" fill="#93c5fd" font-size="10.6" font-weight="700">01~07층 시공 완료 부분 (기존 층)</text>
        """
        callouts = [
            (398, 152, "#7dd3fc", "🧼 사전 세정", "공기 중 유리 녹(자연산화막)을 100% 벗겨낸 통로", [
                "실리콘(SNC1) 윗면은 공기만 스쳐도 얇은 절연 녹(자연산화막)이 즉시 낍니다.",
                "용접 링을 바르기 직전 이 녹을 원자 단위로 깨끗이 닦아내야 전기가 안 막힙니다.",
            ]),
            (402, 214, "#fde047", "⚡ 저항 1/10↓", "전기 잘 통하는 합금 용접 링 (TiSi₂ 오믹 계면층)", [
                "성질이 다른 실리콘(07층)과 금속(09층)을 그냥 맞대면 경계에서 전기가 튕깁니다.",
                "티타늄을 입히고 열을 가해 만든 이 합금 링(TiSi₂)이 두 재료를 매끄럽게 이어줍니다,",
                "기계 배관에서 이종 파이프 사이에 끼우는 '전도성 특수 플랜지'와 똑같은 역할입니다!",
            ]),
            (394, 282, "#f472b6", "🛡️ 침투 방어", "얇은 보호막(TiN)으로 지켜지는 아래층 07층 SNC1", [
                "용접 링 바로 위에는 얇고 치밀한 질화티타늄(TiN) 방어막도 함께 깔립니다.",
                "다음 09층에서 들어올 금속 증착 가스(WF₆ 불소 성분)가 아래 폴리실리콘을",
                "파먹어 구멍(웜홀 불량)을 내는 것을 든든하게 막아줍니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "08층 · TiSi₂ / TiN 오믹 계면층 (실리콘 관과 금속 관을 이어주는 전도성 용접 링)",
            "#fde047",
            scene,
            callouts,
            "07층 폴리실리콘(SNC1)과 09층 금속(SNC2) 사이 접촉 저항을 확 낮춰주는 초박막 합금 접착층",
        )

    if floor_no == 9:
        scene = """
          <!-- Fence SiN top callout structure -->
          <rect x="174" y="54" width="166" height="40" rx="6" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="257" y="79" text-anchor="middle" fill="#083344" font-size="11.2" font-weight="900">💎 SNC Fence SiN 칸막이</text>
          <line x1="196" y1="122" x2="220" y2="94" stroke="#22d3ee" stroke-width="1.8" stroke-dasharray="3,2"/>
          <line x1="318" y1="122" x2="294" y2="94" stroke="#22d3ee" stroke-width="1.8" stroke-dasharray="3,2"/>

          <!-- Muted GBL -->
          <rect x="42" y="122" width="56" height="214" rx="3" fill="#475569" opacity="0.30"/>
          <rect x="218" y="122" width="78" height="214" rx="3" fill="#475569" opacity="0.34"/>
          <rect x="416" y="122" width="56" height="214" rx="3" fill="#475569" opacity="0.30"/>
          <text x="257" y="216" text-anchor="middle" fill="#cbd5e1" font-size="9.5" font-weight="700">06층 GBL</text>

          <!-- NEW: SNC2 W/Mo + glowing Spacer SiN walls -->
          <rect x="112" y="122" width="88" height="106" rx="3" fill="#a855f7"/>
          <line x1="108" y1="122" x2="108" y2="228" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <line x1="204" y1="122" x2="204" y2="228" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <text x="156" y="172" text-anchor="middle" fill="#ffffff" font-size="12.5" font-weight="900">SNC2 (W)</text>
          <text x="156" y="191" text-anchor="middle" fill="#f3e8ff" font-size="9.6" font-weight="700">2단 고속금속</text>

          <rect x="314" y="122" width="88" height="106" rx="3" fill="#a855f7"/>
          <line x1="310" y1="122" x2="310" y2="228" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <line x1="406" y1="122" x2="406" y2="228" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <text x="352" y="172" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">SNC2 (W)</text>
          <text x="352" y="191" text-anchor="middle" fill="#f3e8ff" font-size="9.4" font-weight="700">고속 금속관</text>

          <!-- Muted 08층 TiSi2 + 07층 SNC1 + 03층 ACT -->
          <rect x="108" y="228" width="96" height="12" fill="#eab308" opacity="0.62"/>
          <rect x="310" y="228" width="96" height="12" fill="#eab308" opacity="0.62"/>
          <rect x="112" y="240" width="88" height="96" fill="#831843" opacity="0.42"/>
          <rect x="314" y="240" width="88" height="96" fill="#831843" opacity="0.42"/>
          <text x="156" y="292" text-anchor="middle" fill="#f9a8d4" font-size="10" font-weight="700">07층 SNC1</text>
          <text x="352" y="292" text-anchor="middle" fill="#f9a8d4" font-size="10" font-weight="700">07층 SNC1</text>
          <rect x="42" y="338" width="430" height="64" rx="4" fill="#1e3a8a" opacity="0.38"/>
          <text x="235" y="376" text-anchor="middle" fill="#93c5fd" font-size="10.6" font-weight="700">01~08층 시공 완료 부분 (기존 층)</text>
        """
        callouts = [
            (334, 74, "#22d3ee", "💎 NIT 퍼니스", "앞뒤 셀을 칸칸이 쪼개는 내력벽 (SNC Fence SiN)", [
                "수도관(GBL) 사이 골짜기는 원래 앞뒤로 길게 뚫린 하나의 긴 복도입니다.",
                "여기에 퍼니스 질화막 칸막이(Fence)를 세워 원룸처럼 집집마다 콘택을 나눕니다!",
            ]),
            (406, 154, "#67e8f9", "💎 NIT 퍼니스", "옆벽 보호 & 공기층 방어막 (SNC2 Spacer SiN)", [
                "바로 옆엔 06층 수도관의 얇은 빈 공기층(Air-Gap)이 아슬아슬하게 붙어 있습니다.",
                "저온 ALD 질화막 보호관을 먼저 둘러 금속 가스가 옆 공기층으로 새는 걸 막습니다.",
            ]),
            (388, 198, "#a855f7", "⚡ 고속 금속", "2단 저저항 고속 금속 파이프 (SNC2 · W / Mo)", [
                "기둥 전체를 폴리실리콘으로만 채우면 전기 마찰(저항)이 커서 속도가 느립니다.",
                "위쪽 절반을 전기가 쌩쌩 통하는 금속(텅스텐/몰리브덴)으로 바꿔 속도를 높입니다.",
            ]),
            (388, 286, "#c084fc", "🏆 2단 합체", "[완충 SNC1 + 용접 TiSi₂ + 고속 SNC2] 완성!", [
                "아래는 땅 보호용 실리콘(07층), 허리는 용접 링(08층), 위는 고속 금속(09층)!",
                "최신 SK하이닉스 DRAM이 데이터 보존력과 속도를 동시에 잡은 핵심 비결입니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "09층 · SNC2 고속 금속관 & Fence·Spacer SiN (2단 금속 파이프 + 사방 질화막 격리)",
            "#a855f7",
            scene,
            callouts,
            "위쪽 절반은 저저항 금속(W/Mo)으로 채우고 앞뒤·양옆은 💎 Fence & Spacer SiN으로 완벽 격리",
        )

    if floor_no == 10:
        scene = """
          <!-- NEW: Top continuous SN HARC ESL SiN waterproof sheet -->
          <rect x="42" y="88" width="430" height="22" rx="3" fill="#22d3ee" filter="url(#gCyan)"/>
          <text x="220" y="103" text-anchor="middle" fill="#083344" font-size="10.5" font-weight="900">💎 SN HARC ESL SiN (60층 공사 약품 방수 바닥판)</text>

          <!-- NEW: Staggered Honeycomb SNLP metal pads + LP Isolation Gap-fill SiN -->
          <rect x="42" y="110" width="430" height="82" fill="url(#nitG)" opacity="0.52"/>
          <rect x="196" y="112" width="122" height="80" rx="4" fill="url(#nitG)" filter="url(#gCyan)"/>
          <polygon points="66,112 194,112 182,192 98,192" fill="#e9d5ff" stroke="#ffffff" stroke-width="1.8"/>
          <polygon points="320,112 448,112 416,192 332,192" fill="#e9d5ff" stroke="#ffffff" stroke-width="1.8"/>
          <text x="134" y="150" text-anchor="middle" fill="#3b0764" font-size="12" font-weight="900">SNLP 받침판</text>
          <text x="134" y="168" text-anchor="middle" fill="#581c87" font-size="9.5" font-weight="700">(벌집 자리 이동)</text>
          <text x="378" y="150" text-anchor="middle" fill="#3b0764" font-size="11.5" font-weight="900">SNLP 패드</text>
          <text x="257" y="156" text-anchor="middle" fill="#083344" font-size="10.8" font-weight="900">💎 LP Iso SiN</text>

          <!-- Muted lower 01~09층 (SNC2 -> SNC1 -> ACT) -->
          <rect x="112" y="192" width="76" height="72" fill="#6b21a8" opacity="0.44"/>
          <rect x="326" y="192" width="76" height="72" fill="#6b21a8" opacity="0.44"/>
          <text x="150" y="232" text-anchor="middle" fill="#d8b4fe" font-size="9.8" font-weight="700">09층 SNC2</text>
          <text x="364" y="232" text-anchor="middle" fill="#d8b4fe" font-size="9.8" font-weight="700">09층 SNC2</text>
          <rect x="218" y="192" width="78" height="148" fill="#475569" opacity="0.30"/>
          <rect x="112" y="264" width="76" height="76" fill="#831843" opacity="0.35"/>
          <rect x="326" y="264" width="76" height="76" fill="#831843" opacity="0.35"/>
          <rect x="42" y="340" width="430" height="62" rx="4" fill="#1e3a8a" opacity="0.35"/>
          <text x="235" y="376" text-anchor="middle" fill="#93c5fd" font-size="10.6" font-weight="700">01~09층 하부 밸브·배관·2단 콘택 (기존 층)</text>
        """
        callouts = [
            (434, 99, "#22d3ee", "💎 NIT 퍼니스", "60층 공사 약품 방수 바닥판 (SN HARC ESL SiN)", [
                "맨 위를 빈틈없이 덮고 있는 치밀한 퍼니스 질화막 방수 시트(식각정지막)입니다.",
                "위에서 60층 구멍을 뚫고 불산으로 거푸집을 녹일 때 지하(1~9층)를 완벽 보호합니다!",
            ]),
            (422, 148, "#e9d5ff", "🎯 벌집 재배치", "중심을 살짝 옆으로 옮겨 넓힌 받침판 (SNLP)", [
                "아래 대각선 섬에서 올라온 기둥(SNC2) 위에서 자리를 옆으로 옮겨 넓혀줍니다.",
                "덕분에 위층 60층 물탱크들을 가장 촘촘하고 안 쓰러지는 '벌집 대형'으로 세웁니다.",
            ]),
            (312, 156, "#67e8f9", "💎 NIT 퍼니스", "패드 사이 에폭시 절연 줄눈 (LP Isolation SiN)", [
                "EUV 빛으로 금속판을 깎아 패드들을 나눈 뒤 사이 깊은 홈을 메운 질화막입니다.",
                "기포(Seam) 하나 없이 꽉 채워야 옆집 받침판끼리 전기가 새는 불량을 막습니다.",
            ]),
            (388, 228, "#a855f7", "⚙️ 정렬 여유", "위층 60층 드릴 오차를 받아주는 넉넉한 착륙장", [
                "받침판(SNLP)이 징검다리처럼 넓게 받쳐 주므로, 다음 11층의 깊은 바늘구멍이",
                "몇 나노미터 비껴 뚫려도 안전하게 전기 연결이 유지되어 수율을 높여줍니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "10층 · SNLP 벌집 받침판 & LP Iso / ESL SiN (물탱크 착륙 패드 + 방수 바닥판)",
            "#d8b4fe",
            scene,
            callouts,
            "60층 물탱크를 벌집 배열로 정돈할 금속 받침판(SNLP)을 깔고 💎 줄눈·방수 바닥판 SiN으로 밀봉",
        )

    if floor_no == 11:
        scene = """
          <!-- NEW: Tall 60-story Mold Oxide + 3 glowing Supporter SiN beams + 3 drilled HARC holes -->
          <rect x="46" y="62" width="422" height="292" rx="5" fill="rgba(56,189,248,0.16)" stroke="rgba(148,163,184,0.38)"/>
          <rect x="46" y="70" width="422" height="16" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="46" y="172" width="422" height="16" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="46" y="272" width="422" height="16" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="184" y="130" text-anchor="middle" fill="#e2e8f0" font-size="10.5" font-weight="800">임시 유리 거푸집</text>
          <text x="184" y="147" text-anchor="middle" fill="#94a3b8" font-size="9.5" font-weight="700">(Mold 산화막 · SiO₂)</text>
          <text x="184" y="226" text-anchor="middle" fill="#67e8f9" font-size="10" font-weight="800">💎 중층 Supporter</text>

          <!-- 3 Drilled 60:1 HARC empty holes -->
          <rect x="92" y="60" width="46" height="296" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.6" stroke-dasharray="5,3"/>
          <rect x="234" y="60" width="46" height="296" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.6" stroke-dasharray="5,3"/>
          <rect x="376" y="60" width="46" height="296" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.6" stroke-dasharray="5,3"/>
          <text x="115" y="210" text-anchor="middle" fill="#7dd3fc" font-size="10.2" font-weight="900">60:1</text>
          <text x="115" y="228" text-anchor="middle" fill="#7dd3fc" font-size="9.2" font-weight="700">뚫린 홀</text>
          <text x="257" y="210" text-anchor="middle" fill="#7dd3fc" font-size="10.2" font-weight="900">60:1</text>
          <text x="257" y="228" text-anchor="middle" fill="#7dd3fc" font-size="9.2" font-weight="700">빈 구멍</text>

          <!-- Muted 10층 SNLP + ESL base -->
          <rect x="42" y="354" width="430" height="48" rx="4" fill="#164e63" opacity="0.58"/>
          <rect x="78" y="354" width="74" height="32" rx="4" fill="#c084fc" opacity="0.70"/>
          <rect x="220" y="354" width="74" height="32" rx="4" fill="#c084fc" opacity="0.70"/>
          <rect x="362" y="354" width="74" height="32" rx="4" fill="#c084fc" opacity="0.70"/>
          <text x="257" y="375" text-anchor="middle" fill="#ffffff" font-size="9.5" font-weight="800">10층 SNLP</text>
        """
        callouts = [
            (448, 78, "#22d3ee", "💎 NIT 퍼니스", "상·중·하 3단 철골 버팀망 (3-Tier Supporter SiN)", [
                "20층·40층·60층 높이에 샌드위치처럼 끼워 넣는 '약품에 안 녹는 질화막 망'입니다.",
                "나중에 거푸집을 녹여 없애도 60층 물탱크들이 안 쓰러지게 허리를 꽉 잡아줍니다!",
            ]),
            (334, 134, "#93c5fd", "🏗️ 임시 거푸집", "나중에 녹여 빼낼 60층 유리 거푸집 (Mold 산화막)", [
                "허공에 바로 가느다란 60층 기둥을 세울 수 없어 먼저 쌓는 임시 시멘트(유리막)입니다.",
                "다음 12층에서 물탱크 금속을 채운 직후 불산(HF) 약품으로 싹 녹여 없앱니다.",
            ]),
            (399, 224, "#38bdf8", "🎯 60:1 드릴", "바늘구멍 초고층 수직 드릴링 (HARC 식각 홀)", [
                "입구 지름 대비 깊이가 60배 넘는 초고난도 수직 구멍을 플라즈마로 뚫은 자리입니다.",
                "구멍이 옆으로 휘거나(Bowing) 덜 뚫리면(Not-Open) 치명적 불량이 나는 난코스입니다.",
            ]),
            (399, 366, "#d8b4fe", "⚡ 바닥 착륙", "구멍 맨 바닥에 정확히 노출된 10층 SNLP 받침판", [
                "10층 방수 바닥판(ESL SiN)에서 멈춘 뒤 마지막에 살짝 뚫어 SNLP 금속만 드러냅니다.",
                "이제 이 깊은 구멍에 금속을 채우면 지하 밸브와 지상 60층 물탱크가 직결됩니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "11층 · 60층 임시 거푸집(Mold) & 3단 Supporter SiN (초고층 비계 쌓고 바늘구멍 뚫기)",
            "#2dd4bf",
            scene,
            callouts,
            "유리 거푸집(Mold) 사이에 💎 3단 질화막 철골망(Supporter)을 끼워 높이 쌓고 60:1 수직 구멍 타공",
        )

    if floor_no == 12:
        scene = """
          <!-- Muted 3-Tier Supporter beams holding pillars in open air after Mold oxide is dissolved! -->
          <rect x="46" y="74" width="422" height="12" fill="#0891b2" opacity="0.65"/>
          <rect x="46" y="176" width="422" height="12" fill="#0891b2" opacity="0.65"/>
          <rect x="46" y="276" width="422" height="12" fill="#0891b2" opacity="0.65"/>
          <text x="186" y="226" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="800">거푸집을 싹 녹여낸</text>
          <text x="186" y="243" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="800">빈 허공 (Open Air)</text>

          <!-- NEW: 3 Standing Emerald SN (TiN) Pillars! -->
          <rect x="92" y="64" width="46" height="292" rx="4" fill="url(#snG)" stroke="#6ee7b7" stroke-width="2"/>
          <rect x="234" y="64" width="46" height="292" rx="4" fill="url(#snG)" stroke="#6ee7b7" stroke-width="2"/>
          <rect x="376" y="64" width="46" height="292" rx="4" fill="url(#snG)" stroke="#6ee7b7" stroke-width="2"/>
          <text x="115" y="216" text-anchor="middle" fill="#022c22" font-size="13.5" font-weight="900">SN</text>
          <text x="115" y="234" text-anchor="middle" fill="#064e3b" font-size="9.5" font-weight="800">(TiN)</text>
          <text x="257" y="216" text-anchor="middle" fill="#022c22" font-size="13.5" font-weight="900">SN</text>
          <text x="257" y="234" text-anchor="middle" fill="#064e3b" font-size="9.5" font-weight="800">물탱크</text>
          <text x="399" y="152" text-anchor="middle" fill="#022c22" font-size="13" font-weight="900">SN</text>

          <!-- Muted 10층 SNLP base -->
          <rect x="42" y="356" width="430" height="46" rx="4" fill="#164e63" opacity="0.48"/>
          <rect x="78" y="356" width="74" height="30" rx="4" fill="#a855f7" opacity="0.58"/>
          <rect x="220" y="356" width="74" height="30" rx="4" fill="#a855f7" opacity="0.58"/>
          <rect x="362" y="356" width="74" height="30" rx="4" fill="#a855f7" opacity="0.58"/>
          <text x="257" y="376" text-anchor="middle" fill="#e9d5ff" font-size="9.5" font-weight="700">10층 SNLP</text>
        """
        callouts = [
            (448, 80, "#22d3ee", "🛡️ 도미노 방지", "기둥 쓰러짐(Leaning)을 막아낸 3단 Supporter 망", [
                "거푸집을 녹인 뒤 세정액이 마를 때 물방울 표면장력이 기둥들을 세게 잡아당깁니다.",
                "11층에서 심어둔 3단 질화막 그물망이 어깨와 허리를 붙잡아 도미노 붕괴를 막습니다!",
            ]),
            (402, 148, "#34d399", "🔋 물탱크 1C", "0과 1(전하)을 담는 60층 물탱크 본체 (SN · TiN)", [
                "바닥 땅이 좁아진 대신 하늘로 60층 높게 세워 저장 면적(용량 Cs)을 확보한 그릇입니다.",
                "전하(물)가 차 있으면 '1', 비어 있으면 '0'을 기억하는 DRAM 셀의 심장부입니다.",
            ]),
            (330, 232, "#94a3b8", "🧪 선택비 마법", "불산(HF) 약품으로 유리 거푸집만 녹여낸 빈 허공", [
                "불산 약품은 유리 거푸집(SiO₂)만 물처럼 녹이고 금속(TiN)과 질화막(SiN)은 남깁니다.",
                "거푸집을 빼내 기둥 바깥 옆면까지 전부 노출시켜야 전기 저장 용량이 2배로 커집니다!",
            ]),
            (399, 368, "#c084fc", "🏠 1집 1물탱크", "옆 기둥과 절대 닿지 않는 개별 물탱크 독립 연결", [
                "수백억 개 물탱크 기둥은 서로 절대 닿지 않고 각자 자기 집 받침판(SNLP)에만 서 있습니다.",
                "그래야 내 방 밸브만 열었을 때 내 물탱크의 0·1 데이터만 정확히 읽고 쓸 수 있죠.",
            ]),
        ]
        return _annotated_floor_svg(
            "12층 · SN (거푸집을 녹여내고 허공에 우뚝 솟은 60층 초고층 금속 물탱크 본체)",
            "#10b981",
            scene,
            callouts,
            "ALD TiN 금속을 입히고 유리 거푸집만 녹여내면 3단 Supporter에 의지해 60층 물탱크(SN) 직립 완성!",
        )

    if floor_no == 13:
        scene = """
          <rect x="46" y="76" width="422" height="10" fill="#0891b2" opacity="0.35"/>
          <rect x="46" y="178" width="422" height="10" fill="#0891b2" opacity="0.35"/>
          <rect x="46" y="278" width="422" height="10" fill="#0891b2" opacity="0.35"/>
          <!-- Muted 12층 SN cores -->
          <rect x="96" y="70" width="38" height="286" rx="3" fill="#065f46" opacity="0.62"/>
          <rect x="238" y="70" width="38" height="286" rx="3" fill="#065f46" opacity="0.62"/>
          <rect x="380" y="70" width="38" height="286" rx="3" fill="#065f46" opacity="0.62"/>
          <text x="115" y="224" text-anchor="middle" fill="#a7f3d0" font-size="10.5" font-weight="800">12층 SN</text>
          <text x="257" y="224" text-anchor="middle" fill="#a7f3d0" font-size="10.5" font-weight="800">12층 SN</text>

          <!-- NEW: Bright glowing ZAZ High-k Dielectric conformal wrap around every SN pillar! -->
          <rect x="89" y="62" width="52" height="294" rx="6" fill="none" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <rect x="231" y="62" width="52" height="294" rx="6" fill="none" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <rect x="373" y="62" width="52" height="294" rx="6" fill="none" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>

          <!-- 3-layer ZAZ magnified inset badge -->
          <rect x="292" y="96" width="72" height="68" rx="6" fill="rgba(15,23,42,0.95)" stroke="#67e8f9" stroke-width="1.4"/>
          <rect x="300" y="106" width="16" height="48" fill="#0ea5e9"/>
          <rect x="320" y="106" width="16" height="48" fill="#e0f2fe"/>
          <rect x="340" y="106" width="16" height="48" fill="#0ea5e9"/>
          <text x="328" y="91" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="900">Z-A-Z 확대</text>

          <rect x="42" y="356" width="430" height="46" rx="4" fill="#164e63" opacity="0.40"/>
          <text x="235" y="384" text-anchor="middle" fill="#94a3b8" font-size="10.6" font-weight="700">10~12층 물탱크 하부 구조 (기존 층)</text>
        """
        callouts = [
            (360, 128, "#67e8f9", "🔬 5nm 3중막", "3중 샌드위치 나노 방수막 (ZrO₂ - Al₂O₃ - ZrO₂)", [
                "머리카락 2만 분의 1 두께(약 5~6nm)로 세라믹을 3겹 코팅한 ZAZ 막입니다.",
                "양옆 지르코니아(ZrO₂)가 전하 저장 용량을 확 키우고, 한가운데 끼운",
                "알루미나(Al₂O₃)가 전기가 새어 나가는 지름길을 꽉 틀어막아 줍니다!",
            ]),
            (425, 222, "#22d3ee", "🔋 고유전 High-k", "물은 한 방울도 안 새면서 끌어당기는 힘만 극대화", [
                "커패시터(배터리)는 두 금속판 사이에 '전기 안 통하는 막'이 있어야 충전됩니다.",
                "단순 유리막은 얇게 만들면 전기가 줄줄 새기 때문에, 유전율(전하를 끌어당기는 힘)이",
                "유리보다 6배 이상 높은 고유전율(High-k) 특수 방수막으로 물탱크 외벽을 감쌉니다.",
            ]),
            (425, 322, "#34d399", "🛡️ 핀홀 제로", "60층 깊은 골짜기 바닥까지 100% 균일 코팅 (ALD)", [
                "바늘구멍 하나(핀홀)만 덜 발려도 물탱크에 구멍 난 것처럼 데이터가 즉시 샙니다.",
                "원자 한 겹씩 가스를 교대로 불어넣어 붙이는 ALD 장비로 꼭대기부터",
                "60층 바닥 구석까지 오차 없는 균일한 두께로 감싸 코팅합니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "13층 · Diel / ZAZ (60층 물탱크 겉면을 빈틈없이 감싸는 3중 나노 방수 고무막)",
            "#22d3ee",
            scene,
            callouts,
            "전하 누설은 막고 저장 용량(유전율)은 극대화하는 ZrO₂/Al₂O₃/ZrO₂ 3중 초박막 코팅 완성",
        )

    if floor_no == 14:
        scene = """
          <!-- NEW: Entire inter-pillar gap + roof filled solid with PL (TiN + KE Furnace SiGe/Poly)! -->
          <rect x="46" y="60" width="422" height="298" rx="6" fill="rgba(236,72,153,0.36)" stroke="#f472b6" stroke-width="2.2" filter="url(#gMag)"/>
          <rect x="46" y="56" width="422" height="38" rx="5" fill="url(#polyG)"/>
          <text x="230" y="80" text-anchor="middle" fill="#ffffff" font-size="11.8" font-weight="900">🟣 14층 PL 공통 지붕 전극 (기준 전압 VDD/2)</text>

          <!-- Muted 12층 SN + 13층 Diel pillars embedded safely inside solid PL block -->
          <rect x="92" y="102" width="46" height="256" rx="4" fill="#065f46" stroke="#22d3ee" stroke-width="2.2" opacity="0.72"/>
          <rect x="234" y="102" width="46" height="256" rx="4" fill="#065f46" stroke="#22d3ee" stroke-width="2.2" opacity="0.72"/>
          <rect x="376" y="102" width="46" height="256" rx="4" fill="#065f46" stroke="#22d3ee" stroke-width="2.2" opacity="0.72"/>
          <text x="115" y="232" text-anchor="middle" fill="#a7f3d0" font-size="10.5" font-weight="800">SN+Diel</text>
          <text x="185" y="196" text-anchor="middle" fill="#fce7f3" font-size="10.2" font-weight="900">🟣 기둥 사이</text>
          <text x="185" y="214" text-anchor="middle" fill="#fce7f3" font-size="10.2" font-weight="900">100% 매립!</text>
          <text x="185" y="232" text-anchor="middle" fill="#fbcfe8" font-size="9.2" font-weight="700">(SiGe / Poly)</text>

          <rect x="42" y="358" width="430" height="44" rx="4" fill="#164e63" opacity="0.40"/>
          <text x="235" y="385" text-anchor="middle" fill="#94a3b8" font-size="10.6" font-weight="700">10~13층 물탱크 하부 및 방수막 (기존 층)</text>
        """
        callouts = [
            (448, 75, "#f472b6", "⚡ VDD/2 기준", "수억 개 물탱크를 한 장으로 묶는 공통 지붕 (Plate)", [
                "안쪽 물탱크(SN)는 집마다 쪼개져 있지만 바깥 전극(PL)은 단지 전체를 하나로 덮습니다.",
                "항상 절반 전압(VDD/2)을 걸어두면 방수막(ZAZ) 압력 부담이 반으로 줄어 수명이 2배!",
            ]),
            (328, 172, "#e879f9", "🟣 POLY 퍼니스", "60층 기둥 사이 좁은 미로 100% 매립 (SiGe / Poly)", [
                "KE 대용량 퍼니스(LP-CVD) 가스가 60층 기둥 사이 깊은 틈새까지 파고들어 채웁니다.",
                "빈 기포(Void) 없이 통짜 블록으로 굳혀 기둥 흔들림을 막고 칩 강도를 완성합니다!",
            ]),
            (328, 256, "#fb7185", "🌡️ 저온 증착", "보론 도핑 SiGe로 아래층 초박막 방수막 열손상 방지", [
                "일반 폴리실리콘보다 낮은 400~500℃대 온도에서 증착되는 SiGe 막질을 활용합니다.",
                "바로 아래 13층 나노 방수막(ZAZ)이 고온에 변질되어 누수가 생기는 걸 막아줍니다.",
            ]),
            (420, 322, "#22d3ee", "🏆 1T1C 완성", "[내벽 SN - 방수막 Diel - 외벽 PL] 커패시터 완공!", [
                "드디어 지하 수도꼭지 밸브(1T)와 지상 60층 물탱크(1C) 공사가 모두 끝났습니다.",
                "이제 옥상으로 전선(15~17층)만 뽑아 올리면 외부와 데이터를 주고받을 수 있습니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "14층 · PL / Plate (60층 물탱크 사이 빈틈을 꽉 채워 한 장으로 덮는 공통 지붕 전극)",
            "#f472b6",
            scene,
            callouts,
            "얇은 TiN 위에 🟣 KE 퍼니스 SiGe/Poly로 60층 기둥 사이 빈틈을 Void 없이 100% 메워 물탱크 완공",
        )

    if floor_no == 15:
        scene = """
          <text x="257" y="92" text-anchor="middle" fill="#cbd5e1" font-size="11.2" font-weight="800">(옥상 도로 M0를 깔기 전, 지붕에서 위로 뽑는 수직 전선 기둥부터 시공!)</text>
          <!-- Upper ILD dielectric -->
          <rect x="46" y="128" width="422" height="178" rx="4" fill="rgba(148,163,184,0.14)" stroke="rgba(148,163,184,0.28)"/>
          <text x="184" y="218" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="700">상부 두꺼운 절연막</text>
          <text x="184" y="234" text-anchor="middle" fill="#64748b" font-size="9.2" font-weight="700">(PMD 유리막)</text>

          <!-- NEW: 3 Vertical MLC (M0C) Tungsten plugs (NO M0/M1/M2 yet!) -->
          <rect x="96" y="128" width="38" height="178" rx="3" fill="#f1f5f9" stroke="#38bdf8" stroke-width="2"/>
          <rect x="238" y="128" width="38" height="178" rx="3" fill="#f1f5f9" stroke="#38bdf8" stroke-width="2"/>
          <rect x="380" y="128" width="38" height="222" rx="3" fill="#f1f5f9" stroke="#38bdf8" stroke-width="2"/>
          <text x="115" y="220" text-anchor="middle" fill="#0f172a" font-size="10.5" font-weight="900">MLC</text>
          <text x="257" y="220" text-anchor="middle" fill="#0f172a" font-size="10.5" font-weight="900">MLC</text>
          <text x="399" y="220" text-anchor="middle" fill="#0f172a" font-size="10.5" font-weight="900">MLC</text>

          <!-- Muted 14층 PL roof on left/center + lower Peri control room on right -->
          <rect x="46" y="306" width="302" height="52" rx="4" fill="#065f46" opacity="0.58"/>
          <rect x="46" y="304" width="302" height="8" fill="#be185d" opacity="0.68"/>
          <text x="197" y="338" text-anchor="middle" fill="#a7f3d0" font-size="10.5" font-weight="800">14층 PL 물탱크 공통 지붕</text>
          <rect x="354" y="350" width="114" height="52" rx="4" fill="#1e3a8a" opacity="0.58"/>
          <text x="411" y="380" text-anchor="middle" fill="#93c5fd" font-size="9.8" font-weight="800">Peri 주변 제어실</text>
          <rect x="46" y="362" width="302" height="40" rx="4" fill="#334155" opacity="0.40"/>
          <text x="197" y="387" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="700">01~13층 셀 영역 (기존 층)</text>
        """
        callouts = [
            (399, 132, "#38bdf8", "⚙️ 옥상 접점", "다음 16층 도로(M0)가 올라탈 CMP 수평 접점", [
                "텅스텐 금속을 구멍 위로 넘치게 채운 뒤 사포(CMP)로 갈아 맞춘 윗면입니다.",
                "바로 다음 16층에서 깔릴 1차 옥상 배선 도로(M0)가 이 머리에 직결됩니다.",
            ]),
            (399, 224, "#e2e8f0", "⚡ 수직 케이블", "옥상 연결 수직 금속 기둥 (MLC / M0C · 텅스텐 W)", [
                "높은 60층 물탱크 위를 두꺼운 절연막으로 덮고 수직으로 깊게 뚫어 세운 전선입니다.",
                "열에 강하고 깊은 구멍 매립성이 뛰어난 텅스텐(W) 금속을 빈틈없이 채워 넣습니다.",
            ]),
            (399, 344, "#34d399", "🔌 높이차 극복", "물탱크 지붕(PL)과 낮은 주변 제어실(Peri) 동시 연결!", [
                "왼쪽 기둥들은 높은 14층 물탱크 지붕(PL)에 기준 전압을 내려보내고,",
                "오른쪽 기둥은 60층 물탱크가 없는 낮은 땅(주변 제어실 센스앰프·디코더)까지",
                "더 깊숙이 내려가 외부 명령 신호를 전달하는 엘리베이터 역할을 합니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "15층 · MLC / M0C (물탱크 지붕과 지하 제어실에서 옥상으로 뽑아 올린 수직 전선 기둥)",
            "#cbd5e1",
            scene,
            callouts,
            "옥상 도로를 깔기 전 높은 물탱크 지붕(PL)과 낮은 제어실(Peri)에서 수직 텅스텐 기둥(MLC)을 먼저 연결",
        )

    if floor_no == 16:
        scene = """
          <text x="257" y="96" text-anchor="middle" fill="#e2e8f0" font-size="11.2" font-weight="800">(구리 고속도로 M1·M2로 올리기 전, 가까운 회로끼리 묶는 단지 내 도로!)</text>
          <!-- NEW: M0 local tungsten interconnect bars on top of MLC! (NO M1/M2 yet!) -->
          <rect x="60" y="144" width="146" height="48" rx="5" fill="#f8fafc" stroke="#38bdf8" stroke-width="2.4"/>
          <rect x="226" y="144" width="228" height="48" rx="5" fill="#f8fafc" stroke="#38bdf8" stroke-width="2.4"/>
          <text x="133" y="173" text-anchor="middle" fill="#0f172a" font-size="12" font-weight="900">M0 로컬 도로 (W)</text>
          <text x="334" y="173" text-anchor="middle" fill="#0f172a" font-size="12" font-weight="900">M0 1차 로컬 배선 (텅스텐 W)</text>

          <!-- Muted 15층 MLC pillars + 14층 PL below -->
          <rect x="98" y="192" width="34" height="128" fill="#64748b" opacity="0.55"/>
          <rect x="240" y="192" width="34" height="128" fill="#64748b" opacity="0.55"/>
          <rect x="382" y="192" width="34" height="128" fill="#64748b" opacity="0.55"/>
          <text x="184" y="262" text-anchor="middle" fill="#94a3b8" font-size="10.2" font-weight="700">15층 MLC 기둥</text>
          <rect x="42" y="320" width="430" height="82" rx="4" fill="#065f46" opacity="0.42"/>
          <text x="235" y="366" text-anchor="middle" fill="#a7f3d0" font-size="10.8" font-weight="700">01~15층 셀·물탱크·수직콘택 (기존 층)</text>
        """
        callouts = [
            (442, 168, "#f8fafc", "🛣️ 단지 내 도로", "가까운 구역끼리 먼저 묶는 1차 옥상 도로 (M0)", [
                "아파트 단지 안 2차선 도로처럼 가까운 센서와 제어 스위치들을 가로로 이어줍니다.",
                "이 층에서 복잡한 잔가지 신호들을 1차로 정리해야 위층 고속도로 배선이 안 꼬입니다.",
            ]),
            (216, 168, "#38bdf8", "🔬 텅스텐 채택", "선 간격이 좁은 M0에 구리 대신 텅스텐(W)을 쓰는 이유", [
                "M0는 배선 간격이 아주 좁아 구리(Cu)를 쓰면 옆 선으로 구리 원자가 번지기 쉽습니다.",
                "열에 강하고 가늘게 조각하기 좋은 텅스텐(W)을 써서 합선 없이 촘촘하게 길을 냅니다!",
            ]),
            (399, 256, "#94a3b8", "🔌 T자 결합", "아래 15층 수직 전선(MLC)과 수평 도로(M0) 결합 완료", [
                "15층 수직 엘리베이터 기둥(MLC) 꼭대기에 수평 도로(M0)가 T자로 맞물렸습니다.",
                "이제 마지막 17층에서 굵은 구리 고속도로(M1·M2)만 올리면 단층 DRAM 완성입니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "16층 · M0 (수직 전선들을 가로로 이어 가까운 회로끼리 묶어주는 옥상 1차 로컬 도로)",
            "#e2e8f0",
            scene,
            callouts,
            "세밀한 가공에 강한 텅스텐(W)으로 옥상 1차 로컬 배선(M0)을 깔아 잔가지 신호들을 깔끔하게 정돈",
        )

    # floor_no == 17: Left = MLM (M1/M2 Cu + Passivation SiN), Right = HBM 8~16H Stack (TSV + MR-MUF)
    dies = "".join(
        f'<rect x="308" y="{312 - i * 27}" width="150" height="16" rx="2.5" fill="#2563eb" stroke="#93c5fd" stroke-width="0.9"/>'
        for i in range(8)
    )
    tsvs = "".join(
        f'<rect x="{tx}" y="114" width="8" height="236" fill="url(#cuG)"/>'
        for tx in (348, 380, 412)
    )
    scene = f"""
      <!-- Left half: MLM (M1/M2 Copper + Passivation SiN) -->
      <text x="148" y="60" text-anchor="middle" fill="#fb923c" font-size="10.6" font-weight="900">① 단층 DRAM 옥상 완공</text>
      <rect x="36" y="70" width="224" height="18" rx="3" fill="url(#nitG)" filter="url(#gCyan)"/>
      <text x="148" y="83" text-anchor="middle" fill="#083344" font-size="9.5" font-weight="900">💎 Passivation SiN 코팅</text>

      <rect x="36" y="94" width="224" height="40" rx="4" fill="url(#cuG)"/>
      <text x="148" y="119" text-anchor="middle" fill="#ffffff" font-size="11.2" font-weight="900">M2 메인 구리 송전선 (Cu)</text>
      <rect x="136" y="134" width="24" height="28" fill="#fb923c"/>

      <rect x="46" y="162" width="204" height="34" rx="4" fill="url(#cuG)"/>
      <text x="148" y="183" text-anchor="middle" fill="#ffffff" font-size="10.6" font-weight="900">M1 구리 고속도로 (Cu)</text>
      <rect x="86" y="196" width="18" height="26" fill="#f97316"/>
      <rect x="192" y="196" width="18" height="26" fill="#f97316"/>

      <!-- Muted 16층 M0 + 15층 MLC + 01~14층 below -->
      <rect x="46" y="222" width="204" height="24" rx="3" fill="#94a3b8" opacity="0.55"/>
      <text x="148" y="238" text-anchor="middle" fill="#0f172a" font-size="9.5" font-weight="800">16층 M0</text>
      <rect x="74" y="246" width="18" height="42" fill="#64748b" opacity="0.48"/>
      <rect x="204" y="246" width="18" height="42" fill="#64748b" opacity="0.48"/>
      <rect x="36" y="288" width="224" height="112" rx="4" fill="#065f46" opacity="0.42"/>
      <text x="148" y="348" text-anchor="middle" fill="#a7f3d0" font-size="10.2" font-weight="700">01~15층 셀·물탱크 완공부</text>

      <!-- Center Divider -->
      <line x1="274" y1="54" x2="274" y2="404" stroke="rgba(148,163,184,0.32)" stroke-dasharray="5,4"/>

      <!-- Right half: HBM 8~16H Stack with TSV + MR-MUF -->
      <text x="383" y="60" text-anchor="middle" fill="#fcd34d" font-size="10.6" font-weight="900">② HBM 아파트 적층 (MR-MUF)</text>
      <rect x="294" y="96" width="178" height="252" rx="7" fill="rgba(245,158,11,0.26)" stroke="#fbbf24" stroke-width="1.5"/>
      {dies}
      {tsvs}
      <rect x="298" y="348" width="170" height="52" rx="5" fill="#0f766e" stroke="#2dd4bf" stroke-width="1.4"/>
      <text x="383" y="372" text-anchor="middle" fill="#ccfbf1" font-size="10.2" font-weight="900">Base Logic Die</text>
      <text x="383" y="389" text-anchor="middle" fill="#99f6e4" font-size="8.8" font-weight="700">(맨 아래 두뇌 컨트롤러 칩)</text>
    """
    callouts = [
        (256, 79, "#22d3ee", "💎 NIT 마무리", "최상층 방수·방청 보호 우비 (Passivation SiN)", [
            "구리 배선은 공기 중 습기나 산소가 닿으면 쉽게 부식되어 고장 납니다.",
            "칩 맨 꼭대기를 단단한 질화막(SiN/SiCN)으로 코팅하면 단층 DRAM 완성!",
        ]),
        (256, 114, "#fb923c", "🛣️ 구리 송전망", "왕복 8차선 초고속 구리 고속도로 (MLM · M1 / M2 Cu)", [
            "옥상 상부층은 전기 저항이 가장 낮은 구리(Cu) 도금으로 굵직하게 길을 깝니다.",
            "외부 전력(VDD)과 초고속 데이터가 전압 손실 없이 칩 구석구석 단숨에 퍼집니다.",
        ]),
        (416, 178, "#f97316", "🏢 HBM 엘리베이터", "칩 8~16장을 수직 관통하는 구리 기둥 (HBM TSV)", [
            "완성된 DRAM을 종이보다 얇게 갈아 아파트처럼 쌓고 수직으로 뚫은 엘리베이터입니다.",
            "수천 개 통로(HBM4 2048차선)가 동시에 데이터를 쏴 AI GPU 병목을 없앱니다!",
        ]),
        (468, 268, "#fbbf24", "🏆 하이닉스 비결", "방열 액상 몰딩 접합 (Advanced MR-MUF)", [
            "쌓은 칩들을 한 번에 납땜한 뒤 층 사이 틈새에 열 잘 빠지는 액상 보호재를 부어 굳힙니다.",
            "SK하이닉스를 HBM 세계 1위로 만든 핵심 기술로 방열과 휨 방어력이 압도적입니다!",
        ]),
    ]
    return _annotated_floor_svg(
        "17층 · MLM 초고속 구리 고속도로(M1·M2) & HBM 아파트 적층(TSV · MR-MUF) 최종 완공!",
        "#fb923c",
        scene,
        callouts,
        "저저항 구리 송전망(M1·M2) + 💎 방수 코팅(SiN)으로 DRAM 완성 → 8~16장 쌓아 TSV·MR-MUF로 묶으면 HBM!",
    )


def render_floor_diagram_img_html(floor_no: int) -> str:
    """Return a crisp 2x HiDPI inline base64 SVG image for floor_no in 1..17."""
    svg = build_floor_diagram_svg(floor_no)
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'alt="DRAM {floor_no:02d}층 화살표 상세 해설 적층 단면도" '
        f'style="width:100%; height:auto; display:block; border-radius:11px; '
        f'border:1px solid rgba(56,189,248,0.34); box-shadow:0 8px 24px rgba(2,6,23,0.18);"/>'
    )
