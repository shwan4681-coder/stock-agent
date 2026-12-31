"""쉬운 DRAM Process Flow: 한 번에 한 단계만, 같은 단면도가 단계마다 자라는 방식으로 보여준다.

내용은 외부에 공개된 자료(SK하이닉스 뉴스룸, SK하이닉스 등록 특허, 공개 해설)만 사용한다.
특허는 "공개된 한 가지 예"이며 실제 양산 조건을 뜻하지 않는다.
"""

from __future__ import annotations

import base64
from html import escape

EASY_REV = "e1_public_sources"

_FONT = "-apple-system, BlinkMacSystemFont, 'Pretendard', 'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', sans-serif"

# ---------------------------------------------------------------- 공개 출처
SOURCES: dict[str, tuple[str, str]] = {
    "etch": ("뉴스룸 · Etch기술담당 (2021)", "https://news.skhynix.co.kr/post/etch-technical-manager"),
    "device": ("뉴스룸 · DRAM개발 Device팀", "https://news.skhynix.co.kr/post/the-answer-in-small-changes"),
    "hkmg": ("뉴스룸 · HKMG 공정", "https://news.skhynix.co.kr/?p=12579"),
    "diff": ("뉴스룸 · Diffusion기술담당", "https://news.skhynix.co.kr/diffusion-technical-manager/"),
    "film": ("뉴스룸 · Thinfilm기술담당", "https://news.skhynix.co.kr/post/thinfilm-technical-manager"),
    "cnc": ("뉴스룸 · C&C기술담당", "https://news.skhynix.co.kr/post/cleaning-and-cmp-technical-manager"),
    "hbm": ("뉴스룸 · 12단 HBM3", "https://news.skhynix.co.kr/sk-hynix-12-layer-hbm3-interview"),
    "tsv": ("뉴스룸 · 어드밴스드 패키징", "https://news.skhynix.co.kr/interconnection-for-advanced-packaging/"),
    "p_bg": ("특허 US10910224 · BG", "https://patents.justia.com/patent/10910224"),
    "p_blc": ("특허 US12062577 · BLC", "https://patents.justia.com/patent/12062577"),
    "p_gbl": ("특허 US12113107 · BL과 페리 게이트", "https://patents.justia.com/patent/12113107"),
    "p_snc": ("특허 US9165859 · SNC와 에어갭", "https://patents.justia.com/patent/9165859"),
    "p_iso": ("특허 US10923390 · SNC 분리막", "https://patents.justia.com/patent/10923390"),
    "p_m0": ("특허 US9318495 · M0C·MT0·M1C", "https://uspto.report/patent/grant/9318495"),
    "p_sn": ("특허 US11864370 · Supporter", "https://patents.justia.com/patent/11864370"),
    "p_nfc": ("특허 US8728898 · NFC", "https://patents.justia.com/patent/8728898"),
}

# ---------------------------------------------------------------- 단계별 내용
EASY_STEPS: list[dict] = [
    {
        "no": 1, "code": "ISO", "phase": "Front", "full": "Isolation", "color": "#2563eb",
        "one": "실리콘을 파서 셀끼리 떼어 놓는다",
        "what": "실리콘을 식각해 섬 모양의 <b>액티브(Active)</b>를 남기고, 파낸 자리를 절연막으로 채웁니다.",
        "why": "옆 셀과 전기가 섞이지 않아야 0과 1을 따로 저장할 수 있습니다.",
        "how": ["액티브가 될 자리를 가리고 나머지 실리콘을 식각", "도랑 벽에 얇은 라이너(질화막 또는 산화막)", "산화막(SOD 등)으로 채우고 CMP로 평평하게"],
        "parts": [("절연막(ISO)", "셀 사이의 벽"), ("액티브", "스위치가 만들어질 실리콘 섬")],
        "film": [("NIT", "라이너에 질화막을 쓸 수 있음")],
        "risk": "액티브가 끊기거나 서로 붙음, 채운 막 속 빈틈(Void)",
        "terms": [("액티브", "트랜지스터가 들어서는 실리콘 영역"), ("SOD", "액체처럼 발라 좁은 틈을 채우는 산화막")],
        "src": ["etch", "p_snc", "diff"],
    },
    {
        "no": 2, "code": "BG", "phase": "Front", "full": "Buried Gate", "color": "#d97706",
        "one": "스위치(게이트)를 실리콘 속에 묻는다",
        "what": "셀을 켜고 끄는 게이트이자 <b>워드라인(WL)</b>을 실리콘 표면 아래에 만듭니다.",
        "why": "게이트를 묻으면 전자가 U자로 더 길게 돌아가 새는 전류가 줄고, 위에 지나갈 비트라인과도 멀어집니다.",
        "how": ["액티브를 가로지르는 홈을 식각하고 게이트 절연막 형성", "TiN과 텅스텐(W)을 홈 아래쪽에 채움", "위쪽에 일함수가 낮은 층(예: N형 폴리)을 두어 누설(GIDL)을 줄임", "맨 위를 질화막 캡으로 덮음"],
        "parts": [("텅스텐 게이트(WL)", "스위치 손잡이"), ("폴리", "누설을 줄이는 윗부분"), ("질화막 캡", "뚜껑")],
        "film": [("POLY", "위쪽 저일함수층의 한 예"), ("NIT", "맨 위 캡")],
        "risk": "GIDL 누설(저장한 전하가 빨리 사라짐), 홈 깊이 차이",
        "terms": [("Dual BG", "뉴스룸이 소개한 셀 트랜지스터 구조. 게이트에 폴리를 함께 사용"), ("GIDL", "꺼진 게이트 근처에서 새는 전류"), ("LSR", "빛 반사로 식각 깊이를 재는 방식")],
        "src": ["etch", "device", "p_bg"],
    },
    {
        "no": 3, "code": "BLC", "phase": "Front", "full": "Bit Line Contact", "color": "#e11d48",
        "one": "액티브 가운데에 비트라인용 기둥을 세운다",
        "what": "액티브 가운데와 위로 지나갈 비트라인을 잇는 <b>연결점</b>입니다.",
        "why": "가운데 연결점 하나를 양쪽 두 셀이 함께 쓰므로 자리를 아낄 수 있습니다.",
        "how": ["액티브 가운데에 콘택 홀을 식각", "홀 벽에 스페이서를 둘러 옆과 절연", "도핑된 폴리로 채워 기둥을 만듦"],
        "parts": [("BLC", "액티브와 비트라인을 잇는 폴리 기둥")],
        "film": [("POLY", "콘택을 채우는 도핑 폴리"), ("NIT", "홀 벽 스페이서로 쓸 수 있음")],
        "risk": "홀이 작으면 바닥이 막히고(Not Open), 크면 옆과 붙음(Bridge)",
        "terms": [("Not Open", "홀이 바닥까지 뚫리지 않은 불량"), ("Bridge", "옆 패턴과 붙은 불량")],
        "src": ["etch", "p_blc"],
    },
    {
        "no": 4, "code": "GBL", "phase": "Middle", "full": "Peri Gate + Cell Bit Line", "color": "#dc2626",
        "one": "셀의 비트라인과 페리의 게이트를 함께 만든다",
        "what": "셀에는 데이터가 오가는 <b>비트라인(BL)</b>을, 페리에는 회로를 움직이는 <b>게이트</b>를 동시에 만듭니다.",
        "why": "한 번에 만들면 공정이 줄고, 셀과 페리의 높이도 맞추기 쉽습니다.",
        "how": ["배리어 금속, 텅스텐, 질화막 하드마스크를 차례로 쌓음", "셀은 비트라인 모양, 페리는 게이트 모양으로 식각", "비트라인 옆면에 스페이서를 입힘"],
        "parts": [("비트라인(BL)", "데이터가 오가는 선"), ("페리 게이트", "제어 회로의 스위치"), ("질화막 하드마스크", "다음 식각 때 비트라인을 지킴")],
        "film": [("NIT", "비트라인 위 하드마스크와 옆면 스페이서"), ("POLY", "페리 게이트에 쓰이던 재료. HKMG 제품에서는 금속으로 대체")],
        "risk": "비트라인끼리 붙음, 셀과 페리 경계에 폴리 잔여물",
        "terms": [("페리(Peri)", "셀 작동을 관장하는 주변 회로"), ("HKMG", "페리 게이트의 절연막을 High-K로, 폴리를 금속으로 바꾼 공정. 셀 트랜지스터에는 적용하지 않음")],
        "src": ["etch", "hkmg", "p_gbl"],
    },
    {
        "no": 5, "code": "SNC", "phase": "Middle", "full": "Storage Node Contact", "color": "#7e22ce",
        "one": "액티브 양끝에 저장통용 기둥을 세운다",
        "what": "비트라인 사이로 내려가 액티브 양끝과 위쪽 <b>SN</b>을 잇는 연결점입니다.",
        "why": "아래는 실리콘과 잘 맞는 폴리, 위는 저항이 낮은 텅스텐으로 나눠 만들면 두 장점을 함께 얻습니다.",
        "how": ["비트라인을 가이드 삼아 그 사이를 식각(SAC)", "아래쪽에 폴리 플러그를 채움", "이웃한 SNC를 질화막 분리막으로 나눔", "비트라인 옆 희생막을 녹여 에어갭을 만듦", "코발트 실리사이드(CoSi₂)를 만들고 텅스텐을 채움"],
        "parts": [("하부 플러그(폴리)", "액티브와 닿는 부분"), ("실리사이드", "폴리와 금속 사이 저항을 낮춤"), ("상부 플러그(텅스텐)", "SN 쪽으로 이어지는 부분"), ("에어갭", "비트라인과의 간섭을 줄이는 빈 공간")],
        "film": [("POLY", "하부 플러그"), ("NIT", "SNC 분리막과 스페이서")],
        "risk": "바닥이 막힘(Not Open), 옆 SNC와 붙음(Bridge), 비트라인과 합선",
        "terms": [("SAC", "먼저 만든 구조를 가이드로 삼는 자기정렬 콘택 식각"), ("SNC 분리막", "특허 표현은 Plug Isolation Layer. 앞뒤 SNC를 나누는 막이라 이 단면도에는 보이지 않음")],
        "note": "특허마다 순서가 조금 다릅니다. 분리막을 폴리보다 먼저 만드는 예도 있습니다.",
        "src": ["etch", "p_snc", "p_iso"],
    },
    {
        "no": 6, "code": "M0", "phase": "Middle", "full": "Metal 0", "color": "#a16207",
        "one": "높은 SN을 세우기 전에 낮은 배선을 먼저 깐다",
        "what": "페리의 <b>S/D 연결점</b>과 비트라인·SN 쪽 연결점을 만드는 첫 금속층입니다.",
        "why": "SN을 먼저 세우면 페리까지 너무 깊은 홀을 뚫어야 합니다. 깊을수록 홀끼리 붙기 쉬워 미리 중간 받침을 만들어 둡니다.",
        "how": ["페리 S/D와 게이트까지 콘택(M0C)을 뚫음", "Ti/TiN과 텅스텐으로 채우고 배선(MT0)을 만듦", "셀에는 SN이 올라설 자리(SNLP)를 준비", "다음 식각을 멈춰 줄 질화막(식각 정지막)을 덮음"],
        "parts": [("M0C", "페리로 내려가는 콘택"), ("MT0", "페리의 첫 배선"), ("SNLP", "SN이 올라설 받침"), ("식각 정지막", "SN 홀이 여기서 멈춤")],
        "film": [("NIT", "SN 아래 식각 정지막")],
        "risk": "콘택 바닥 막힘, 좁은 배선끼리 붙음",
        "terms": [("M0C / MT0", "특허에 나온 표기. 콘택은 M0C, 배선은 MT0"), ("SNLP", "Storage Node Landing Pad. 외부 분석 자료에서 쓰는 이름"), ("S/D", "전자를 내보내는 Source와 받는 Drain")],
        "note": "특허의 예는 M0C와 MT0을 두 층으로 나눕니다. 그림은 한 층으로 줄여 그렸습니다.",
        "src": ["etch", "p_m0"],
    },
    {
        "no": 7, "code": "SN", "phase": "End", "full": "Storage Node", "color": "#15803d",
        "one": "전하를 담는 높은 저장통을 세운다",
        "what": "<b>SN(하부 전극)</b>, 유전막, PL(상부 전극)로 전하를 담는 부분을 완성합니다.",
        "why": "셀이 작아져도 담는 양은 지켜야 하므로 바닥 대신 높이를 키웁니다. 그래서 쓰러지지 않게 잡아 주는 Supporter가 필요합니다.",
        "how": ["몰드(산화막)와 Supporter(질화막)를 번갈아 쌓음", "깊은 홀을 뚫고 TiN을 채워 SN을 만듦", "SN끼리 떨어지도록 윗면을 정리(SN 분리)", "몰드만 녹여 냄(Dip-out). Supporter가 SN을 붙잡음", "유전막(ZAZ 등)을 입히고 PL로 틈을 채움"],
        "parts": [("SN", "전하를 담는 하부 전극"), ("Supporter", "SN을 잡아 주는 질화막"), ("PL", "모든 셀이 함께 쓰는 상부 전극")],
        "film": [("NIT", "Supporter"), ("POLY", "PL의 틈을 채우는 SiGe 계열")],
        "risk": "SN이 기울어 붙음(Leaning), 홀 바닥 막힘, 유전막 누설",
        "terms": [("Dip-out", "몰드를 약액으로 녹여 내는 공정"), ("NFC", "특허 표현. 질화막으로 지지하는 커패시터(Nitride Floating Capacitor)"), ("ZAZ", "ZrO₂/Al₂O₃/ZrO₂를 겹친 유전막"), ("초임계 세정", "표면장력이 없는 유체로 씻어 패턴 손상을 막는 방식")],
        "note": "US11864370의 예에서는 몰드와 Supporter를 3겹씩 쌓습니다.",
        "src": ["etch", "p_sn", "p_nfc", "cnc"],
    },
    {
        "no": 8, "code": "MLM", "phase": "End", "full": "Multi Layer Metal", "color": "#c2410c",
        "one": "전원과 신호가 다닐 길을 깔아 마무리한다",
        "what": "외부 전원과 내부 신호가 지나는 <b>여러 층의 금속 배선</b>입니다. 이 단계로 전공정이 끝납니다.",
        "why": "셀과 페리를 서로 잇고, 바깥에서 전원을 받아야 칩이 동작합니다.",
        "how": ["셀과 페리의 높이 차이를 절연막과 CMP로 평평하게", "PL과 페리 배선까지 콘택(M1C)을 뚫어 금속으로 채움", "금속 배선을 층층이 만듦", "맨 위를 보호막으로 덮음"],
        "parts": [("M1C", "PL과 페리 배선으로 내려가는 콘택"), ("금속 배선", "신호와 전원의 길"), ("보호막", "습기와 충격을 막음")],
        "film": [],
        "film_note": "이 단계의 절연막과 보호막은 낮은 온도의 플라즈마 CVD를 쓰는 것이 일반적이라 퍼니스 NIT·POLY로 표시하지 않았습니다.",
        "risk": "깊은 콘택 바닥 막힘, 배선 끊김, CMP 스크래치(CMSC)",
        "terms": [("M1C", "특허 표기. 첫 금속층(M1)으로 올라가는 콘택"), ("다마신", "절연막에 홈을 파고 금속을 채운 뒤 CMP로 갈아 배선을 만드는 방식"), ("CMSC", "뉴스룸이 소개한 CMP 스크래치 불량")],
        "src": ["etch", "p_m0", "film", "cnc"],
    },
]

PKG_STEP: dict = {
    "no": 9, "code": "HBM", "phase": "후공정", "full": "TSV · MR-MUF", "color": "#0f766e",
    "one": "완성된 DRAM을 쌓아 하나로 잇는다",
    "what": "8단계가 끝난 DRAM을 여러 장 쌓고 수직으로 연결한 제품이 <b>HBM</b>입니다. 모든 DRAM이 거치는 단계는 아닙니다.",
    "why": "데이터가 지나는 통로를 크게 늘려 한꺼번에 많은 양을 보낼 수 있습니다.",
    "how": ["칩에 수많은 미세 구멍을 뚫고 전극(TSV)을 만듦", "얇게 만든 칩을 쌓고 범프로 연결", "칩 사이에 액체 보호재를 넣어 굳힘(MR-MUF)"],
    "parts": [("DRAM 칩", "8단계를 마친 칩"), ("TSV", "위아래 칩을 잇는 전극"), ("보호재(MR-MUF)", "칩 사이를 채우고 열을 빼 줌")],
    "film": [],
    "risk": "범프 연결 불량, 얇은 칩의 휨, 보호재 속 빈틈",
    "terms": [("TSV", "칩을 수직으로 관통하는 전극"), ("MR-MUF", "쌓은 뒤 액체 보호재를 한 번에 채워 굳히는 공정"), ("어드밴스드 MR-MUF", "휨 제어와 열 방출을 개선한 방식")],
    "src": ["hbm", "tsv"],
}

GROUPS = [
    ("1", "스위치를 만든다", "ISO · BG", "#2563eb", "셀을 나누고 게이트를 묻음"),
    ("2", "선을 잇는다", "BLC · GBL · SNC · M0", "#be123c", "비트라인과 연결점을 만듦"),
    ("3", "저장통을 세운다", "SN", "#15803d", "전하를 담을 공간을 만듦"),
    ("4", "배선으로 마무리한다", "MLM", "#c2410c", "전원과 신호의 길을 깖"),
]


# ---------------------------------------------------------------- 그림
_NIT, _POLY, _W, _OX, _SI = "#22b8cf", "#e64980", "#e8a317", "#dbe4ee", "#64748b"


def _r(x, y, w, h, fill, extra="") -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def _tag(n, x, y, col) -> str:
    return (
        f'<circle cx="{x}" cy="{y}" r="15" fill="{col}" stroke="#fff" stroke-width="3"/>'
        f'<text x="{x}" y="{y + 7}" text-anchor="middle" font-size="19" font-weight="800" fill="#fff">{n}</text>'
    )


def _layers() -> dict[int, str]:
    """단계별로 새로 생기는 부분. 좌표계 640×500, 실리콘 표면 y=380."""
    snc = lambda x: _r(x, 332, 36, 48, _POLY) + _r(x, 325, 36, 7, "#facc15") + _r(x, 290, 36, 35, "#9775fa")
    sn = lambda x: _r(x - 5, 125, 40, 143, "#0ea5a4", 'rx="4"') + _r(x, 130, 30, 138, "#40c057", 'rx="3"')
    return {
        1: "".join(_r(x, 380, w, 82, "#a5c8f0") for x, w in ((20, 40), (390, 70), (600, 20)))
        + _r(60, 380, 330, 82, "#4c7fd9") + _r(460, 380, 140, 82, "#4c7fd9"),
        2: "".join(_r(x, 380, w, 16, "#8fb4f3") for x, w in ((60, 80), (180, 90), (310, 80), (460, 42), (558, 42)))
        + "".join(_r(x - 3, 380, 46, 70, "#f1f5f9") + _r(x, 412, 40, 35, _W) + _r(x, 398, 40, 14, _POLY) + _r(x, 380, 40, 18, _NIT) for x in (140, 270)),
        3: _r(205, 350, 40, 34, "#f06595"),
        4: _r(199, 300, 6, 50, _NIT) + _r(245, 300, 6, 50, _NIT) + _r(205, 318, 40, 32, "#e03131") + _r(205, 298, 40, 20, _NIT)
        + _r(504, 340, 6, 40, _NIT) + _r(550, 340, 6, 40, _NIT) + _r(510, 376, 40, 4, "#099268") + _r(510, 350, 40, 26, "#e03131") + _r(510, 338, 40, 12, _NIT),
        5: snc(84) + snc(330)
        + "".join(_r(x, 302, 9, 50, "#ffffff", 'stroke="#64748b" stroke-width="1.6" stroke-dasharray="4 3"') for x in (188, 253)),
        6: _r(72, 274, 60, 16, "#d0bfff") + _r(318, 274, 60, 16, "#d0bfff") + _r(20, 267, 410, 7, _NIT)
        + _r(474, 290, 15, 90, "#ced4da") + _r(572, 290, 15, 90, "#ced4da") + _r(522, 290, 15, 48, "#ced4da")
        + "".join(_r(x, 274, 34, 16, "#fab005") for x in (464, 513, 563)),
        7: _r(48, 114, 354, 153, "#fcc2d7", 'rx="5"') + sn(87) + sn(333)
        + "".join(_r(56, y, 338, 7, _NIT) for y in (140, 192, 240)),
        8: _r(215, 92, 16, 22, "#adb5bd") + _r(474, 92, 15, 182, "#adb5bd") + _r(572, 92, 15, 182, "#adb5bd")
        + _r(40, 76, 370, 16, "#f76707") + _r(450, 76, 150, 16, "#f76707") + _r(120, 58, 16, 18, "#adb5bd") + _r(520, 58, 16, 18, "#adb5bd")
        + _r(40, 42, 240, 16, "#f76707") + _r(400, 42, 200, 16, "#f76707") + _r(20, 28, 600, 9, _NIT),
    }


# 각 단계 그림에 찍는 번호 위치 (parts 순서와 같음)
_TAGS: dict[int, list[tuple[int, int]]] = {
    1: [(425, 421), (225, 421)],
    2: [(160, 465), (118, 405), (290, 362)],
    3: [(225, 330)],
    4: [(268, 334), (580, 356), (225, 280)],
    5: [(62, 356), (386, 328), (102, 272), (276, 318)],
    6: [(500, 336), (530, 254), (102, 284), (225, 250)],
    7: [(102, 218), (225, 196), (225, 96)],
    8: [(500, 190), (330, 84), (340, 22)],
}
_ALL_TAGS = [(425, 421), (160, 465), (225, 368), (225, 334), (102, 340), (530, 254), (102, 200), (330, 84)]
_FILL_TOP = {1: 380, 2: 380, 3: 350, 4: 296, 5: 290, 6: 267, 7: 114, 8: 28}


def build_easy_svg(step: int | None) -> str:
    """step=None이면 완성된 모습. 숫자면 그 단계까지만 그리고 새로 생긴 부분만 진하게."""
    last = 8 if step is None else step
    layers = _layers()
    top = _FILL_TOP[last]
    body = [_r(20, 462, 600, 23, _SI)]
    if top < 380:
        body.append(_r(20, top, 600, 380 - top, _OX, 'opacity="0.55"'))
    for n in range(1, last + 1):
        faded = step is not None and n < step
        body.append(f'<g opacity="{0.34 if faded else 1}">{layers[n]}</g>')
    body.append('<line x1="440" y1="24" x2="440" y2="485" stroke="#78716c" stroke-width="1.6" stroke-dasharray="6 5"/>')
    if step is None:
        cols = [s["color"] for s in EASY_STEPS]
        body += [_tag(i + 1, x, y, cols[i]) for i, (x, y) in enumerate(_ALL_TAGS)]
    else:
        body += [_tag(i + 1, x, y, EASY_STEPS[step - 1]["color"]) for i, (x, y) in enumerate(_TAGS[step])]
    body.append(
        '<text x="225" y="511" text-anchor="middle" font-size="20" font-weight="800" fill="#44403c">셀(Cell)</text>'
        '<text x="530" y="511" text-anchor="middle" font-size="20" font-weight="800" fill="#44403c">페리(Peri)</text>'
    )
    return _svg("".join(body), 640, 522)


def build_hbm_svg() -> str:
    body = [_r(110, 400, 420, 46, "#475569", 'rx="6"'), '<text x="320" y="430" text-anchor="middle" font-size="20" font-weight="800" fill="#fff">베이스 다이</text>']
    for i in range(6):
        y = 340 - i * 54
        body.append(_r(140, y + 38, 360, 22, "#ffd8a8"))
        body.append(_r(140, y, 360, 38, "#748ffc", 'rx="4"'))
    for x in (230, 275, 320, 365, 410):
        body.append(_r(x - 5, 72, 10, 328, "#f76707"))
    col = PKG_STEP["color"]
    body += [_tag(1, 170, 251, col), _tag(2, 320, 48, col), _tag(3, 480, 281, col)]
    return _svg("".join(body), 640, 470)


def _svg(body: str, w: int, h: int) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 2}" height="{h * 2}" '
        f'font-family="{_FONT}"><rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>'
    )


def _img(svg: str, alt: str, max_w: int) -> str:
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{escape(alt)}" '
        f'style="display:block; width:100%; max-width:{max_w}px; height:auto; margin:0 auto; border-radius:10px;"/>'
    )


# ---------------------------------------------------------------- 화면
def _compact(html: str) -> str:
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def _num(n: int, col: str) -> str:
    return (
        f'<span style="flex:none; display:inline-flex; width:24px; height:24px; border-radius:50%; background:{col}; color:#fff; '
        f'font-size:0.82rem; font-weight:800; align-items:center; justify-content:center;">{n}</span>'
    )


def render_easy_overview_html() -> str:
    groups = "".join(
        f'<div style="border-left:4px solid {c}; padding:4px 0 4px 13px;">'
        f'<div style="font-size:1.04rem; font-weight:800; color:#1c1917;">{n}. {t}</div>'
        f'<div style="font-size:0.93rem; color:#44403c; margin-top:2px;"><b style="color:{c};">{codes}</b> · {d}</div></div>'
        for n, t, codes, c, d in GROUPS
    )
    legend = "".join(
        f'<div style="display:flex; gap:8px; align-items:center; font-size:0.93rem; color:#1c1917;">{_num(s["no"], s["color"])}'
        f'<span><b>{s["code"]}</b> {s["one"]}</span></div>'
        for s in EASY_STEPS
    )
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:8px 0 12px 0; height:auto;">
      <div style="font-size:1.22rem; font-weight:800; color:#1c1917; margin-bottom:6px;">DRAM은 스위치와 저장통을 짝지어 수없이 반복한 칩입니다</div>
      <div style="font-size:0.97rem; color:#44403c; line-height:1.65; margin-bottom:16px;">
        밸브(트랜지스터)를 열어 물탱크(SN)에 물(전하)을 채우면 1, 비우면 0입니다. 만드는 순서는 크게 네 덩어리입니다.
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(215px, 1fr)); gap:14px; margin-bottom:18px;">{groups}</div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap:22px; align-items:center;">
        <div>{_img(build_easy_svg(None), "완성된 DRAM 단면. 왼쪽 셀, 오른쪽 페리", 600)}</div>
        <div style="display:flex; flex-direction:column; gap:10px;">{legend}</div>
      </div>
      <div style="font-size:0.85rem; color:#57534e; margin-top:12px; line-height:1.6;">
        이해를 돕기 위해 단순하게 그린 그림이며 실제 비율과 다릅니다. SK하이닉스는 이 8단계를 Front(ISO·BG·BLC), Middle(GBL·SNC·M0), End(SN·MLM)로 나눕니다.
      </div>
    </div>
    """)


def render_easy_step_html(step_no: int) -> str:
    s = PKG_STEP if step_no == 9 else EASY_STEPS[step_no - 1]
    c = s["color"]
    svg = build_hbm_svg() if step_no == 9 else build_easy_svg(step_no)
    parts = "".join(
        f'<div style="display:flex; gap:8px; align-items:center; font-size:0.94rem; color:#1c1917;">{_num(i, c)}<span><b>{a}</b> {b}</span></div>'
        for i, (a, b) in enumerate(s["parts"], 1)
    )
    how = "".join(f'<li style="margin-bottom:5px;">{h}</li>' for h in s["how"])
    head = lambda t: f'<div style="font-size:0.9rem; font-weight:800; color:{c}; margin-bottom:3px;">{t}</div>'
    body = 'style="font-size:0.98rem; color:#1c1917; line-height:1.65;"'
    hint = "" if step_no == 9 else '<div style="font-size:0.85rem; color:#57534e; text-align:center; margin-top:6px;">진한 부분이 이번 단계에서 새로 생긴 곳입니다</div>'
    where = "모든 전공정이 끝난 뒤" if step_no == 9 else f'{s["phase"]} · 8단계 중 {s["no"]}번째'
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:8px 0 12px 0; height:auto;">
      <div style="font-size:0.88rem; font-weight:700; color:#57534e;">{where}</div>
      <div style="font-size:1.32rem; font-weight:800; color:#1c1917; margin:2px 0 16px 0;"><span style="color:{c};">{s["code"]}</span> {s["one"]}
        <span style="font-size:0.92rem; font-weight:600; color:#57534e;">({s["full"]})</span></div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap:24px; align-items:start;">
        <div>
          {_img(svg, f'{s["code"]} 단계 단면도', 600)}
          {hint}
          <div style="display:flex; flex-direction:column; gap:8px; margin-top:14px;">{parts}</div>
        </div>
        <div style="display:flex; flex-direction:column; gap:16px;">
          <div>{head("무엇을 만드나")}<div {body}>{s["what"]}</div></div>
          <div>{head("왜 필요한가")}<div {body}>{s["why"]}</div></div>
          <div>{head("어떻게 만드나")}<ol style="margin:0 0 0 20px; padding:0; font-size:0.98rem; color:#1c1917; line-height:1.6;">{how}</ol></div>
        </div>
      </div>
    </div>
    """)


def render_easy_detail_html(step_no: int) -> str:
    s = PKG_STEP if step_no == 9 else EASY_STEPS[step_no - 1]
    row = lambda k, v: (
        f'<div style="padding:11px 0; border-bottom:1px solid rgba(28,25,23,0.1);"><div style="font-size:0.9rem; font-weight:800; color:#1c1917; margin-bottom:4px;">{k}</div>'
        f'<div style="font-size:0.94rem; color:#292524; line-height:1.65;">{v}</div></div>'
    )
    film = "<br/>".join(
        f'<b style="color:{"#0b7285" if k == "NIT" else "#a61e4d"};">{k}</b> {v}' for k, v in s["film"]
    ) or s.get("film_note", "해당 없음")
    terms = "<br/>".join(f"<b>{t}</b> {d}" for t, d in s["terms"])
    out = row("용어", terms) + row("NIT · POLY가 쓰이는 곳", film) + row("자주 나는 불량", s["risk"])
    if s.get("note"):
        out += row("참고", s["note"])
    return _compact(f'<div style="padding:0 4px;">{out}</div>')


def render_easy_sources_html(step_no: int | None = None) -> str:
    keys = list(SOURCES) if step_no is None else (PKG_STEP if step_no == 9 else EASY_STEPS[step_no - 1])["src"]
    links = " · ".join(
        f'<a href="{SOURCES[k][1]}" target="_blank" rel="noopener noreferrer" style="color:#1d4ed8; font-weight:600;">{escape(SOURCES[k][0])}</a>'
        for k in keys
    )
    tail = " 특허는 공개된 한 가지 예이며 실제 양산 조건을 뜻하지 않습니다." if any(k.startswith("p_") for k in keys) else ""
    return f'<div style="font-size:0.88rem; color:#57534e; line-height:1.8; margin:4px 4px 14px 4px;"><b>공개 출처</b> {links}.{tail}</div>'


EASY_NAV = ["큰 그림"] + [f'{s["no"]} {s["code"]}' for s in EASY_STEPS] + ["+ HBM"]


def nav_to_step(label: str | None) -> int | None:
    if not label or label == EASY_NAV[0]:
        return None
    return EASY_NAV.index(label)
