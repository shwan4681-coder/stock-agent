"""17 progressive unbundled cross-section SVGs (01층 SUB -> 17층 MLM & HBM) aligned to SK Hynix Front/Middle/End flow."""

from __future__ import annotations

import base64
from xml.sax.saxutils import escape as _xml_esc

FLOOR_DIAG_REV = "f4_skhynix_peri_hkmg_5dept"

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
    """Build a 1180x464 (2x HiDPI 2360x928) blueprint with left cross-section and right arrow callouts."""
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

        overlay_parts.append(
            f'<polyline points="{sx + 8},{sy} {elbow_x},{sy} 546,{cy:.1f} 558,{cy:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<polygon points="567,{cy:.1f} 555,{cy - 5.8:.1f} 555,{cy + 5.8:.1f}" fill="{col}"/>'
        )
        overlay_parts.append(
            f'<circle cx="{sx}" cy="{sy}" r="11" fill="{col}" fill-opacity="0.24"/>'
            f'<circle cx="{sx}" cy="{sy}" r="8" fill="#0f172a" stroke="{col}" stroke-width="2.2"/>'
            f'<text x="{sx}" y="{sy + 3.4:.1f}" text-anchor="middle" fill="#ffffff" font-size="9.6" font-weight="900">{num_str}</text>'
        )

        badge_esc = _xml_esc(badge)
        title_esc = _xml_esc(title)
        title_fs = "13.8" if n == 3 else "13.2"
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
            f'<text x="1094" y="{y0 + 21:.1f}" text-anchor="middle" fill="{col}" font-size="10.1" font-weight="800">{badge_esc}</text>'
            f'{lines_xml}'
        )

    header_esc = _xml_esc(header)
    footer_esc = _xml_esc(footer)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 464" width="2360" height="928" font-family="{_FONT}">'
        f'{_DEFS}'
        f'<rect width="1180" height="464" fill="url(#fBg)"/>'
        f'<rect width="1180" height="464" fill="url(#fGrid)"/>'
        f'<text x="22" y="25" fill="{accent}" font-size="14.0" font-weight="900">{header_esc}</text>'
        f'<rect x="868" y="7" width="290" height="22" rx="11" fill="rgba(56,189,248,0.14)" stroke="{accent}" stroke-opacity="0.7" stroke-width="1"/>'
        f'<text x="1013" y="22" text-anchor="middle" fill="#f8fafc" font-size="10.6" font-weight="800">✨ 이번 층 시공 부위 ──▶ 화살표 상세 해설</text>'
        f'<rect x="22" y="40" width="470" height="382" rx="10" fill="rgba(2,6,23,0.52)" stroke="rgba(148,163,184,0.24)" stroke-width="1.2"/>'
        f'{left_scene_xml}'
        f'{"".join(overlay_parts)}'
        f'<rect x="22" y="431" width="1136" height="25" rx="6" fill="rgba(15,23,42,0.78)" stroke="rgba(148,163,184,0.18)"/>'
        f'<text x="36" y="448" fill="#fde68a" font-size="11.5" font-weight="800">💡 SK하이닉스 공정 포인트: {footer_esc}</text>'
        f'</svg>'
    )


def build_floor_diagram_svg(floor_no: int) -> str:
    """Return a progressive single-layer cross-section SVG aligned to SK Hynix Front/Middle/End flow."""
    if floor_no == 1:
        scene = """
          <text x="257" y="122" text-anchor="middle" fill="#64748b" font-size="12" font-weight="700">(아직 위에 아무것도 안 쌓은 깨끗한 300mm 웨이퍼 위 허공)</text>
          <line x1="42" y1="204" x2="472" y2="204" stroke="#38bdf8" stroke-width="3.2"/>
          <text x="210" y="193" text-anchor="middle" fill="#7dd3fc" font-size="11" font-weight="800">거울처럼 매끈한 실리콘(Si) 표면</text>
          <rect x="42" y="206" width="430" height="154" rx="4" fill="#475569" stroke="#94a3b8" stroke-width="1.5"/>
          <line x1="42" y1="258" x2="472" y2="258" stroke="rgba(203,213,225,0.14)" stroke-dasharray="6,4"/>
          <line x1="42" y1="310" x2="472" y2="310" stroke="rgba(203,213,225,0.14)" stroke-dasharray="6,4"/>
          <text x="225" y="282" text-anchor="middle" fill="#f8fafc" font-size="15" font-weight="900">01층 · P-type Si 웨이퍼 (SUB)</text>
          <text x="225" y="304" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="700">셀(Cell)과 페리(Peri)가 함께 올라갈 단결정 실리콘 원판</text>
          <rect x="42" y="362" width="430" height="40" rx="4" fill="#1e293b" stroke="#fbbf24" stroke-width="1.6"/>
          <text x="225" y="387" text-anchor="middle" fill="#fde68a" font-size="11.8" font-weight="800">바닥 음(-)전압 인가 (Back-Bias V_BB ≈ -0.6V)</text>
        """
        callouts = [
            (412, 204, "#38bdf8", "⚙️ 초평탄 기준면", "거울처럼 연마된 웨이퍼 윗면 (출발 기준면)", [
                "수백 개 공정을 거쳐 DRAM으로 탄생할 300mm 실리콘 원판 표면입니다.",
                "원자 몇 개 높이 오차도 없이 매끈해야 이 위에 설계(Layout) 그대로",
                "초미세 패턴 형태(Profile)를 산포 없이 균일하게 깎고 쌓을 수 있습니다.",
            ]),
            (412, 284, "#94a3b8", "🧱 셀 + 페리 지반", "P형 단결정 실리콘 (셀 Cell & 페리 Peri 공통 기판)", [
                "데이터를 저장하는 '셀(Cell) 영역'과 셀 작동을 관장하는 주변부 회로인",
                "'페리(Peri) 영역'이 모두 이 실리콘 원판 한 장 위에 함께 지어집니다.",
                "평소엔 전기가 안 통하다가 원하는 곳만 스위치로 바꿔 전류를 흘립니다.",
            ]),
            (422, 382, "#fbbf24", "⚡ 누전 잠금", "바닥 음(-)전압 잠금장치 (V_BB ≈ -0.6V)", [
                "칩 전원이 켜지면 바닥판 전체에 약 -0.6V의 음전압을 계속 걸어둡니다.",
                "바닥에서 전자들이 함부로 떠돌아다니지 못하게 꽉 붙잡아 두어,",
                "위층 스토리지 노드(SN)에 담긴 데이터가 땅속으로 새는 걸 막아줍니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "01층 [기판] · P-Si 웨이퍼 (SUB · 셀 Cell과 페리 Peri가 올라갈 기초 암반)",
            "#94a3b8",
            scene,
            callouts,
            "300mm 단결정 실리콘(Si) 원판을 초평탄 연마하고 바닥 음전압(V_BB)으로 누전을 잡는 출발점",
        )

    if floor_no == 2:
        scene = """
          <text x="235" y="106" text-anchor="middle" fill="#67e8f9" font-size="10.8" font-weight="800">하드마스크(Hard-mask)로 실리콘 식각 후 CMP 수평 마감</text>
          <line x1="42" y1="138" x2="472" y2="138" stroke="#67e8f9" stroke-width="2" stroke-dasharray="6,3"/>
          <rect x="118" y="140" width="104" height="172" fill="#1e3a8a" opacity="0.48"/>
          <rect x="292" y="140" width="104" height="172" fill="#1e3a8a" opacity="0.48"/>
          <text x="170" y="232" text-anchor="middle" fill="#93c5fd" font-size="10.2" font-weight="700">셀 액티브 예정지</text>
          <text x="344" y="232" text-anchor="middle" fill="#93c5fd" font-size="10.2" font-weight="700">셀 액티브 예정지</text>
          <!-- NEW: 3 ISO oxide trenches + glowing cyan SiN Liner -->
          <rect x="42" y="140" width="74" height="174" fill="#0284c7" opacity="0.90"/>
          <rect x="224" y="140" width="66" height="174" fill="#0284c7" opacity="0.90"/>
          <rect x="398" y="140" width="74" height="174" fill="#0284c7" opacity="0.90"/>
          <path d="M 116 140 L 116 314 L 44 314" fill="none" stroke="#22d3ee" stroke-width="4.8" filter="url(#gCyan)"/>
          <path d="M 224 140 L 224 314 L 290 314 L 290 140" fill="none" stroke="#22d3ee" stroke-width="4.8" filter="url(#gCyan)"/>
          <path d="M 398 140 L 398 314 L 470 314" fill="none" stroke="#22d3ee" stroke-width="4.8" filter="url(#gCyan)"/>
          <text x="78" y="226" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">ISO</text>
          <text x="257" y="220" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">ISO 분리막</text>
          <text x="257" y="238" text-anchor="middle" fill="#e0f2fe" font-size="9.8" font-weight="700">(유리막 SiO₂)</text>
          <text x="435" y="226" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">ISO</text>
          <rect x="42" y="316" width="430" height="86" rx="4" fill="#334155" opacity="0.52"/>
          <text x="225" y="364" text-anchor="middle" fill="#94a3b8" font-size="11.5" font-weight="700">01층 · P-Si 웨이퍼 (기존 층 · 흐리게 표시)</text>
        """
        callouts = [
            (426, 138, "#67e8f9", "💎 Hard-mask", "하드마스크(Hard-mask) 식각 & CMP 평탄 기준면", [
                "감광액(PR)만으론 마진이 부족해 선택비 높은 질화막 하드마스크를 써서 파냅니다.",
                "절연막을 채운 뒤에도 이 Pad SiN이 연마 브레이크(스토퍼) 역할을 해줍니다.",
            ]),
            (398, 198, "#22d3ee", "💎 NIT 퍼니스", "도랑 내벽 완충 시트 (ISO Wall SiN Liner)", [
                "유리(SiO₂)와 실리콘(Si)은 열팽창률이 달라 고온에서 액티브가 찌그러집니다.",
                "KE 퍼니스로 얇은 질화막 라이너를 먼저 발라 열응력과 산소 침투를 막습니다!",
            ]),
            (442, 262, "#38bdf8", "🧱 Front 1단계", "실리콘(Si)을 식각해 구획한 방수벽 (ISO · Isolation)", [
                "이천 DRAM Front Etch의 첫 관문입니다! 웨이퍼 실리콘을 정밀 식각하고",
                "절연 유리막을 채워 옆 셀과 전기가 절대 안 섞이는 독립 방수벽을 세웁니다.",
            ]),
            (416, 360, "#64748b", "📐 프로파일 관리", "최종 단면 형태(Profile) 및 산포 관리가 수율 직결", [
                "식각은 한 번 잘못 깎으면 다시 메울 수 없어 되돌릴 수 없는 공정입니다.",
                "도랑 깊이·각도(Profile) 산포를 균일하게 잡아야 셀 간 누설을 원천 차단합니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "02층 [Front · ISO] · ISO (실리콘을 식각해 셀 구획 방수벽 및 SiN Liner 형성)",
            "#38bdf8",
            scene,
            callouts,
            "Front Etch 1단계 — 하드마스크로 실리콘(Si)을 식각하고 💎 KE 퍼니스 SiN Liner + 절연막으로 분리",
        )

    if floor_no == 3:
        pills = []
        for r in range(2):
            for c in range(5):
                px = 86 + c * 62 + r * 26
                py = 86 + r * 22
                pills.append(
                    f'<rect x="{px}" y="{py}" width="38" height="12" rx="6" fill="#f8fafc" stroke="#38bdf8" stroke-width="1.2" '
                    f'transform="rotate(-16 {px + 19} {py + 6})"/>'
                )
        scene = f"""
          <!-- Top-down SEM inset matching SK Hynix Newsroom ISO white diagonal capsule islands! -->
          <rect x="52" y="52" width="408" height="86" rx="8" fill="#334155" stroke="#818cf8" stroke-width="1.6"/>
          <text x="225" y="71" text-anchor="middle" fill="#e0e7ff" font-size="10.4" font-weight="800">뉴스룸 ISO 실제 SEM 패턴: 엇갈린 대각선 알약 모양 셀 액티브(Active)</text>
          {"".join(pills)}
          <!-- Cross-section below -->
          <rect x="42" y="182" width="74" height="150" fill="#0369a1" opacity="0.30"/>
          <rect x="224" y="182" width="66" height="150" fill="#0369a1" opacity="0.30"/>
          <rect x="398" y="182" width="74" height="150" fill="#0369a1" opacity="0.30"/>
          <text x="257" y="262" text-anchor="middle" fill="#7dd3fc" font-size="9.5" font-weight="700" opacity="0.8">02층 ISO</text>
          <!-- NEW: Vivid Cell Active islands + top S/D (Source/Drain) n+ doped layer -->
          <rect x="118" y="224" width="104" height="108" rx="2" fill="#2563eb" stroke="#60a5fa" stroke-width="1.6"/>
          <rect x="118" y="182" width="104" height="42" rx="2" fill="#38bdf8"/>
          <rect x="292" y="224" width="104" height="108" rx="2" fill="#2563eb" stroke="#60a5fa" stroke-width="1.6"/>
          <rect x="292" y="182" width="104" height="42" rx="2" fill="#38bdf8"/>
          <text x="170" y="208" text-anchor="middle" fill="#082f49" font-size="10.5" font-weight="900">S/D (n+ 도핑)</text>
          <text x="170" y="276" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">셀 액티브 영역</text>
          <text x="170" y="295" text-anchor="middle" fill="#dbeafe" font-size="9.6" font-weight="700">(Cell Active · 1T)</text>
          <text x="336" y="208" text-anchor="middle" fill="#082f49" font-size="10.2" font-weight="900">S/D 전극</text>
          <text x="336" y="278" text-anchor="middle" fill="#ffffff" font-size="11.8" font-weight="900">액티브 몸통</text>
          <rect x="42" y="334" width="430" height="68" rx="4" fill="#334155" opacity="0.45"/>
          <text x="225" y="373" text-anchor="middle" fill="#94a3b8" font-size="11" font-weight="700">01층 · P-Si 웨이퍼 (기존 층)</text>
        """
        callouts = [
            (394, 98, "#818cf8", "📸 뉴스룸 SEM", "실제 SEM 사진 속 '대각선 하얀 알약' 액티브 배열", [
                "SK하이닉스 뉴스룸 ISO 원형 사진에 찍힌 하얀 알약 모양이 바로 이 액티브입니다!",
                "💎 퍼니스 SPT SiN 스페이서 자로 쪼개 6F² 대각선 배열로 촘촘히 생성합니다.",
            ]),
            (384, 202, "#38bdf8", "⚡ S/D 전극", "전자를 내보내고 받아내는 전극 (S/D · Source/Drain)", [
                "윗면에 인(P)을 도핑해 전자를 내보내는 Source와 받아내는 Drain을 만듭니다.",
                "중앙은 비트라인 연결점(BLC), 양끝은 스토리지 노드 연결점(SNC) 자리가 됩니다.",
            ]),
            (384, 276, "#3b82f6", "🚰 밸브 1T 본체", "ISO 식각으로 생성된 셀 액티브 영역 (Active Region)", [
                "02층 ISO 도랑을 파고 남아서 섬처럼 솟은 실리콘 기둥(수도꼭지 밸브 몸통)입니다.",
                "너무 좁게 깎으면 끊기고 너무 넓으면 옆 섬과 붙는(Bridge) 초미세 영역입니다.",
            ]),
            (436, 308, "#0284c7", "🏠 1알약=2셀 공유", "알약 섬 1개를 왼쪽·오른쪽 2개 셀이 함께 공유", [
                "알약 한 덩어리의 중앙(BLC)을 두 집이 공동 현관처럼 나눠 쓰기 때문에,",
                "반듯한 배치(8F²) 대비 면적을 25% 줄인 6F² 고집적 셀이 완성됩니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "03층 [Front · ISO] · 셀 액티브 영역 (Cell Active · S/D 전극 및 6F² 알약 섬 생성)",
            "#3b82f6",
            scene,
            callouts,
            "뉴스룸 ISO SEM 사진 그대로 대각선 알약 모양의 셀 액티브 영역과 S/D(Source/Drain) 전극 생성",
        )

    if floor_no == 4:
        scene = """
          <text x="235" y="108" text-anchor="middle" fill="#fcd34d" font-size="11" font-weight="800">워드라인(Word Line)과 전자 이동 채널을 액티브 땅속에 구현!</text>
          <line x1="42" y1="134" x2="472" y2="134" stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="6,3"/>
          <rect x="56" y="246" width="402" height="92" fill="#1d4ed8" opacity="0.58"/>
          <rect x="56" y="136" width="88" height="112" fill="#2563eb" opacity="0.58"/>
          <rect x="218" y="136" width="78" height="112" fill="#2563eb" opacity="0.58"/>
          <rect x="370" y="136" width="88" height="112" fill="#2563eb" opacity="0.58"/>
          <text x="100" y="186" text-anchor="middle" fill="#bfdbfe" font-size="9.6" font-weight="800">양끝 S/D</text>
          <text x="257" y="186" text-anchor="middle" fill="#bfdbfe" font-size="9.6" font-weight="800">중앙 S/D</text>
          <path d="M 118 238 Q 181 326 244 238" fill="none" stroke="#fde047" stroke-width="2.6" stroke-dasharray="5,3"/>
          <path d="M 272 238 Q 334 326 396 238" fill="none" stroke="#fde047" stroke-width="2.6" stroke-dasharray="5,3"/>
          <text x="181" y="322" text-anchor="middle" fill="#fef08a" font-size="9.8" font-weight="800">전자 이동 채널(U자)</text>

          <!-- Left BG -->
          <rect x="144" y="136" width="74" height="134" rx="3" fill="#fef08a" opacity="0.78"/>
          <rect x="152" y="218" width="58" height="44" fill="url(#wG)"/>
          <rect x="152" y="178" width="58" height="40" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="147" y="136" width="68" height="42" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="181" y="245" text-anchor="middle" fill="#1c1917" font-size="10" font-weight="900">WL(W/Mo)</text>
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
          <text x="225" y="376" text-anchor="middle" fill="#94a3b8" font-size="11" font-weight="700">01~03층 기판·ISO·액티브 (기존 층)</text>
        """
        callouts = [
            (363, 156, "#22d3ee", "💎 NIT 퍼니스", "맨홀 절연 뚜껑 (BG Flush SiN Cap)", [
                "게이트를 땅속에 파묻은 뒤 액티브 표면과 같은 높이로 밀봉한 질화막입니다.",
                "뒤이어 BLC·SNC 콘택을 뚫을 때 워드라인 금속과 쇼트(Bridge)나는 걸 막습니다!",
            ]),
            (358, 198, "#f472b6", "🟣 POLY 퍼니스", "누설 완화 일함수 완충층 (상부 Low-GIDL Poly)", [
                "금속만 채우면 전기장이 날카로워 게이트를 꺼도 전자가 샙니다(GIDL 누설).",
                "KE 퍼니스로 부드러운 폴리실리콘을 위에 얹어 전계 집중을 완화합니다.",
            ]),
            (358, 242, "#fbbf24", "⚡ Front 2단계", "읽기·쓰기를 담당하는 워드라인 본체 (BG · Word Line)", [
                "Front Etch 2단계로 액티브를 가로질러 파묻은 워드라인(W/Mo) 게이트입니다.",
                "여기에 전압이 가해지면 트랜지스터가 켜져(ON) 읽기·쓰기 준비가 완료됩니다!",
            ]),
            (356, 304, "#fde047", "🌊 전자 이동 채널", "땅속 U자 우회 전자 이동 채널 (Saddle-Fin Channel)", [
                "게이트가 땅속 깊숙이 들어간 덕분에 전자가 U자 곡선 채널을 따라 이동합니다.",
                "좁은 셀에서도 유효 채널 길이가 길어져 대기 중 데이터 누설을 확 줄여줍니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "04층 [Front · BG] · BG (워드라인 Word Line과 전자 이동 채널을 구현하는 매립 게이트)",
            "#fbbf24",
            scene,
            callouts,
            "Front Etch 2단계 — 하부 고속 금속(W/Mo) + 🟣 퍼니스 Low-GIDL Poly + 💎 Flush SiN Cap 매립",
        )

    if floor_no == 5:
        scene = """
          <text x="257" y="90" text-anchor="middle" fill="#fda4af" font-size="11" font-weight="800">[Front Etch 마지막 단계] 셀 액티브와 비트라인의 연결점(BLC) 단독 형성!</text>
          <rect x="52" y="126" width="164" height="128" rx="3" fill="rgba(148,163,184,0.13)" stroke="rgba(148,163,184,0.25)"/>
          <rect x="298" y="126" width="164" height="128" rx="3" fill="rgba(148,163,184,0.13)" stroke="rgba(148,163,184,0.25)"/>
          <text x="134" y="194" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="700">층간 절연 산화막</text>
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
          <text x="257" y="275" text-anchor="middle" fill="#082f49" font-size="9.0" font-weight="900">액티브 중앙 S/D</text>
          <rect x="42" y="348" width="430" height="54" rx="4" fill="#334155" opacity="0.38"/>
          <text x="225" y="380" text-anchor="middle" fill="#94a3b8" font-size="10.8" font-weight="700">01~04층 ISO · 액티브 · BG 완공 상태 (기존 층)</text>
        """
        callouts = [
            (286, 136, "#fda4af", "⚙️ Front 3단계", "비트라인(Bit Line)이 올라탈 상단 연결점 마감", [
                "이천 DRAM Front Etch 팀의 3번째(마지막) 공정인 BLC(Bit Line Contact)입니다.",
                "바로 다음 Middle 구간 첫 공정인 GBL(비트라인)과 맞닿을 연결점을 완성합니다.",
            ]),
            (296, 182, "#22d3ee", "💎 NIT 퍼니스", "Not Open · Bridge 마진 확보용 측벽 SiN Liner", [
                "홀을 너무 작게 뚫으면 바닥이 막히고(Not Open), 너무 크면 옆 홀과 붙습니다(Bridge).",
                "정밀 식각 후 측벽에 초박막 질화막 라이너를 둘러 옆 SNC와의 Bridge를 차단합니다!",
            ]),
            (274, 224, "#f472b6", "🟣 POLY 퍼니스", "도핑 폴리실리콘 완충 콘택 (BLC Poly / SiP)", [
                "셀 액티브 실리콘 위에 금속을 바로 박으면 격자 손상과 접촉 저항이 커집니다.",
                "KE 퍼니스로 인(P) 도핑 폴리실리콘을 먼저 채워 저손상·저저항 연결점을 만듭니다.",
            ]),
            (286, 271, "#38bdf8", "🏠 셀 중앙 연결점", "2개 셀이 함께 공유하는 액티브 중앙 S/D 접점", [
                "뉴스룸 BLC CAD 레이아웃 사진에서 대각선 액티브 한가운데 찍힌 바로 그 점입니다.",
                "양옆 두 셀이 이 BLC 연결점 1개를 공동 현관으로 공유해 비트라인과 소통합니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "05층 [Front · BLC] · BLC (Bit Line Contact · 셀 액티브와 비트라인의 연결점)",
            "#fb7185",
            scene,
            callouts,
            "Front Etch 3단계 마무리 — Not Open/Bridge 허용치를 정밀 제어하며 🟣 Poly + 💎 SiN Liner 연결점 완성",
        )

    if floor_no == 6:
        scene = """
          <text x="164" y="64" text-anchor="middle" fill="#fca5a5" font-size="10.5" font-weight="900">◀ 셀(Cell): 비트라인(Cell Bit Line)</text>
          <text x="394" y="64" text-anchor="middle" fill="#fde047" font-size="10.5" font-weight="900">페리(Peri): 게이트 ▶</text>
          <line x1="308" y1="52" x2="308" y2="396" stroke="rgba(250,204,21,0.32)" stroke-dasharray="5,4"/>

          <!-- LEFT: Cell Bit Line + SAC SiN Cap + NAN Air-Gap + Sealing SiN -->
          <rect x="64" y="92" width="38" height="158" rx="6" fill="rgba(103,232,249,0.15)" stroke="#22d3ee" stroke-width="3.2" filter="url(#gCyan)"/>
          <rect x="226" y="92" width="38" height="158" rx="6" fill="rgba(103,232,249,0.15)" stroke="#22d3ee" stroke-width="3.2" filter="url(#gCyan)"/>
          <rect x="60" y="80" width="46" height="13" rx="3" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="222" y="80" width="46" height="13" rx="3" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="83" y="168" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="900">NAN</text>
          <text x="83" y="183" text-anchor="middle" fill="#e0f2fe" font-size="8.5" font-weight="700">공기벽</text>
          <text x="245" y="168" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="900">NAN</text>
          <text x="245" y="183" text-anchor="middle" fill="#e0f2fe" font-size="8.5" font-weight="700">공기벽</text>

          <rect x="110" y="170" width="108" height="80" rx="3" fill="#ef4444"/>
          <rect x="110" y="88" width="108" height="82" rx="4" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="164" y="128" text-anchor="middle" fill="#083344" font-size="11" font-weight="900">💎 SAC SiN</text>
          <text x="164" y="145" text-anchor="middle" fill="#083344" font-size="9.6" font-weight="800">(방탄 헬멧)</text>
          <text x="164" y="210" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">Cell Bit Line</text>
          <text x="164" y="228" text-anchor="middle" fill="#fee2e2" font-size="9.5" font-weight="700">(W / Mo 금속)</text>

          <!-- RIGHT: Peri HKMG Gate formed SIMULTANEOUSLY on Peri Active! -->
          <rect x="342" y="92" width="104" height="76" rx="4" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="342" y="168" width="104" height="76" rx="3" fill="#f43f5e"/>
          <rect x="342" y="244" width="104" height="44" fill="url(#polyG)"/>
          <rect x="336" y="288" width="116" height="12" fill="#fde047"/>
          <line x1="336" y1="94" x2="336" y2="296" stroke="#22d3ee" stroke-width="4.5" filter="url(#gCyan)"/>
          <line x1="452" y1="94" x2="452" y2="296" stroke="#22d3ee" stroke-width="4.5" filter="url(#gCyan)"/>
          <text x="394" y="135" text-anchor="middle" fill="#083344" font-size="10.5" font-weight="900">💎 SiN Cap</text>
          <text x="394" y="206" text-anchor="middle" fill="#ffffff" font-size="11.5" font-weight="900">Peri Gate</text>
          <text x="394" y="224" text-anchor="middle" fill="#ffe4e6" font-size="9.2" font-weight="800">(HKMG 금속)</text>
          <text x="394" y="271" text-anchor="middle" fill="#fce7f3" font-size="8.8" font-weight="800">🟣 Poly + HfO₂</text>

          <!-- Muted lower layers: Left 05층 BLC + Cell Active, Right Peri Active S/D -->
          <rect x="138" y="250" width="52" height="54" fill="#be185d" opacity="0.48"/>
          <text x="164" y="281" text-anchor="middle" fill="#fbcfe8" font-size="9.2" font-weight="700">05층 BLC</text>
          <rect x="42" y="304" width="252" height="48" fill="#1e3a8a" opacity="0.45"/>
          <rect x="322" y="300" width="146" height="52" fill="#1e40af" opacity="0.65"/>
          <rect x="322" y="300" width="26" height="24" fill="#38bdf8"/>
          <rect x="442" y="300" width="26" height="24" fill="#38bdf8"/>
          <text x="394" y="336" text-anchor="middle" fill="#fde68a" font-size="9.8" font-weight="800">페리(Peri) 액티브 S/D</text>
          <rect x="42" y="354" width="430" height="48" rx="4" fill="#334155" opacity="0.36"/>
          <text x="225" y="383" text-anchor="middle" fill="#94a3b8" font-size="10.5" font-weight="700">01~05층 Front 구간 완료 상태 (기존 층)</text>
        """
        callouts = [
            (262, 86, "#67e8f9", "💎 NIT 퍼니스", "SAC 방탄헬멧 & NAN 공기터널 밀봉 (Sealing SiN)", [
                "비트라인 위에 두꺼운 질화막 헬멧(SAC Cap)을 씌우고, 양옆엔 빈 공기층을 둔",
                "NAN(질화막-공기-질화막) 단열벽과 상단 밀봉 SiN을 입혀 간섭을 극소화합니다!",
            ]),
            (258, 174, "#38bdf8", "⚡ 셀 비트라인", "데이터 읽기·쓰기 메인 수도관 (Cell Bit Line)", [
                "05층 BLC 연결점 바로 위에 올라타 셀의 미세한 전하 신호를 실어 나릅니다.",
                "워드라인(BG)과 십자가(90°)로 교차하며 끝단 센스앰프(페리 회로)로 이어집니다.",
            ]),
            (448, 214, "#f43f5e", "🏢 HKMG 페리", "페리 HKMG 지상 게이트 동시 형성! (Peri Gate + Cell BL)", [
                "SK하이닉스 최신 DRAM은 페리 트랜지스터에 HKMG(고유전막 HfO₂+금속 게이트)를 적용해",
                "누설전류(발열·전력)는 잠그고 센스앰프·입출력 속도는 극대화합니다! 셀 비트라인과",
                "같은 GBL 단계에서 동시에 조각하고 측벽엔 💎 퍼니스 SiN Spacer를 입힙니다.",
            ]),
            (456, 312, "#fde047", "🔌 페리 S/D 준비", "페리 게이트 양옆에 마련된 페리 S/D(Source/Drain)", [
                "페리 게이트 양옆 파란 전극(Peri S/D)을 눈여겨보세요! 바로 몇 층 뒤인",
                "10층 M0(Metal 0) 공정에서 이곳에 수직 연결점을 꽂아 페리 회로를 배선합니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "06층 [Middle · GBL] · GBL (Peri Gate + Cell Bit Line · 셀 비트라인과 페리 게이트 동시 형성)",
            "#ef4444",
            scene,
            callouts,
            "Middle Etch 1단계 — 셀의 비트라인(Cell BL)과 주변회로 페리(Peri)의 게이트를 동시에 통합 형성!",
        )

    if floor_no == 7:
        scene = """
          <rect x="42" y="106" width="56" height="222" rx="3" fill="#475569" opacity="0.38"/>
          <rect x="216" y="188" width="82" height="140" rx="3" fill="#ef4444" opacity="0.34"/>
          <rect x="216" y="106" width="82" height="82" rx="3" fill="#0891b2" opacity="0.42"/>
          <rect x="416" y="106" width="56" height="222" rx="3" fill="#475569" opacity="0.38"/>
          <text x="257" y="150" text-anchor="middle" fill="#cbd5e1" font-size="9.8" font-weight="800">06층 GBL</text>
          <text x="257" y="166" text-anchor="middle" fill="#94a3b8" font-size="8.8" font-weight="700">(SAC 헬멧)</text>

          <rect x="108" y="108" width="96" height="104" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5,4"/>
          <rect x="310" y="108" width="96" height="104" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5,4"/>
          <text x="156" y="158" text-anchor="middle" fill="#94a3b8" font-size="9.8" font-weight="700">위쪽 절반은</text>
          <text x="156" y="174" text-anchor="middle" fill="#94a3b8" font-size="9.8" font-weight="700">아직 빈 홀!</text>
          <text x="350" y="158" text-anchor="middle" fill="#94a3b8" font-size="9.5" font-weight="700">에치백으로</text>
          <text x="350" y="174" text-anchor="middle" fill="#94a3b8" font-size="9.5" font-weight="700">비워둔 상부</text>

          <!-- NEW: SNC1 lower half Poly/SiP -->
          <rect x="108" y="214" width="96" height="114" rx="3" fill="url(#polyG)" filter="url(#gMag)"/>
          <rect x="310" y="214" width="96" height="114" rx="3" fill="url(#polyG)" filter="url(#gMag)"/>
          <text x="156" y="268" text-anchor="middle" fill="#ffffff" font-size="13" font-weight="900">🟣 SNC1</text>
          <text x="156" y="288" text-anchor="middle" fill="#fce7f3" font-size="9.8" font-weight="700">(도핑 Poly/SiP)</text>
          <text x="350" y="268" text-anchor="middle" fill="#ffffff" font-size="12.5" font-weight="900">🟣 SNC1</text>
          <text x="350" y="288" text-anchor="middle" fill="#fce7f3" font-size="9.5" font-weight="700">(1단 연결점)</text>

          <rect x="42" y="328" width="430" height="74" rx="4" fill="#1e3a8a" opacity="0.48"/>
          <rect x="108" y="328" width="96" height="24" fill="#38bdf8" opacity="0.62"/>
          <rect x="310" y="328" width="96" height="24" fill="#38bdf8" opacity="0.62"/>
          <text x="235" y="380" text-anchor="middle" fill="#93c5fd" font-size="10.8" font-weight="700">03층 셀 액티브 양끝 S/D (기존 층)</text>
        """
        callouts = [
            (294, 134, "#67e8f9", "🎯 SAC 자동조준", "GBL 헬멧 사이 골짜기만 여는 자가정렬 식각(SAC)", [
                "Middle Etch 2단계 SNC(Storage Node Contact) 공정의 첫 작업입니다.",
                "GBL 위 두꺼운 질화막 헬멧이 가이드가 되어 좁은 골짜기만 Not Open 없이 뚫습니다.",
            ]),
            (398, 162, "#94a3b8", "⚙️ 2단 분할 준비", "에치백(Etch-back)으로 비워둔 위쪽 절반 공간", [
                "처음엔 홀 전체를 폴리실리콘으로 채운 뒤 위쪽 절반을 균일한 깊이로 깎아냅니다.",
                "비워둔 상부 공간은 09층에서 저저항 고속 금속(SNC2)으로 채우게 됩니다.",
            ]),
            (398, 266, "#f472b6", "🟣 POLY 퍼니스", "하부 스토리지 노드 연결점 (SNC1 · 도핑 Poly/SiP)", [
                "KE 대용량 퍼니스로 인(P)이 고농도 도핑된 폴리실리콘을 홀 바닥까지 채웁니다.",
                "좁은 골짜기 속 기포(Seam/Void) 없이 매립해 접촉 저항 산포를 잡는 게 핵심입니다!",
            ]),
            (378, 338, "#38bdf8", "🛡️ 액티브 보호", "셀 액티브(S/D) 격자 손상을 막는 완충 접합면", [
                "실리콘 액티브에 금속을 직접 박으면 금속 침투로 데이터 보존시간(tREF)이 급락합니다.",
                "같은 실리콘 계열인 SNC1 완충관을 먼저 끼워 누설전류를 완벽히 방어합니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "07층 [Middle · SNC] · SNC1 (셀 액티브와 스토리지 노드 간 연결점 하부 Poly 완충관)",
            "#c084fc",
            scene,
            callouts,
            "Middle Etch 2단계(SNC 하부) — 셀 액티브 손상을 막기 위해 아랫절반을 🟣 KE 퍼니스 Poly/SiP로 충진",
        )

    if floor_no == 8:
        scene = """
          <rect x="42" y="106" width="56" height="226" rx="3" fill="#475569" opacity="0.30"/>
          <rect x="216" y="106" width="82" height="226" rx="3" fill="#475569" opacity="0.34"/>
          <rect x="416" y="106" width="56" height="226" rx="3" fill="#475569" opacity="0.30"/>
          <text x="257" y="180" text-anchor="middle" fill="#94a3b8" font-size="9.5" font-weight="700">06층 GBL</text>
          <rect x="108" y="108" width="96" height="92" fill="none" stroke="#7dd3fc" stroke-width="1.4" stroke-dasharray="5,3"/>
          <rect x="310" y="108" width="96" height="92" fill="none" stroke="#7dd3fc" stroke-width="1.4" stroke-dasharray="5,3"/>
          <text x="156" y="158" text-anchor="middle" fill="#7dd3fc" font-size="9.5" font-weight="700">세정 완료된 홀</text>
          <text x="350" y="158" text-anchor="middle" fill="#7dd3fc" font-size="9.5" font-weight="700">자연산화막 제거</text>

          <rect x="104" y="200" width="104" height="28" rx="4" fill="url(#wG)" stroke="#ffffff" stroke-width="1.8"/>
          <rect x="306" y="200" width="104" height="28" rx="4" fill="url(#wG)" stroke="#ffffff" stroke-width="1.8"/>
          <text x="156" y="218" text-anchor="middle" fill="#1c1917" font-size="10.5" font-weight="900">TiSi₂ 오믹 링</text>
          <text x="350" y="218" text-anchor="middle" fill="#1c1917" font-size="10.2" font-weight="900">TiSi₂ 용접 링</text>

          <rect x="108" y="230" width="96" height="102" rx="2" fill="#831843" opacity="0.50"/>
          <rect x="310" y="230" width="96" height="102" rx="2" fill="#831843" opacity="0.50"/>
          <text x="156" y="286" text-anchor="middle" fill="#f9a8d4" font-size="10.5" font-weight="700">07층 SNC1</text>
          <text x="350" y="286" text-anchor="middle" fill="#f9a8d4" font-size="10.5" font-weight="700">07층 SNC1</text>
          <rect x="42" y="334" width="430" height="68" rx="4" fill="#1e3a8a" opacity="0.40"/>
          <text x="235" y="374" text-anchor="middle" fill="#93c5fd" font-size="10.6" font-weight="700">01~07층 시공 완료 부분 (기존 층)</text>
        """
        callouts = [
            (398, 152, "#7dd3fc", "🧼 사전 클리닝", "공기 중 유리 녹(자연산화막)을 100% 벗겨낸 통로", [
                "폴리실리콘(SNC1) 표면은 공기만 닿아도 절연 녹(자연산화막)이 즉시 생깁니다.",
                "접착 링을 바르기 직전 이 녹을 원자 단위로 제거해야 접촉 불량(Open)을 막습니다.",
            ]),
            (402, 214, "#fde047", "⚡ 저항 1/10↓", "실리콘(SNC1)과 금속(SNC2)을 잇는 합금 용접 링 (TiSi₂)", [
                "성질이 다른 실리콘과 금속을 그냥 붙이면 경계에서 전기가 튕겨 저항이 급증합니다.",
                "티타늄을 입혀 열반응시킨 합금 링(TiSi₂)이 두 파이프를 매끄럽게 통전시킵니다.",
                "기계 배관에서 이종 파이프 사이에 끼우는 '전도성 특수 플랜지'와 같은 원리입니다!",
            ]),
            (394, 282, "#f472b6", "🛡️ 침투 방어막", "상부 TiN 배리어로 보호받는 아래층 07층 SNC1", [
                "TiSi₂ 바로 위에는 얇고 치밀한 질화티타늄(TiN) 확산 방어막도 함께 올라갑니다.",
                "다음 09층 금속 증착 가스(불소 성분)가 아래 폴리실리콘을 파먹지 못하게 막아줍니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "08층 [Middle · SNC] · TiSi₂ / TiN 오믹 계면층 (SNC1과 SNC2를 잇는 전도성 용접 링)",
            "#fde047",
            scene,
            callouts,
            "SNC 2단 콘택 허리에서 폴리실리콘(SNC1)과 금속(SNC2)의 계면 저항을 확 낮추는 오믹 접합층",
        )

    if floor_no == 9:
        scene = """
          <rect x="174" y="54" width="166" height="40" rx="6" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="257" y="79" text-anchor="middle" fill="#083344" font-size="11.2" font-weight="900">💎 SNC Fence SiN 칸막이</text>
          <line x1="196" y1="122" x2="220" y2="94" stroke="#22d3ee" stroke-width="1.8" stroke-dasharray="3,2"/>
          <line x1="318" y1="122" x2="294" y2="94" stroke="#22d3ee" stroke-width="1.8" stroke-dasharray="3,2"/>

          <rect x="42" y="122" width="56" height="214" rx="3" fill="#475569" opacity="0.30"/>
          <rect x="218" y="122" width="78" height="214" rx="3" fill="#475569" opacity="0.34"/>
          <rect x="416" y="122" width="56" height="214" rx="3" fill="#475569" opacity="0.30"/>
          <text x="257" y="216" text-anchor="middle" fill="#cbd5e1" font-size="9.5" font-weight="700">06층 GBL</text>

          <rect x="112" y="122" width="88" height="106" rx="3" fill="#a855f7"/>
          <line x1="108" y1="122" x2="108" y2="228" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <line x1="204" y1="122" x2="204" y2="228" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <text x="156" y="172" text-anchor="middle" fill="#ffffff" font-size="12.5" font-weight="900">SNC2 (W)</text>
          <text x="156" y="191" text-anchor="middle" fill="#f3e8ff" font-size="9.6" font-weight="700">상부 금속관</text>

          <rect x="314" y="122" width="88" height="106" rx="3" fill="#a855f7"/>
          <line x1="310" y1="122" x2="310" y2="228" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <line x1="406" y1="122" x2="406" y2="228" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <text x="352" y="172" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">SNC2 (W)</text>
          <text x="352" y="191" text-anchor="middle" fill="#f3e8ff" font-size="9.4" font-weight="700">고속 연결점</text>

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
            (334, 74, "#22d3ee", "💎 NIT 퍼니스", "앞뒤 셀 콘택 Bridge를 막는 내력벽 (SNC Fence SiN)", [
                "뉴스룸 SNC CAD 사진에서 초록 비트라인 사이를 칸칸이 쪼개 준 핵심 질화막입니다!",
                "긴 골짜기 복도에 퍼니스 SiN 칸막이를 세워 앞뒤 셀 콘택이 붙는(Bridge) 걸 막습니다.",
            ]),
            (406, 154, "#67e8f9", "💎 NIT 퍼니스", "옆벽 보호 & 공기층 방어막 (SNC2 Spacer SiN)", [
                "바로 옆엔 06층 비트라인의 빈 공기층(Air-Gap)이 아슬아슬하게 붙어 있습니다.",
                "저온 ALD 질화막 스페이서를 둘러 금속 가스가 공기층으로 침투하는 걸 봉쇄합니다.",
            ]),
            (388, 198, "#a855f7", "⚡ SNC 완공", "상부 저저항 금속 연결점 (SNC2 · W / Mo)", [
                "위쪽 절반을 저항 낮은 금속으로 채워 액티브~스토리지 노드 연결(SNC)을 완성합니다.",
                "폴리실리콘 단독 대비 저항이 크게 줄어 데이터 읽기·쓰기 속도가 빨라집니다.",
            ]),
            (388, 286, "#c084fc", "🏆 하이브리드", "[하부 SNC1 완충 + TiSi₂ 오믹 + 상부 SNC2 고속] 합체", [
                "바닥 누설 억제(SNC1)와 상부 고속 전송(SNC2), 사방 질화막 격리(Fence·Spacer)까지",
                "결합되어 다음 층인 Middle 마지막 관문 'M0(Metal 0)'를 맞이할 준비가 끝납니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "09층 [Middle · SNC] · SNC2 (상부 금속 연결점 & Fence·Spacer SiN 사방 격리)",
            "#a855f7",
            scene,
            callouts,
            "Middle Etch 2단계(SNC 완공) — 저저항 금속(W/Mo)과 💎 Fence·Spacer SiN으로 셀별 독립 연결점 구축",
        )

    if floor_no == 10:
        # 10층 [Middle · M0]: Exact SK Hynix Newsroom M0(Metal 0) architecture BEFORE SN!
        scene = """
          <text x="152" y="62" text-anchor="middle" fill="#e9d5ff" font-size="10.4" font-weight="900">◀ 셀(Cell): SN 연결점(SNLP)</text>
          <text x="386" y="62" text-anchor="middle" fill="#fde047" font-size="10.4" font-weight="900">페리(Peri): S/D·BL M0 ▶</text>
          <line x1="292" y1="50" x2="292" y2="396" stroke="rgba(250,204,21,0.36)" stroke-dasharray="5,4"/>

          <!-- Top continuous SN HARC ESL SiN waterproof sheet across Cell & Peri -->
          <rect x="42" y="74" width="430" height="20" rx="3" fill="#22d3ee" filter="url(#gCyan)"/>
          <text x="235" y="88" text-anchor="middle" fill="#083344" font-size="10.0" font-weight="900">💎 SN ESL SiN (다음 11~14층 커패시터 공사 방수 바닥판)</text>

          <!-- LEFT (CELL): Staggered Honeycomb SNLP pads + LP Isolation Gap-fill SiN -->
          <rect x="42" y="96" width="244" height="76" fill="url(#nitG)" opacity="0.45"/>
          <rect x="136" y="98" width="54" height="74" rx="3" fill="url(#nitG)" filter="url(#gCyan)"/>
          <polygon points="50,98 134,98 124,172 64,172" fill="#e9d5ff" stroke="#ffffff" stroke-width="1.6"/>
          <polygon points="192,98 278,98 264,172 204,172" fill="#e9d5ff" stroke="#ffffff" stroke-width="1.6"/>
          <text x="93" y="133" text-anchor="middle" fill="#3b0764" font-size="10.6" font-weight="900">SN 연결점</text>
          <text x="93" y="150" text-anchor="middle" fill="#581c87" font-size="9.0" font-weight="800">(SNLP 패드)</text>
          <text x="234" y="133" text-anchor="middle" fill="#3b0764" font-size="10.6" font-weight="900">SNLP</text>
          <text x="234" y="150" text-anchor="middle" fill="#581c87" font-size="9.0" font-weight="800">(벌집 재배치)</text>
          <text x="163" y="140" text-anchor="middle" fill="#083344" font-size="8.8" font-weight="900">💎Iso</text>

          <!-- RIGHT (PERI & BL STRAP): M0 (Metal 0) Tungsten Wiring + [X] Contacts to Peri S/D & Bit Line! -->
          <rect x="304" y="98" width="164" height="58" rx="5" fill="url(#wG)" stroke="#ffffff" stroke-width="1.8"/>
          <text x="386" y="124" text-anchor="middle" fill="#1c1917" font-size="11.8" font-weight="900">★ M0 (Metal 0)</text>
          <text x="386" y="142" text-anchor="middle" fill="#451a03" font-size="9.2" font-weight="800">페리 S/D · BL 최하단 배선</text>
          <!-- Peri contacts dropping down to GBL(BL) strap & Peri S/D! -->
          <rect x="322" y="156" width="24" height="84" fill="#e2e8f0" stroke="#fbbf24" stroke-width="1.2"/>
          <rect x="424" y="156" width="24" height="176" fill="#e2e8f0" stroke="#fbbf24" stroke-width="1.2"/>
          <text x="378" y="204" text-anchor="middle" fill="#fde68a" font-size="8.8" font-weight="800">← BL·페리 콘택</text>

          <!-- Muted lower 01~09층 -->
          <rect x="68" y="172" width="54" height="84" fill="#6b21a8" opacity="0.45"/>
          <rect x="208" y="172" width="54" height="84" fill="#6b21a8" opacity="0.45"/>
          <text x="95" y="218" text-anchor="middle" fill="#d8b4fe" font-size="9.0" font-weight="700">09층 SNC2</text>
          <rect x="142" y="180" width="44" height="152" fill="#475569" opacity="0.32"/>
          <rect x="310" y="240" width="52" height="92" fill="#ef4444" opacity="0.42"/>
          <text x="336" y="288" text-anchor="middle" fill="#fecaca" font-size="8.5" font-weight="700">06층 BL/PeriG</text>
          <rect x="42" y="332" width="244" height="68" rx="4" fill="#1e3a8a" opacity="0.36"/>
          <rect x="304" y="332" width="164" height="68" rx="4" fill="#1e40af" opacity="0.58"/>
          <rect x="414" y="332" width="44" height="24" fill="#38bdf8" opacity="0.85"/>
          <text x="360" y="376" text-anchor="middle" fill="#fde68a" font-size="9.5" font-weight="800">페리 S/D 직결!</text>
          <text x="164" y="376" text-anchor="middle" fill="#93c5fd" font-size="10.0" font-weight="700">01~09층 셀 하부 (기존 층)</text>
        """
        callouts = [
            (444, 84, "#22d3ee", "💎 NIT 퍼니스", "60층 커패시터 공사 대비 방수 바닥판 (SN ESL SiN)", [
                "M0와 셀 패드 위를 통째로 덮어 봉인하는 치밀한 퍼니스 질화막(식각정지막)입니다.",
                "바로 다음 End 구간(11~14층 SN)의 깊은 식각과 불산 약품으로부터 하부를 지킵니다!",
            ]),
            (456, 126, "#fde047", "★ 뉴스룸 핵심", "SN보다 먼저 만드는 M0! (페리 S/D · 비트라인 연결 배선)", [
                "SK하이닉스 뉴스룸 공식 순서(SNC → M0 → SN → MLM)의 핵심 포인트입니다!",
                "옥상이 아니라 60층 커패시터(SN)를 올리기 직전에 페리 영역 S/D 연결점과",
                "비트라인 연결 배선(M0 · 텅스텐)을 낮은 높이에서 먼저 깔끔하게 완성합니다!",
            ]),
            (272, 136, "#e9d5ff", "🎯 셀 SN 연결점", "스토리지 노드 연결점 (SNLP 벌집 패드 & 💎 LP Iso SiN)", [
                "같은 M0 단계에서 셀 영역엔 SNC2와 위층 SN을 이어줄 벌집 받침판(SNLP)을 깝니다.",
                "패드 사이 홈은 💎 퍼니스/ALD 질화막(LP Iso SiN)으로 빈틈없이 절연합니다.",
            ]),
            (446, 266, "#fbbf24", "💡 왜 SN 전인가요?", "60층 커패시터를 먼저 지으면 페리 구멍을 못 뚫기 때문!", [
                "만약 60층 높이 SN을 먼저 쌓은 뒤 페리 S/D에 구멍을 뚫으려면 깊이가 너무 깊어져",
                "바닥이 막히는 Not Open이 납니다. 그래서 낮은 지금 M0를 미리 깔아두는 것입니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "10층 [Middle · M0] · M0 (Metal 0 · 페리 S/D·BL 연결점 & 셀 SN 연결점 동시 형성!)",
            "#fde047",
            scene,
            callouts,
            "Middle Etch 3단계 마무리 — 60층 SN 시공 직전에 페리 S/D 연결점·BL 연결점·셀 SN 연결점(SNLP) 완성!",
        )

    if floor_no == 11:
        scene = """
          <!-- Hard-mask bar on top + Tall 60-story Mold Oxide + 3 glowing Supporter SiN beams -->
          <rect x="46" y="54" width="38" height="12" rx="2" fill="#a855f7"/>
          <rect x="142" y="54" width="88" height="12" rx="2" fill="#a855f7"/>
          <rect x="284" y="54" width="88" height="12" rx="2" fill="#a855f7"/>
          <rect x="426" y="54" width="42" height="12" rx="2" fill="#a855f7"/>
          <text x="186" y="63" text-anchor="middle" fill="#ffffff" font-size="7.8" font-weight="900">Hard-mask</text>

          <rect x="46" y="66" width="422" height="288" rx="5" fill="rgba(56,189,248,0.16)" stroke="rgba(148,163,184,0.38)"/>
          <rect x="46" y="76" width="422" height="16" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="46" y="174" width="422" height="16" fill="url(#nitG)" filter="url(#gCyan)"/>
          <rect x="46" y="274" width="422" height="16" fill="url(#nitG)" filter="url(#gCyan)"/>
          <text x="186" y="132" text-anchor="middle" fill="#e2e8f0" font-size="10.5" font-weight="800">임시 유리 거푸집</text>
          <text x="186" y="149" text-anchor="middle" fill="#94a3b8" font-size="9.5" font-weight="700">(Mold 산화막 · SiO₂)</text>
          <text x="186" y="228" text-anchor="middle" fill="#67e8f9" font-size="10" font-weight="800">💎 중층 Supporter</text>

          <!-- 3 Drilled 60:1 HARC empty holes -->
          <rect x="92" y="54" width="46" height="302" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.6" stroke-dasharray="5,3"/>
          <rect x="234" y="54" width="46" height="302" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.6" stroke-dasharray="5,3"/>
          <rect x="376" y="54" width="46" height="302" fill="#0b1220" stroke="#7dd3fc" stroke-width="1.6" stroke-dasharray="5,3"/>
          <text x="115" y="210" text-anchor="middle" fill="#7dd3fc" font-size="10.2" font-weight="900">60:1</text>
          <text x="115" y="228" text-anchor="middle" fill="#7dd3fc" font-size="9.2" font-weight="700">식각 홀</text>
          <text x="257" y="210" text-anchor="middle" fill="#7dd3fc" font-size="10.2" font-weight="900">Profile</text>
          <text x="257" y="228" text-anchor="middle" fill="#7dd3fc" font-size="9.2" font-weight="700">수직 관통</text>

          <!-- Muted 10층 M0 / SNLP base -->
          <rect x="42" y="354" width="430" height="48" rx="4" fill="#164e63" opacity="0.58"/>
          <rect x="78" y="354" width="74" height="32" rx="4" fill="#c084fc" opacity="0.70"/>
          <rect x="220" y="354" width="74" height="32" rx="4" fill="#c084fc" opacity="0.70"/>
          <rect x="362" y="354" width="74" height="32" rx="4" fill="#c084fc" opacity="0.70"/>
          <text x="257" y="375" text-anchor="middle" fill="#ffffff" font-size="9.2" font-weight="800">10층 M0(SNLP)</text>
        """
        callouts = [
            (366, 60, "#c084fc", "🛡️ Hard-mask", "고선택비 하드마스크(Hard-mask) 패턴 전사", [
                "End Etch의 꽃인 SN 식각 시작! 감광액만으론 60층 깊이를 파낼 마진이 부족해",
                "감광액 아래 선택비가 높은 하드마스크를 겹겹이 깔아 수직 홀을 조각합니다.",
            ]),
            (448, 84, "#22d3ee", "💎 NIT 퍼니스", "상·중·하 3단 질화막 지지망 (3-Tier Supporter SiN)", [
                "몰드 거푸집 사이에 미리 끼워 넣는 '불산 약품에 절대 안 녹는 KE 퍼니스 SiN'입니다.",
                "막 응력(Stress)을 정밀 튜닝해 나중에 거푸집을 빼도 기둥이 안 휘게 붙잡습니다!",
            ]),
            (399, 224, "#38bdf8", "🎯 APC·ADCC·LSR", "Not Open(막힘) vs Bridge(붙음) 극한 마진 & 장비 제어", [
                "홀이 작으면 바닥이 막히는 'Not Open', 크면 옆 홀과 붙는 'Bridge'가 발생합니다!",
                "SK하이닉스는 APC(자동조절)·ADCC(경시성 제어)·LSR(빛 반사 깊이 계측)로 잡습니다.",
            ]),
            (399, 366, "#d8b4fe", "⚡ 바닥 정밀 개구", "10층 M0 셀 연결점(SNLP) 위에 정확히 착륙", [
                "10층 방수 바닥판(ESL SiN)에서 식각을 멈춘 뒤 마지막에 SNLP 상단만 깨끗이 엽니다.",
                "옆 페리 영역(10층 M0 배선)은 몰드 절연막 아래 안전하게 보호된 상태입니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "11층 [End · SN] · SN 몰드 & 3단 Supporter SiN (하드마스크 · 고종횡비 홀 식각)",
            "#2dd4bf",
            scene,
            callouts,
            "End Etch 1단계(SN 식각) — 하드마스크와 APC·ADCC·LSR 제어로 Not Open/Bridge 없이 60:1 수직 홀 타공",
        )

    if floor_no == 12:
        # Includes mini Newsroom SN Cross-Section SEM inset!
        sem_bars = "".join(
            f'<rect x="{316 + i * 13}" y="62" width="7.5" height="58" fill="#475569"/>'
            for i in range(9)
        )
        scene = f"""
          <!-- Mini inset replicating SK Hynix Newsroom SN greyscale cross-section SEM photo! -->
          <rect x="304" y="48" width="154" height="78" rx="6" fill="#e2e8f0" stroke="#34d399" stroke-width="1.8"/>
          {sem_bars}
          <rect x="306" y="66" width="150" height="5" fill="#94a3b8"/>
          <rect x="306" y="86" width="150" height="5" fill="#94a3b8"/>
          <rect x="306" y="48" width="154" height="14" rx="4" fill="#0f172a"/>
          <text x="381" y="58" text-anchor="middle" fill="#6ee7b7" font-size="8.2" font-weight="900">뉴스룸 SN 실제 단면 SEM</text>

          <!-- Main Cross-section -->
          <rect x="46" y="80" width="244" height="12" fill="#0891b2" opacity="0.72"/>
          <rect x="46" y="180" width="422" height="12" fill="#0891b2" opacity="0.72"/>
          <rect x="46" y="278" width="422" height="12" fill="#0891b2" opacity="0.72"/>
          <text x="176" y="232" text-anchor="middle" fill="#94a3b8" font-size="9.8" font-weight="800">거푸집 녹여낸</text>
          <text x="176" y="248" text-anchor="middle" fill="#94a3b8" font-size="9.8" font-weight="800">빈 허공 (Dip-out)</text>

          <!-- NEW: Standing Emerald SN (TiN) Pillars! -->
          <rect x="86" y="70" width="46" height="286" rx="4" fill="url(#snG)" stroke="#6ee7b7" stroke-width="2"/>
          <rect x="224" y="70" width="46" height="286" rx="4" fill="url(#snG)" stroke="#6ee7b7" stroke-width="2"/>
          <rect x="366" y="142" width="46" height="214" rx="4" fill="url(#snG)" stroke="#6ee7b7" stroke-width="2"/>
          <text x="109" y="220" text-anchor="middle" fill="#022c22" font-size="13.5" font-weight="900">SN</text>
          <text x="109" y="238" text-anchor="middle" fill="#064e3b" font-size="9.5" font-weight="800">(하부전극)</text>
          <text x="247" y="220" text-anchor="middle" fill="#022c22" font-size="13.5" font-weight="900">SN</text>
          <text x="247" y="238" text-anchor="middle" fill="#064e3b" font-size="9.5" font-weight="800">(TiN)</text>
          <text x="389" y="228" text-anchor="middle" fill="#022c22" font-size="13" font-weight="900">SN</text>

          <rect x="42" y="356" width="430" height="46" rx="4" fill="#164e63" opacity="0.48"/>
          <rect x="72" y="356" width="74" height="30" rx="4" fill="#a855f7" opacity="0.58"/>
          <rect x="210" y="356" width="74" height="30" rx="4" fill="#a855f7" opacity="0.58"/>
          <rect x="352" y="356" width="74" height="30" rx="4" fill="#a855f7" opacity="0.58"/>
          <text x="247" y="376" text-anchor="middle" fill="#e9d5ff" font-size="9.2" font-weight="700">10층 M0(SNLP)</text>
        """
        callouts = [
            (452, 86, "#6ee7b7", "📸 뉴스룸 단면SEM", "뉴스룸 End Etch 원형 사진 속 수직 기둥 + 수평 띠!", [
                "SK하이닉스 뉴스룸 SN 원형 사진(우상단 재현)에 찍힌 빽빽한 회색 기둥들이 SN이고,",
                "기둥 상단·중상단을 가로로 묶고 있는 가로줄이 바로 💎 Supporter 질화막입니다!",
            ]),
            (406, 184, "#34d399", "🔋 하부전극 SN", "데이터를 저장하는 유전체의 하부 전극 (Storage Node)", [
                "뉴스룸 공식 정의 그대로 '데이터 저장을 위한 유전체의 하부 전극(ALD TiN)'입니다.",
                "전하(물)가 가득 차면 '1', 비어 있으면 '0'을 기억하는 60층 초고층 그릇입니다.",
            ]),
            (320, 240, "#94a3b8", "🧪 선택적 식각", "불산(HF)으로 몰드 거푸집만 녹여낸 빈 허공 (Dip-out)", [
                "높은 식각 선택비 덕분에 유리 거푸집(SiO₂)만 녹고 TiN 기둥과 SiN 지지망은 남습니다.",
                "거푸집을 빼내 기둥 바깥 표면까지 활용해야 셀 캐퍼시티(저장 용량)가 확보됩니다!",
            ]),
            (399, 368, "#c084fc", "🏠 Leaning 방어", "표면장력 쓰러짐(Leaning · Bridge) 없는 개별 독립 직립", [
                "기둥이 휘어 옆 기둥과 닿으면(Bridge) 두 셀의 0·1 데이터가 섞여 불량이 납니다.",
                "3단 Supporter와 초임계 건조 기술로 수백억 개 기둥을 한 치 흐트러짐 없이 세웁니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "12층 [End · SN] · SN (Storage Node · 뉴스룸 단면 SEM 속 초고층 데이터 저장 하부전극)",
            "#10b981",
            scene,
            callouts,
            "ALD TiN 하부전극 증착 후 몰드만 선택 제거 — 뉴스룸 단면 SEM 사진처럼 Supporter가 기둥 직립 유지",
        )

    if floor_no == 13:
        scene = """
          <rect x="46" y="76" width="422" height="10" fill="#0891b2" opacity="0.35"/>
          <rect x="46" y="178" width="422" height="10" fill="#0891b2" opacity="0.35"/>
          <rect x="46" y="278" width="422" height="10" fill="#0891b2" opacity="0.35"/>
          <rect x="96" y="70" width="38" height="286" rx="3" fill="#065f46" opacity="0.62"/>
          <rect x="238" y="70" width="38" height="286" rx="3" fill="#065f46" opacity="0.62"/>
          <rect x="380" y="70" width="38" height="286" rx="3" fill="#065f46" opacity="0.62"/>
          <text x="115" y="224" text-anchor="middle" fill="#a7f3d0" font-size="10.5" font-weight="800">12층 SN</text>
          <text x="257" y="224" text-anchor="middle" fill="#a7f3d0" font-size="10.5" font-weight="800">12층 SN</text>

          <rect x="89" y="62" width="52" height="294" rx="6" fill="none" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <rect x="231" y="62" width="52" height="294" rx="6" fill="none" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>
          <rect x="373" y="62" width="52" height="294" rx="6" fill="none" stroke="#22d3ee" stroke-width="5.5" filter="url(#gCyan)"/>

          <rect x="292" y="96" width="72" height="68" rx="6" fill="rgba(15,23,42,0.95)" stroke="#67e8f9" stroke-width="1.4"/>
          <rect x="300" y="106" width="16" height="48" fill="#0ea5e9"/>
          <rect x="320" y="106" width="16" height="48" fill="#e0f2fe"/>
          <rect x="340" y="106" width="16" height="48" fill="#0ea5e9"/>
          <text x="328" y="91" text-anchor="middle" fill="#67e8f9" font-size="9.2" font-weight="900">Z-A-Z 유전체</text>

          <rect x="42" y="356" width="430" height="46" rx="4" fill="#164e63" opacity="0.40"/>
          <text x="235" y="384" text-anchor="middle" fill="#94a3b8" font-size="10.6" font-weight="700">10~12층 M0 및 스토리지 노드 하부전극 (기존 층)</text>
        """
        callouts = [
            (360, 128, "#67e8f9", "🔬 ZAZ 유전체", "데이터 저장을 위한 3중 나노 유전체 (ZrO₂/Al₂O₃/ZrO₂)", [
                "스토리지 노드(하부전극) 표면을 감싸 실제로 전기 에너지를 붙잡아 두는 유전체입니다.",
                "양옆 지르코니아(ZrO₂)가 저장 용량을 키우고, 가운데 끼운 비정질",
                "알루미나(Al₂O₃)가 누설전류가 빠져나갈 틈을 꽉 막아줍니다!",
            ]),
            (425, 222, "#22d3ee", "🔋 캐퍼시티 확보", "초박막 두께로 셀 캐퍼시티(Capacity · 정전용량) 극대화", [
                "두 전극(SN과 PL) 사이에 이 절연 유전체가 끼어 있어야 전하가 모입니다.",
                "일반 산화막보다 유전율이 6배 이상 높은 고유전(High-k) 세라믹을 사용해",
                "좁아진 1a/1b/1cnm 셀에서도 충분한 데이터 저장 용량(Cs)을 달성합니다.",
            ]),
            (425, 322, "#34d399", "🛡️ 산포 제로 ALD", "60층 깊은 골짜기 바닥까지 원자 단위 균일 증착", [
                "수백억 개 기둥 중 핀홀(바늘구멍) 하나만 생겨도 그 셀은 불량이 됩니다.",
                "원자층 증착(ALD)으로 상단부터 60층 최하단까지 산포 없는 두께로 코팅합니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "13층 [End · SN] · SN 유전체 (Diel / ZAZ · 스토리지 노드 위 초박막 전하저장 유전체)",
            "#22d3ee",
            scene,
            callouts,
            "하부전극(SN) 외벽 전체에 ZrO₂/Al₂O₃/ZrO₂ 고유전체를 원자 단위로 입혀 누설 없는 저장 용량 확보",
        )

    if floor_no == 14:
        scene = """
          <rect x="46" y="60" width="422" height="298" rx="6" fill="rgba(236,72,153,0.36)" stroke="#f472b6" stroke-width="2.2" filter="url(#gMag)"/>
          <rect x="46" y="56" width="422" height="38" rx="5" fill="url(#polyG)"/>
          <text x="230" y="80" text-anchor="middle" fill="#ffffff" font-size="11.6" font-weight="900">🟣 14층 PL 상부전극 (셀 영역 캐퍼시티 최종 완성!)</text>

          <rect x="92" y="102" width="46" height="256" rx="4" fill="#065f46" stroke="#22d3ee" stroke-width="2.2" opacity="0.72"/>
          <rect x="234" y="102" width="46" height="256" rx="4" fill="#065f46" stroke="#22d3ee" stroke-width="2.2" opacity="0.72"/>
          <rect x="376" y="102" width="46" height="256" rx="4" fill="#065f46" stroke="#22d3ee" stroke-width="2.2" opacity="0.72"/>
          <text x="115" y="232" text-anchor="middle" fill="#a7f3d0" font-size="10.2" font-weight="800">SN+유전체</text>
          <text x="185" y="196" text-anchor="middle" fill="#fce7f3" font-size="10.2" font-weight="900">🟣 기둥 사이</text>
          <text x="185" y="214" text-anchor="middle" fill="#fce7f3" font-size="10.2" font-weight="900">100% 매립!</text>
          <text x="185" y="232" text-anchor="middle" fill="#fbcfe8" font-size="9.2" font-weight="700">(SiGe / Poly)</text>

          <rect x="42" y="358" width="430" height="44" rx="4" fill="#164e63" opacity="0.40"/>
          <text x="235" y="385" text-anchor="middle" fill="#94a3b8" font-size="10.6" font-weight="700">10~13층 M0 · SN 하부전극 · 유전체 (기존 층)</text>
        """
        callouts = [
            (448, 75, "#f472b6", "⚡ 상부 공통전극", "셀 영역의 캐퍼시티(Capacity)를 완성하는 공통 지붕 (PL)", [
                "하부전극(SN)은 셀마다 나뉘어 있지만 상부전극(PL)은 셀 블록 전체를 한 장으로 덮습니다.",
                "절반 전압(VDD/2)을 걸어 유전체 스트레스를 반으로 낮추고 셀 커패시터를 완성합니다!",
            ]),
            (328, 172, "#e879f9", "🟣 POLY 퍼니스", "60층 기둥 사이 초미세 틈새 100% 매립 (SiGe / Poly)", [
                "KE 대용량 퍼니스(LP-CVD)로 60층 기둥 사이 좁고 깊은 미로를 빈틈없이 채웁니다.",
                "내부 기포(Void) 없이 통짜 블록으로 굳혀 기둥 진동과 휨을 완벽히 잡아줍니다!",
            ]),
            (328, 256, "#fb7185", "🌡️ 셀 영역 한정", "페리(Peri) 영역 위엔 안 덮이도록 셀 경계만 정밀 식각", [
                "저온 보론 도핑 SiGe로 유전체 열손상을 막으며 증착한 뒤, 셀(Cell) 영역 위에만",
                "상부전극(PL)이 남도록 페리(Peri) 영역 위는 깔끔하게 식각해 정리합니다.",
            ]),
            (420, 322, "#22d3ee", "🏆 SN 단계 완료", "뉴스룸 End Etch 1단계 'SN 공정(셀 캐퍼시티 완성)' 달성!", [
                "이제 데이터를 저장하는 셀 커패시터 공사가 모두 끝났습니다! 마지막 남은 공정은",
                "뉴스룸 8번째 단계인 'MLM(Multi Layer Metal · 외부 전원 & 내부 배선)'뿐입니다.",
            ]),
        ]
        return _annotated_floor_svg(
            "14층 [End · SN] · PL / Plate (상부 공통전극 매립으로 셀 영역 캐퍼시티 최종 완성!)",
            "#f472b6",
            scene,
            callouts,
            "End Etch 1단계(SN 완공) — 🟣 KE 퍼니스 SiGe/Poly로 기둥 사이를 100% 채워 셀 커패시터 완성",
        )

    if floor_no == 15:
        # 15층 [End · MLM 1단계]: MC / MLC vertical contacts landing on BOTH 14층 Cell PL AND 10층 Peri M0!
        scene = """
          <text x="172" y="76" text-anchor="middle" fill="#a7f3d0" font-size="10.2" font-weight="800">◀ 셀(Cell): 높은 14층 PL 위</text>
          <text x="404" y="76" text-anchor="middle" fill="#fde047" font-size="10.2" font-weight="800">페리(Peri): 10층 M0 위 ▶</text>
          <line x1="330" y1="62" x2="330" y2="398" stroke="rgba(250,204,21,0.30)" stroke-dasharray="5,4"/>

          <!-- Thick planarized upper ILD oxide covering both tall Cell CAP and low Peri M0 -->
          <rect x="44" y="114" width="426" height="222" rx="4" fill="rgba(148,163,184,0.14)" stroke="rgba(148,163,184,0.28)"/>
          <line x1="44" y1="114" x2="470" y2="114" stroke="#38bdf8" stroke-width="2" stroke-dasharray="6,3"/>

          <!-- Shallow Cell MLC plugs landing on tall 14층 PL roof (y=114..216) -->
          <rect x="96" y="114" width="36" height="102" rx="3" fill="#f1f5f9" stroke="#38bdf8" stroke-width="2"/>
          <rect x="228" y="114" width="36" height="102" rx="3" fill="#f1f5f9" stroke="#38bdf8" stroke-width="2"/>
          <text x="114" y="170" text-anchor="middle" fill="#0f172a" font-size="10.2" font-weight="900">MLC</text>
          <text x="246" y="170" text-anchor="middle" fill="#0f172a" font-size="10.2" font-weight="900">MLC</text>

          <!-- Tall Cell 14층 PL + SN block (y=216..340) -->
          <rect x="48" y="216" width="272" height="124" rx="5" fill="#065f46" opacity="0.62"/>
          <rect x="48" y="214" width="272" height="10" rx="2" fill="#be185d" opacity="0.80"/>
          <text x="184" y="280" text-anchor="middle" fill="#a7f3d0" font-size="10.8" font-weight="800">11~14층 셀 커패시터 블록</text>
          <text x="184" y="298" text-anchor="middle" fill="#fbcfe8" font-size="9.5" font-weight="700">(상단 = 14층 PL 지붕)</text>

          <!-- Deep Peri MC/MLC plug dropping ALL THE WAY down to 10층 M0 pad (y=114..314)! -->
          <rect x="386" y="114" width="38" height="200" rx="3" fill="#f1f5f9" stroke="#38bdf8" stroke-width="2.2"/>
          <text x="405" y="218" text-anchor="middle" fill="#0f172a" font-size="10.2" font-weight="900">MC</text>

          <!-- 10층 M0 pad waiting safely at y=314..340 in Peri! -->
          <rect x="346" y="314" width="118" height="26" rx="4" fill="#fde047" stroke="#ffffff" stroke-width="1.3"/>
          <text x="405" y="331" text-anchor="middle" fill="#1c1917" font-size="9.8" font-weight="900">10층 페리 M0 배선</text>

          <rect x="44" y="344" width="426" height="58" rx="4" fill="#334155" opacity="0.42"/>
          <text x="257" y="378" text-anchor="middle" fill="#94a3b8" font-size="10.6" font-weight="700">01~10층 하부 셀 및 페리 S/D·M0 (기존 층)</text>
        """
        callouts = [
            (422, 118, "#38bdf8", "⚙️ MLM 시작", "단차를 평평하게 덮고 맞춘 상부 다층배선(MLM) 출발면", [
                "셀에는 60층 커패시터가 솟아 있고 페리에는 커패시터가 없어 큰 높이차가 생깁니다.",
                "두꺼운 절연막을 덮고 CMP로 수평을 맞춘 뒤 옥상 다층배선(MLM) 공사를 시작합니다!",
            ]),
            (262, 168, "#e2e8f0", "⚡ 셀 PL 인출", "높은 14층 커패시터 지붕(PL)에 꽂히는 짧은 수직 콘택", [
                "셀 영역에서는 바로 아래 14층 상부전극(PL) 지붕까지의 거리가 가까워",
                "짧은 수직 텅스텐 기둥(MLC)으로 기준 전압(VDD/2) 공급 통로를 연결합니다.",
            ]),
            (422, 232, "#fde047", "🔌 10층 M0 합류!", "10층에서 미리 깔아둔 페리 M0 배선까지 내려가는 깊은 콘택!", [
                "오른쪽 깊은 기둥(MC)이 10층에서 미리 만들어 둔 노란 '페리 M0 배선'에 착륙합니다!",
                "10층에서 M0가 미리 넓은 착륙장을 만들어 둔 덕분에 이 깊은 구멍도 Not Open 없이",
                "정확히 연결되어 셀과 페리 회로가 옥상에서 하나로 만납니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "15층 [End · MLM] · MLM 하부 수직 콘택 (MC / MLC · 14층 셀 PL 및 10층 페리 M0 인출!)",
            "#cbd5e1",
            scene,
            callouts,
            "End Etch 2단계(MLM 시작) — 높은 셀 상부전극(PL)과 낮은 10층 페리 M0 배선을 옥상으로 동시에 인출!",
        )

    if floor_no == 16:
        # 16층 [End · MLM]: M1 (Multi Layer Metal 1층 내부 구리 배선) — NO duplicate M0!
        scene = """
          <text x="257" y="88" text-anchor="middle" fill="#fdba74" font-size="11" font-weight="800">셀(Cell)과 페리(Peri) 신호를 고속으로 엮는 MLM 1층 구리 내부 배선(M1)!</text>
          <!-- Low-k SiCN cap on top of M1 -->
          <rect x="56" y="132" width="166" height="10" rx="2" fill="url(#nitG)"/>
          <rect x="242" y="132" width="214" height="10" rx="2" fill="url(#nitG)"/>
          <!-- NEW: M1 Copper internal interconnect bars -->
          <rect x="56" y="142" width="166" height="48" rx="5" fill="url(#cuG)" stroke="#fed7aa" stroke-width="1.8"/>
          <rect x="242" y="142" width="214" height="48" rx="5" fill="url(#cuG)" stroke="#fed7aa" stroke-width="1.8"/>
          <text x="139" y="171" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">M1 내부 배선 (Cu)</text>
          <text x="349" y="171" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="900">M1 다층 금속배선 (구리 Cu)</text>

          <!-- Muted 15층 MC/MLC pillars + 14층 PL + 10층 M0 below -->
          <rect x="98" y="190" width="32" height="94" fill="#94a3b8" opacity="0.58"/>
          <rect x="256" y="190" width="32" height="94" fill="#94a3b8" opacity="0.58"/>
          <rect x="392" y="190" width="32" height="148" fill="#94a3b8" opacity="0.58"/>
          <text x="184" y="242" text-anchor="middle" fill="#cbd5e1" font-size="9.8" font-weight="700">15층 MLC/MC</text>

          <rect x="46" y="284" width="276" height="62" rx="4" fill="#065f46" opacity="0.45"/>
          <text x="184" y="320" text-anchor="middle" fill="#a7f3d0" font-size="10" font-weight="700">14층 셀 커패시터(PL)</text>
          <rect x="346" y="338" width="116" height="22" rx="3" fill="#eab308" opacity="0.62"/>
          <text x="404" y="353" text-anchor="middle" fill="#1c1917" font-size="8.8" font-weight="900">10층 페리 M0</text>
          <rect x="44" y="364" width="426" height="38" rx="4" fill="#334155" opacity="0.38"/>
          <text x="257" y="388" text-anchor="middle" fill="#94a3b8" font-size="10.2" font-weight="700">01~15층 하부 공정 완료 영역 (기존 층)</text>
        """
        callouts = [
            (452, 137, "#22d3ee", "💎 확산방지 SiCN", "구리 원자 번짐을 막는 저온 절연 캡 (PE-SiCN / SiN)", [
                "구리(Cu)는 전기는 최고로 잘 통하지만 절연막 속으로 스며드는 성질이 있습니다.",
                "배선 위를 저온 질화탄화규소(SiCN) 방어막으로 덮어 구리 확산을 봉쇄합니다.",
            ]),
            (452, 168, "#fb923c", "🛣️ MLM 내부 배선", "내부 신호를 초고속으로 연결하는 구리 도로 (M1 · Cu)", [
                "SK하이닉스 뉴스룸 MLM 정의 중 '내부 배선'을 담당하는 첫 구리 다층배선입니다!",
                "10층 M0(텅스텐)보다 저항이 훨씬 낮은 구리 도금(Dual Damascene)으로 신호 지연을 줄입니다.",
            ]),
            (422, 266, "#cbd5e1", "🔌 셀 ↔ 페리 통합", "셀 영역(PL)과 페리 영역(10층 M0)이 구리 고속도로로 연결!", [
                "10층에서 깔아둔 페리 M0 배선이 15층 수직 기둥(MC)을 타고 올라와 M1과 직결됩니다.",
                "이제 마지막 17층에서 외부 공급 전원 버스(M2+)만 얹으면 전공정이 최종 마무리됩니다!",
            ]),
        ]
        return _annotated_floor_svg(
            "16층 [End · MLM] · M1 (Multi Layer Metal · 셀과 페리를 잇는 저저항 구리 내부 배선)",
            "#f97316",
            scene,
            callouts,
            "End Etch 2단계(MLM 내부 배선) — 15층 수직 콘택 위에 저저항 구리(Cu) M1 배선을 깔아 내부 회로 연결",
        )

    # floor_no == 17: MLM External Power Supply (M2+/M3) finishing wafer fab + HBM 8~16H Stack (TSV + MR-MUF)
    dies = "".join(
        f'<rect x="308" y="{312 - i * 27}" width="150" height="16" rx="2.5" fill="#2563eb" stroke="#93c5fd" stroke-width="0.9"/>'
        for i in range(8)
    )
    tsvs = "".join(
        f'<rect x="{tx}" y="114" width="8" height="236" fill="url(#cuG)"/>'
        for tx in (348, 380, 412)
    )
    scene = f"""
      <!-- Left half: MLM External Power Bus (M2+) + Passivation SiN -->
      <text x="148" y="60" text-anchor="middle" fill="#fb923c" font-size="10.5" font-weight="900">① MLM 전공정 최종 마무리</text>
      <rect x="36" y="70" width="224" height="18" rx="3" fill="url(#nitG)" filter="url(#gCyan)"/>
      <text x="148" y="83" text-anchor="middle" fill="#083344" font-size="9.4" font-weight="900">💎 Passivation SiN 보호막</text>

      <rect x="36" y="94" width="224" height="44" rx="4" fill="url(#cuG)"/>
      <rect x="218" y="108" width="18" height="14" rx="2" fill="#fde047"/>
      <text x="132" y="121" text-anchor="middle" fill="#ffffff" font-size="11.0" font-weight="900">M2+ 외부 공급 전원선</text>
      <rect x="136" y="138" width="24" height="28" fill="#fb923c"/>

      <!-- Muted 16층 M1 + 15층 MC + 01~14층 below -->
      <rect x="46" y="166" width="204" height="30" rx="4" fill="#ea580c" opacity="0.52"/>
      <text x="148" y="185" text-anchor="middle" fill="#fed7aa" font-size="9.8" font-weight="800">16층 M1 내부 배선</text>
      <rect x="76" y="196" width="18" height="58" fill="#64748b" opacity="0.48"/>
      <rect x="206" y="196" width="18" height="92" fill="#64748b" opacity="0.48"/>
      <rect x="36" y="254" width="150" height="96" rx="4" fill="#065f46" opacity="0.42"/>
      <rect x="192" y="288" width="68" height="20" rx="3" fill="#eab308" opacity="0.52"/>
      <rect x="36" y="352" width="224" height="48" rx="4" fill="#334155" opacity="0.40"/>
      <text x="148" y="380" text-anchor="middle" fill="#94a3b8" font-size="9.6" font-weight="700">ISO→BG→BLC→GBL→SNC→M0→SN 완공</text>

      <!-- Center Divider -->
      <line x1="274" y1="54" x2="274" y2="404" stroke="rgba(148,163,184,0.32)" stroke-dasharray="5,4"/>

      <!-- Right half: HBM 8~16H Stack with TSV + MR-MUF -->
      <text x="383" y="60" text-anchor="middle" fill="#fcd34d" font-size="10.5" font-weight="900">② HBM 적층 (TSV · MR-MUF)</text>
      <rect x="294" y="96" width="178" height="252" rx="7" fill="rgba(245,158,11,0.26)" stroke="#fbbf24" stroke-width="1.5"/>
      {dies}
      {tsvs}
      <rect x="298" y="348" width="170" height="52" rx="5" fill="#0f766e" stroke="#2dd4bf" stroke-width="1.4"/>
      <text x="383" y="372" text-anchor="middle" fill="#ccfbf1" font-size="10.2" font-weight="900">Base Logic Die</text>
      <text x="383" y="389" text-anchor="middle" fill="#99f6e4" font-size="8.8" font-weight="700">(하단 컨트롤러 로직 다이)</text>
    """
    callouts = [
        (256, 79, "#22d3ee", "💎 전공정 마감", "최상층 방수·방청 보호 코팅 (Passivation SiN)", [
            "구리 배선이 공기 중 수분·산소에 부식되지 않게 단단한 질화막으로 최종 코팅합니다.",
            "이 막을 덮고 패드 창만 열면 SK하이닉스 8단계(ISO~MLM) 웨이퍼 전공정 완료!",
        ]),
        (256, 116, "#fb923c", "⚡ 외부 공급 전원", "외부 공급 전원과 최상부 배선 (MLM · M2+ Power Bus)", [
            "뉴스룸 MLM CAD 사진의 굵은 스트랩과 노란 패드[☒]가 바로 이 외부 전원선입니다!",
            "외부 전원(VDD/VSS)을 전압 강하(IR Drop) 없이 칩 전역에 넉넉하게 공급합니다.",
        ]),
        (416, 178, "#f97316", "🏢 HBM 수직관통", "칩 8~16장을 수직 관통하는 고속 통로 (HBM TSV)", [
            "전공정이 끝난 DRAM을 종이보다 얇게 갈아 아파트처럼 쌓고 뚫은 구리 기둥입니다.",
            "수천 개 데이터 통로(HBM4 2048-bit)를 한꺼번에 열어 AI 연산 속도를 극대화합니다!",
        ]),
        (468, 268, "#fbbf24", "🏆 SK하이닉스 1위", "방열 액상 몰딩 접합 (Advanced MR-MUF)", [
            "적층된 칩들을 일괄 접합한 뒤 층 사이 틈새에 고방열 액상 보호재를 빈틈없이 채웁니다.",
            "열 방출과 휨(Warpage) 제어력이 뛰어나 SK하이닉스 HBM 독주를 이끄는 핵심입니다!",
        ]),
    ]
    return _annotated_floor_svg(
        "17층 [End · MLM & PKG] · MLM 외부 공급 전원(M2+) 마무리 & HBM 적층(TSV · MR-MUF)",
        "#fb923c",
        scene,
        callouts,
        "End Etch 최종 단계(MLM 외부 공급 전원·내부 배선)로 전공정 마무리 → 적층·MR-MUF 패키징 시 HBM 완성!",
    )


def render_floor_diagram_img_html(floor_no: int) -> str:
    """Return a crisp 2x HiDPI inline base64 SVG image for floor_no in 1..17."""
    svg = build_floor_diagram_svg(floor_no)
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'alt="SK하이닉스 DRAM {floor_no:02d}층 화살표 상세 해설 단면도" '
        f'style="width:100%; height:auto; display:block; border-radius:11px; '
        f'border:1px solid rgba(56,189,248,0.34); box-shadow:0 8px 24px rgba(2,6,23,0.18);"/>'
    )
