"""공개 자료 보완 메모: 기존 DRAM Process Flow 카드 아래에 덧붙이는 내용과 출처.

SK하이닉스 뉴스룸과 등록 특허 등 외부에 공개된 자료만 사용한다. 특허는 공개된 한 가지 예이다.
"""

from __future__ import annotations

from html import escape

EASY_REV = "e2_public_notes"

SOURCES: dict[str, tuple[str, str]] = {
    "etch": ("뉴스룸 Etch기술담당", "https://news.skhynix.co.kr/post/etch-technical-manager"),
    "device": ("뉴스룸 DRAM개발 Device팀", "https://news.skhynix.co.kr/post/the-answer-in-small-changes"),
    "hkmg": ("뉴스룸 HKMG 공정", "https://news.skhynix.co.kr/?p=12579"),
    "film": ("뉴스룸 Thinfilm기술담당", "https://news.skhynix.co.kr/post/thinfilm-technical-manager"),
    "cnc": ("뉴스룸 C&C기술담당", "https://news.skhynix.co.kr/post/cleaning-and-cmp-technical-manager"),
    "hbm": ("뉴스룸 12단 HBM3", "https://news.skhynix.co.kr/sk-hynix-12-layer-hbm3-interview"),
    "tsv": ("뉴스룸 어드밴스드 패키징", "https://news.skhynix.co.kr/interconnection-for-advanced-packaging/"),
    "p_bg": ("특허 US10910224", "https://patents.justia.com/patent/10910224"),
    "p_blc": ("특허 US12062577", "https://patents.justia.com/patent/12062577"),
    "p_gbl": ("특허 US12113107", "https://patents.justia.com/patent/12113107"),
    "p_snc": ("특허 US9165859", "https://patents.justia.com/patent/9165859"),
    "p_iso": ("특허 US10923390", "https://patents.justia.com/patent/10923390"),
    "p_m0": ("특허 US9318495", "https://uspto.report/patent/grant/9318495"),
    "p_sn": ("특허 US11864370", "https://patents.justia.com/patent/11864370"),
    "p_nfc": ("특허 US8728898", "https://patents.justia.com/patent/8728898"),
}

# 층 번호 -> (덧붙일 내용, 출처)
FLOOR_NOTES: dict[int, tuple[list[str], list[str]]] = {
    2: (["특허의 예에서는 도랑 벽에 질화막이나 산화막 <b>라이너</b>를 두고, <b>SOD</b> 같은 산화막으로 빈 곳을 채웁니다."], ["etch", "p_snc"]),
    3: (["셀 트랜지스터는 저장 여부를 정하는 스위치이고, 뉴스룸은 <b>리프레시 특성</b>을 특히 중요한 성질로 꼽습니다."], ["device"]),
    4: (["뉴스룸은 20나노 DRAM에 적용한 셀 트랜지스터 구조로 <b>Dual BG</b>를 소개하며, 게이트 재료로 폴리를 썼다고 설명합니다.",
         "특허의 예에서는 S/D와 겹치는 쪽에 일함수가 낮은 층을 두어 <b>GIDL</b>을 줄이고, 아래쪽은 일함수를 높여 채널을 제어합니다."], ["device", "p_bg"]),
    5: (["특허의 예: 콘택 홀 식각 → 홀 벽 스페이서 → <b>도핑 폴리</b> 채움 → 배리어 금속·텅스텐·하드마스크를 쌓아 비트라인과 함께 식각."], ["p_blc"]),
    6: (["셀의 비트라인과 페리의 게이트 패턴을 <b>같은 시점에</b> 만들 수 있다는 점은 특허에도 나옵니다.",
         "<b>HKMG</b>는 셀이 아니라 페리 트랜지스터에 적용됐습니다. 절연막은 SiON에서 High-K로, 폴리 게이트는 금속으로 바뀌었습니다."], ["etch", "p_gbl", "hkmg"]),
    7: (["특허의 예에서는 비트라인 사이를 줄 모양 폴리로 먼저 채운 뒤, 이를 잘라 셀마다 하나씩 나눕니다."], ["p_iso"]),
    8: (["특허의 예는 <b>코발트 실리사이드(CoSi₂)</b>입니다. 코발트를 입히고 두 번 열처리해 만듭니다. 다른 금속 실리사이드를 쓰는 예도 있습니다."], ["p_snc"]),
    9: (["앞뒤 SNC를 나누는 질화막(Fence)을 특허에서는 <b>Plug Isolation Layer(플러그 분리막)</b>라고 부릅니다.",
         "희생 스페이서를 약액으로 녹여 비트라인과 SNC 사이에 <b>에어갭</b>을 만드는 예가 있습니다. 이 경우 에어갭은 SNC 단계에서 완성됩니다."], ["p_iso", "p_snc"]),
    10: (["특허 표기로 페리 콘택은 <b>M0C</b>, 첫 배선은 <b>MT0</b>입니다. 배선을 두 층으로 나눠 만드는 예도 있습니다.",
          "SN이 높아질수록 한 번에 뚫는 콘택이 깊어져 홀끼리 붙기 쉽습니다. 그래서 중간에 배선 받침을 두어 콘택을 짧게 나눕니다."], ["etch", "p_m0"]),
    11: (["특허의 예에서는 몰드(산화막)와 <b>Supporter</b>(질화막)를 <b>3겹씩</b> 번갈아 쌓고, 맨 위 Supporter를 더 두껍게 합니다.",
          "질화막 지지층을 쓴 구조를 특허에서는 <b>NFC(Nitride Floating Capacitor)</b>라고 부릅니다."], ["p_sn", "p_nfc"]),
    12: (["TiN을 채운 뒤 윗면을 정리해 전극을 하나씩 떼어 놓는 것이 <b>SN 분리(Storage Node Isolation)</b>, 몰드를 약액으로 녹여 내는 것이 <b>Dip-out</b>입니다.",
          "표면장력이 없는 유체를 쓰는 <b>초임계 세정</b>은 액체 때문에 패턴이 망가지는 것을 막습니다."], ["p_sn", "p_nfc", "cnc"]),
    13: (["특허에는 ZAZ 외에 하프늄 산화막과 알루미늄 산화막을 겹친 <b>HAHA</b> 구조도 예로 나옵니다."], ["p_sn"]),
    14: (["특허의 예는 TiN 위에 텅스텐 질화막과 <b>SiGe</b>를 쌓은 구조입니다."], ["p_sn"]),
    15: (["PL과 페리 배선에서 위 금속층(M1)으로 올라가는 콘택을 특허에서는 <b>M1C</b>라고 표기합니다."], ["p_m0"]),
    16: (["<b>다마신</b>은 절연막에 홈을 파고 금속을 채운 뒤 CMP로 갈아 배선만 남기는 방식입니다.",
          "뉴스룸은 CMP에서 생기는 스크래치 불량을 <b>CMSC</b>, 산포를 줄이는 제어 방식을 <b>MICO</b>로 소개합니다."], ["film", "cnc"]),
    17: (["<b>MR-MUF</b>는 칩을 쌓은 뒤 액체 보호재를 한 번에 채워 굳히는 공정입니다. 어드밴스드 MR-MUF는 휨 제어와 열 방출을 개선했습니다."], ["hbm", "tsv"]),
}
STEP_FLOORS = {1: (2, 3), 2: (4,), 3: (5,), 4: (6,), 5: (7, 8, 9), 6: (10,), 7: (11, 12, 13, 14), 8: (15, 16), 9: (17,)}


def _box(notes: list[str], keys: list[str]) -> str:
    li = "".join(f'<li style="margin-bottom:4px;">{n}</li>' for n in notes)
    links = " · ".join(
        f'<a href="{SOURCES[k][1]}" target="_blank" rel="noopener noreferrer" style="color:#1d4ed8; font-weight:600;">{escape(SOURCES[k][0])}</a>'
        for k in keys
    )
    return (
        '<div style="background:rgba(21,128,61,0.05); border:1px solid rgba(21,128,61,0.22); border-radius:9px; padding:11px 14px; margin-top:11px; font-size:0.94rem; line-height:1.62;">'
        '<b style="color:#166534; font-size:0.97rem;">📎 SK하이닉스 공개 자료로 더 알아보기</b>'
        f'<ul style="margin:5px 0 6px 18px; padding:0; color:#1c1917;">{li}</ul>'
        f'<div style="font-size:0.85rem; color:#57534e;">출처: {links}</div></div>'
    )


def render_floor_note_html(floor_no: int) -> str:
    return _box(*FLOOR_NOTES[floor_no]) if floor_no in FLOOR_NOTES else ""


def render_step_note_html(step_no: int) -> str:
    notes = [n for f in STEP_FLOORS.get(step_no, ()) for n in FLOOR_NOTES[f][0]]
    keys = list(dict.fromkeys(k for f in STEP_FLOORS.get(step_no, ()) for k in FLOOR_NOTES[f][1]))
    return _box(notes, keys) if notes else ""
