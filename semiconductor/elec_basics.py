"""⚡ 전기 기초: 전자공학을 배우지 않은 사람을 위한 아주 쉬운 DRAM 전기 설명."""

from __future__ import annotations

import base64
import math

ELEC_REV = "b2_standalone"

_FONT = "-apple-system, BlinkMacSystemFont, 'Pretendard', 'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', sans-serif"


def _compact(html: str) -> str:
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def _svg(body: str, w: int, h: int) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 2}" height="{h * 2}" '
        f'font-family="{_FONT}"><rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>'
    )


def _img(svg: str, alt: str, max_w: int) -> str:
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{alt}" '
        f'style="display:block; width:100%; max-width:{max_w}px; height:auto; margin:0 auto; border-radius:10px;"/>'
    )



ELEC_TOPICS = [
    "1 전압",
    "2 밸브",
    "3 접합",
    "4 읽기",
    "5 누설",
    "6 VBB",
    "7 이름표",
]

_BLUE, _RED, _GREEN, _INK = "#1d4ed8", "#c92a2a", "#2b8a3e", "#1c1917"


def _t(x, y, s, size=20, col=_INK, anchor="middle", w=700) -> str:
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{w}" fill="{col}">{s}</text>'


def _r(x, y, w, h, fill, extra="") -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def _arrow(x1, y1, x2, y2, col, w=6) -> str:
    a = math.atan2(y2 - y1, x2 - x1)
    s = 8 + w * 1.3
    bx, by = x2 - s * math.cos(a), y2 - s * math.sin(a)
    p = f"{x2:.1f},{y2:.1f} {bx - s * .62 * math.sin(a):.1f},{by + s * .62 * math.cos(a):.1f} {bx + s * .62 * math.sin(a):.1f},{by - s * .62 * math.cos(a):.1f}"
    return f'<line x1="{x1}" y1="{y1}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{col}" stroke-width="{w:.1f}"/><polygon points="{p}" fill="{col}"/>'


# ---------------------------------------------------------------- 그림
def _svg_water() -> str:
    b = _r(50, 60, 150, 200, "#fff", f'stroke="{_INK}" stroke-width="4"') + _r(52, 90, 146, 168, "#74c0fc")
    b += _r(440, 60, 150, 200, "#fff", f'stroke="{_INK}" stroke-width="4"') + _r(442, 210, 146, 48, "#74c0fc")
    b += _r(198, 226, 244, 24, "#74c0fc") + _arrow(260, 238, 390, 238, _BLUE, 5)
    b += _r(303, 212, 34, 52, "#868e96", 'rx="4"')
    b += _t(125, 44, "높은 수위 = 높은 전압") + _t(515, 44, "낮은 전압") + _t(320, 200, "저항") + _t(320, 296, "흐르는 물 = 전류")
    return _svg(b, 640, 316)


def _svg_valve() -> str:
    def one(ox, on):
        b = _r(ox + 10, 170, 270, 80, "#ffd8a8") + _r(ox + 10, 170, 80, 40, "#74c0fc") + _r(ox + 200, 170, 80, 40, "#74c0fc")
        b += _r(ox + 90, 160, 110, 10, "#ced4da") + _r(ox + 90, 122, 110, 38, _GREEN if on else "#868e96")
        b += _t(ox + 145, 148, "게이트", 19, "#fff") + _t(ox + 50, 197, "N", 20) + _t(ox + 240, 197, "N", 20) + _t(ox + 145, 236, "P형 바닥(Body)", 18)
        if on:
            b += _r(ox + 88, 171, 114, 9, "#1c7ed6")
        return b + _t(ox + 145, 100, "게이트 전압 높음: 켜짐" if on else "게이트 전압 낮음: 꺼짐", 20) + _t(ox + 145, 282, "전자가 지나갈 길이 생김" if on else "길이 없음", 18, _BLUE if on else "#57534e")
    return _svg(one(10, False) + one(330, True), 640, 300)


def _svg_junction() -> str:
    b = ""
    for oy, gap, lab in ((50, 60, "바이어스 없음"), (190, 150, "역방향 전압: 빈 구역이 넓어지고 전기장이 세짐")):
        b += _t(320, oy - 10, lab, 20) + _r(40, oy, 560, 84, "#ffd8a8") + _r(320, oy, 280, 84, "#a5d8ff")
        b += _r(320 - gap / 2, oy, gap, 84, "#f8f9fa", 'stroke="#868e96" stroke-width="2" stroke-dasharray="6 4"')
        b += _t(120, oy + 50, "P형") + _t(520, oy + 50, "N형") + _t(320, oy + 50, "빈 구역" if gap < 100 else "빈 구역(공핍층)", 18, "#495057")
    return _svg(b, 640, 292)


def _svg_read() -> str:
    b = _r(60, 60, 90, 150, "#fff", f'stroke="{_INK}" stroke-width="4"') + _r(62, 74, 86, 134, "#69db7c")
    b += _r(270, 90, 320, 120, "#fff", f'stroke="{_INK}" stroke-width="4"') + _r(272, 144, 316, 64, "#74c0fc") + _r(272, 136, 316, 8, _RED)
    b += _r(148, 186, 124, 18, "#69db7c") + _r(196, 172, 28, 46, "#868e96", 'rx="4"')
    b += _t(105, 44, "작은 물탱크(SN)") + _t(430, 74, "굵고 긴 수도관(비트라인)") + _t(210, 246, "밸브(셀 트랜지스터)", 18) + _t(430, 246, "수위가 아주 조금 오름(ΔV)", 19, _RED)
    return _svg(b, 640, 266)


def _svg_leak() -> str:
    b = _r(40, 150, 560, 130, "#ffd8a8") + _r(60, 150, 170, 50, "#a5d8ff") + _r(410, 150, 170, 50, "#a5d8ff")
    b += _r(230, 140, 180, 10, "#ced4da") + _r(230, 100, 180, 40, "#868e96") + _t(320, 128, "게이트(꺼짐)", 20, "#fff")
    b += _t(145, 182, "비트라인 쪽", 18) + _t(495, 182, "저장통(SN) 쪽", 18) + _r(480, 40, 30, 110, "#69db7c") + _t(495, 30, "SN", 20)
    b += _arrow(408, 168, 236, 168, _BLUE, 6) + _t(320, 206, "① 밸브 틈", 20, _BLUE)
    b += _arrow(520, 202, 520, 262, _RED, 6) + _t(462, 240, "② 바닥 벽", 20, _RED)
    b += _arrow(420, 196, 380, 250, "#9c36b5", 6) + _t(300, 262, "③ 게이트 옆 모서리", 20, "#9c36b5")
    b += _t(320, 306, "바닥(Body) · VBB가 걸리는 곳", 19)
    return _svg(b, 640, 322)


def _leaks(v: float) -> tuple[float, float]:
    """개념용 모형: 밸브 틈 누설은 줄고, 바닥 벽 누설은 급하게 는다. 실제 제품 값이 아니다."""
    return 100 * math.exp(-4 * v), 0.361 * math.exp(5 * v)


def _svg_vbb_cell(v: float) -> str:
    sub, jun = _leaks(v)
    y = lambda volt: 210 - volt * 110
    top, zero, body = y(1.1), y(0), y(-v)
    b = f'<line x1="150" y1="{zero}" x2="610" y2="{zero}" stroke="#868e96" stroke-width="2" stroke-dasharray="6 5"/>' + _t(140, zero + 6, "0V", 20, "#57534e", "end")
    b += _r(300, top, 130, zero - top, "#69db7c") + _r(300, zero, 130, 12, "#495057") + _t(365, top + 40, "저장통", 20) + _t(365, top + 66, "1.1V", 20)
    b += _r(180, body + 12, 430, 370 - body - 12, "#ffd8a8") + _t(330, 362, f"바닥(Body) VBB = -{v:.1f}V", 21)
    b += f'<line x1="560" y1="{top}" x2="560" y2="{body + 12}" stroke="{_INK}" stroke-width="3"/><line x1="546" y1="{top}" x2="574" y2="{top}" stroke="{_INK}" stroke-width="3"/><line x1="546" y1="{body + 12}" x2="574" y2="{body + 12}" stroke="{_INK}" stroke-width="3"/>'
    b += _t(548, top + 62, "벽이 견디는", 18, _INK, "end") + _t(548, top + 84, f"전압 {1.1 + v:.1f}V", 20, _RED, "end")
    ws, wj = 2 + 1.5 * math.sqrt(sub), 2 + 1.5 * math.sqrt(jun)
    b += _arrow(298, zero - 26, 210, zero - 26, _BLUE, ws) + _t(224, zero - 52, "밸브 틈", 20, _BLUE)
    b += _arrow(365, zero + 6, 365, 338, _RED, min(wj, 22)) + _t(396, 326, "바닥 벽", 20, _RED, "start")
    return _svg(b, 640, 380)


def _svg_vbb_curve(v: float) -> str:
    X = lambda x: 80 + x / 1.2 * 470
    Y = lambda val: 300 - min(val, 110) / 110 * 240
    pts = [i / 50 for i in range(61)]
    line = lambda f, col, w: f'<polyline points="{" ".join(f"{X(p):.1f},{Y(f(p)):.1f}" for p in pts if f(p) <= 110)}" fill="none" stroke="{col}" stroke-width="{w}"/>'
    tot = sum(_leaks(v))
    b = f'<line x1="80" y1="300" x2="560" y2="300" stroke="#868e96" stroke-width="2"/><line x1="80" y1="50" x2="80" y2="300" stroke="#868e96" stroke-width="2"/>'
    b += line(lambda p: _leaks(p)[0], _BLUE, 3) + line(lambda p: _leaks(p)[1], _RED, 3) + line(lambda p: sum(_leaks(p)), _INK, 6)
    b += f'<circle cx="{X(v):.1f}" cy="{Y(tot):.1f}" r="11" fill="#fab005" stroke="{_INK}" stroke-width="3"/>'
    b += _t(320, 34, "새는 양(굵은 선 = 전체)", 20) + _t(215, 130, "밸브 틈", 20, _BLUE) + _t(455, 130, "바닥 벽", 20, _RED)
    b += "".join(_t(X(p), 326, f"-{p:.1f}" if p else "0", 18, "#57534e") for p in (0, 0.3, 0.6, 0.9, 1.2)) + _t(320, 354, "VBB (V) · 오른쪽으로 갈수록 더 낮은 전압", 18)
    return _svg(b, 640, 366)


# ---------------------------------------------------------------- 화면
def _p(s: str) -> str:
    return f'<div style="font-size:1rem; color:#1c1917; line-height:1.75; margin-bottom:12px;">{s}</div>'


def _h(s: str) -> str:
    return f'<div style="font-size:1.04rem; font-weight:800; color:#1c1917; margin:16px 0 5px 0;">{s}</div>'


def _key(s: str) -> str:
    return f'<div style="font-size:1.02rem; font-weight:700; color:#1c1917; line-height:1.65; background:rgba(250,176,5,0.18); border-radius:10px; padding:12px 15px; margin-top:14px;">{s}</div>'


def _table(head: list[str], rows: list[list[str]]) -> str:
    th = "".join(f'<th style="text-align:left; padding:8px 10px; font-size:0.88rem; color:#44403c;">{h}</th>' for h in head)
    tr = "".join(
        '<tr style="border-top:1px solid rgba(28,25,23,0.12); vertical-align:top;">'
        + "".join(f'<td style="padding:9px 10px; font-size:0.96rem; line-height:1.6; color:#1c1917;{" font-weight:800; white-space:nowrap;" if i == 0 else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>"
        for r in rows
    )
    return f'<div style="overflow-x:auto; margin:8px 0;"><table style="width:100%; border-collapse:collapse;"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _card(title: str, body: str) -> str:
    return _compact(f'<div class="glass-card" style="padding:20px 22px; margin:8px 0 12px 0; height:auto;"><div style="max-width:860px;"><div style="font-size:1.3rem; font-weight:800; color:#1c1917; margin-bottom:12px;">{title}</div>{body}</div></div>')


def _src(*links: tuple[str, str]) -> str:
    a = " · ".join(f'<a href="{u}" target="_blank" rel="noopener noreferrer" style="color:#1d4ed8; font-weight:600;">{n}</a>' for n, u in links)
    return f'<div style="font-size:0.87rem; color:#57534e; margin-top:14px; line-height:1.7;"><b>공개 출처</b> {a}</div>'


def render_elec_topic_html(i: int) -> str:
    if i == 0:
        return _card("전압은 수위 차이, 전류는 흐르는 물입니다", _img(_svg_water(), "전압과 전류의 물 비유", 620) + _table(
            ["전기", "물로 바꾸면", "기억할 점"],
            [["전압 (V)", "두 곳의 수위 차이", "항상 두 곳을 비교한 값. 0V는 기준으로 정한 높이"],
             ["전류 (A)", "1초에 흐르는 물의 양", "차이가 있고 길이 있어야 흐름"],
             ["저항 (Ω)", "좁은 관", "좁고 길수록 잘 안 흐름"],
             ["용량 (F)", "물탱크의 바닥 넓이", "넓을수록 같은 수위에서 많이 담음"]])
            + _p("<b>음전압(-0.6V)</b>은 전기가 없다는 뜻이 아닙니다. 기준 높이 0V보다 <b>0.6만큼 더 낮은 곳</b>이라는 뜻입니다. 지하층을 떠올리면 됩니다.")
            + _key("전압은 '높이'가 아니라 '높이 차이'입니다. 이것만 알면 VBB도 이해할 수 있습니다."))
    if i == 1:
        return _card("트랜지스터는 전기로 여닫는 밸브입니다", _img(_svg_valve(), "꺼진 트랜지스터와 켜진 트랜지스터", 620)
            + _p("게이트에 높은 전압을 걸면 바닥 표면에 전자가 모여 길이 생깁니다. 전압을 내리면 길이 사라집니다.")
            + _h("문턱전압(Vth)") + _p("밸브가 열리기 시작하는 전압입니다. <b>높으면</b> 꽉 잠기지만 열기 힘들고, <b>낮으면</b> 쉽게 열리지만 잠가도 조금 샙니다.")
            + _key("DRAM 셀은 빨리 여는 것만큼 꽉 잠그는 것이 중요합니다. 새면 데이터가 사라지기 때문입니다."))
    if i == 2:
        return _card("N형과 P형이 만나면 한쪽으로만 잘 흐르는 벽이 생깁니다", _img(_svg_junction(), "PN 접합과 공핍층", 620)
            + _p("<b>N형</b>은 움직이는 전자가 많은 실리콘, <b>P형</b>은 전자가 들어갈 빈자리(정공)가 많은 실리콘입니다. 둘이 만난 곳을 <b>접합(Junction)</b>이라고 합니다.")
            + _p("만나는 면에서는 전자와 빈자리가 짝을 지어 사라져 <b>빈 구역(공핍층)</b>이 생깁니다. 이 구역이 전기를 막는 벽 역할을 합니다.")
            + _h("역방향 전압") + _p("N형 쪽 전압을 P형 쪽보다 높게 걸면 벽이 전기를 막습니다. DRAM의 저장통(N형)과 바닥(P형)이 바로 이런 상태입니다.")
            + _p("다만 전압 차이가 커질수록 벽 안의 <b>전기장</b>(전자를 잡아당기는 세기)도 세집니다. 너무 세지면 벽이 있어도 전자가 새어 나갑니다.")
            + _key("벽은 막아 주지만, 양쪽 전압 차이가 너무 크면 새기 시작합니다."))
    if i == 3:
        return _card("작은 물탱크의 물을 큰 수도관에 부어 보고 읽습니다", _img(_svg_read(), "셀 읽기 원리", 620)
            + _p("저장통(SN)에 전하가 있으면 1, 없으면 0입니다. 읽을 때는 비트라인을 중간 전압으로 맞춘 뒤 밸브를 엽니다.")
            + _p("비트라인은 길어서 저장통보다 훨씬 많은 전하를 머금습니다. 그래서 전압은 아주 조금만 변합니다. 이 차이를 <b>센스앰프(SA)</b>가 크게 키워 1인지 0인지 판단합니다.")
            + _h("숫자로 보기 (이해용 예시)") + _p("저장통이 10, 비트라인이 40만큼의 용량이고, 저장통이 비트라인보다 0.5V 높다면 변화는 0.5 × 10 ÷ (10 + 40) = <b>0.1V</b>입니다.")
            + _p("읽으면 저장통의 물이 섞여 버리므로, 읽은 뒤에는 원래 값을 다시 채워 넣습니다.")
            + _key("저장통이 너무 작거나 비트라인이 너무 크면 신호가 묻힙니다. SN을 높이 세우고 에어갭을 넣는 이유입니다."))
    if i == 4:
        return _card("저장한 전하는 세 갈래로 새어 나갑니다", _img(_svg_leak(), "DRAM 셀의 누설 경로", 620) + _table(
            ["새는 길", "쉬운 설명", "더 심해지는 때"],
            [["① 밸브 틈", "꺼진 밸브 사이로 샘 (Subthreshold 누설)", "문턱전압이 낮을 때, 뜨거울 때"],
             ["② 바닥 벽", "저장통과 바닥 사이 벽으로 샘 (접합 누설)", "저장통과 바닥의 전압 차이가 클 때"],
             ["③ 모서리", "게이트와 저장통이 가까운 모서리에서 샘 (GIDL)", "게이트를 너무 낮은 전압으로 잠글 때"]])
            + _p("그래서 DRAM은 전하가 다 새기 전에 주기적으로 읽고 다시 채웁니다. 이것이 <b>리프레시</b>이고, 버티는 시간이 <b>리텐션(tREF)</b>입니다.")
            + _key("①과 ③은 서로 다른 누설입니다. ①을 줄이려고 너무 세게 잠그면 ②나 ③이 늘어납니다.")
            + _src(("US6252806 · DRAM 누설 경로", "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6252806")))
    return _card("DRAM에 나오는 전압 이름표", _p("숫자는 제품과 세대마다 다르므로 <b>역할과 높낮이</b>만 기억하면 됩니다.") + _table(
        ["이름", "쉬운 말", "하는 일"],
        [["VPP", "가장 높은 전압", "워드라인에 걸어 셀 밸브를 활짝 엶"],
         ["VDD", "기본 전원", "칩이 바깥에서 받는 전원"],
         ["VCORE", "저장통을 채우는 전압", "1을 저장할 때 비트라인에 거는 전압"],
         ["VBLP", "비트라인 중간 전압", "읽기 전에 비트라인을 1과 0의 중간으로 맞춤"],
         ["VCP", "저장통 반대쪽 전압", "PL에 걸어 유전막이 받는 부담을 줄임"],
         ["VSS", "0V", "모든 전압을 재는 기준"],
         ["VBBW", "워드라인을 잠그는 음전압", "쉬는 셀의 밸브를 더 꽉 잠금"],
         ["VBB", "바닥에 거는 음전압", "셀 전체의 문턱전압을 높여 밸브 틈 누설을 줄임"]])
        + _key("VBBW는 밸브 손잡이(게이트)에, VBB는 바닥(Body)에 겁니다. 둘 다 음전압이지만 거는 곳이 다릅니다."))


def render_vbb_html(v: float) -> str:
    sub, jun = _leaks(v)
    state = (
        "밸브 틈으로 새는 양이 더 많습니다. 조금 더 낮추면 전체가 줄어듭니다." if v < 0.55
        else "두 누설의 합이 가장 작은 근처입니다." if v <= 0.65
        else "이제 바닥 벽으로 새는 양이 더 많습니다. 더 낮출수록 손해입니다."
    )
    top = _p("<b>VBB(백 바이어스)</b>는 트랜지스터가 놓인 바닥에 거는 음전압입니다. 바닥을 낮추면 밸브는 꽉 잠기지만, 저장통과 바닥의 <b>전압 차이는 커집니다</b>.")
    pics = (
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(min(100%, 330px), 1fr)); gap:16px;">'
        f'<div>{_img(_svg_vbb_cell(v), f"VBB -{v:.1f}V일 때 셀", 620)}</div><div>{_img(_svg_vbb_curve(v), "VBB와 누설의 관계", 620)}</div></div>'
    )
    return _card("VBB를 너무 낮추면 왜 누설이 다시 늘어날까요?", top + pics + _key(f"VBB -{v:.1f}V: {state}")
        + '<div style="font-size:0.87rem; color:#57534e; margin-top:8px;">그래프는 원리를 보여 주는 모형입니다. 가장 좋은 VBB는 제품, 구조, 온도마다 다르며 -0.6V가 정답이라는 뜻은 아닙니다.</div>')


def render_vbb_why_html() -> str:
    return _card("차근차근 이해하기",
        _h("1. 저장통과 바닥 사이에는 벽이 있습니다")
        + _p("저장통에 연결된 N형과 P형 바닥 사이의 접합이 벽입니다. 저장통이 1.1V이고 바닥이 0V면 벽은 1.1V를 견딥니다.")
        + _h("2. 바닥을 낮추면 벽이 견딜 전압이 커집니다")
        + _p("바닥이 -0.6V면 1.1 - (-0.6) = <b>1.7V</b>, -1.0V면 <b>2.1V</b>입니다. 저장통은 그대로인데 바닥만 내려가서 차이가 벌어진 것입니다.")
        + _h("3. 전압 차이가 커지면 벽을 뚫고 지나가는 전자가 생깁니다")
        + _p("전자는 아주 작아서, 벽이 충분히 얇으면 넘어가지 않고 통과하기도 합니다. 이를 <b>터널링</b>이라고 합니다. 전기장이 세지면 전자가 지나야 할 벽이 얇아진 것과 같은 효과가 납니다. 이 누설이 <b>BTBT(Band-to-Band Tunneling)</b>입니다.")
        + _p("헷갈리기 쉬운 점이 있습니다. 빈 구역(공핍층)의 폭은 오히려 넓어집니다. 하지만 전압이 더 빨리 커져 경사가 가팔라지고, 전자가 <b>실제로 뚫어야 하는 거리</b>는 짧아집니다.")
        + _h("4. 이득은 점점 줄고, 손해는 갑자기 커집니다")
        + _p("밸브 틈은 이미 거의 막혔으니 더 잠가도 얻는 것이 적습니다. 반면 터널링은 전압이 조금만 커져도 급격히 늘어납니다. 그래서 둘을 더하면 <b>U자 곡선</b>이 됩니다.")
        + _h("기계공학으로 바꿔 보면")
        + _p("새는 밸브를 막으려고 조임 토크를 올리는 것과 비슷합니다. 어느 정도까지는 덜 새지만, 지나치면 가스켓이 상해 다른 곳에서 샙니다. 단, 벽이 실제로 부서지는 것은 아니며 전압을 되돌리면 누설도 줄어듭니다.")
        + _key("VBB를 낮추면 밸브 틈 누설은 줄고 바닥 벽 누설은 늘어납니다. 둘의 합이 가장 작은 곳을 찾아 씁니다.")
        + _h("자주 헷갈리는 것")
        + _table(["표현", "바로잡기"], [
            ["블랙 바이어스", "<b>백 바이어스(Back Bias)</b>가 맞습니다. 뒤쪽 바닥에 건다는 뜻입니다."],
            ["GIDL도 줄어든다", "VBB가 주로 줄이는 것은 밸브 틈(Subthreshold) 누설입니다. GIDL은 다른 누설이고, VBB를 더 낮추면 오히려 늘 수 있습니다."],
            ["-0.6V가 정해진 값이다", "예시입니다. 온도와 구조에 따라 알맞은 값이 달라집니다."]])
        + _src(("US7835198 · VBB와 두 누설의 관계", "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7835198"),
               ("IEEE EDL 1998 · 백 바이어스와 BTBT", "https://ir.lib.nycu.edu.tw/bitstream/11536/32696/1/000072567100013.pdf"),
               ("역바이어스 최적점 논문", "https://people.engr.tamu.edu/sunilkhatri/projects-web/papers/nj-rbb.pdf")))
