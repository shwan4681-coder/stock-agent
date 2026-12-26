"""Structured DRAM Process Flow Guide (Mechanical-Engineering Friendly Explanations)."""

from __future__ import annotations

import importlib

import semiconductor.flow_diagrams as _flow_diag_mod
if getattr(_flow_diag_mod, "DIAGRAM_REV", "") != "d1_skhynix_color_cutaways":
    importlib.reload(_flow_diag_mod)
from semiconductor.flow_diagrams import (
    render_full_dram_cutaway_html,
    render_step_diagram_img_html,
)

FLOW_REV = "s6_visual_cutaways"

DRAM_PROCESS_STEPS: list[dict] = [
    {
        "step_no": 1,
        "phase": "FEOL",
        "code": "ISO & ACT",
        "title": "소자 분리막 (방수 격벽) · 6F² 대각선 Active (밸브 본체)",
        "color": "#1d4ed8",
        "analogy": "아파트 기초공사에서 옆 세대와 물·전기가 섞이지 않게 콘크리트 방수벽(ISO)을 치고, 각 집마다 물길 기초 블록(ACT)을 촘촘하게 대각선으로 배치하는 작업입니다.",
        "sub_steps": [
            "얇은 보호 코팅(Pad Oxide / SiN Hardmask) 올리기",
            "SPT (Spacer Patterning · SADP/SAQP)로 대각선 Active 모양 정의",
            "ISO 도랑 파기(소자분리 식각) → 벽면에 열처리 산화막·SiN Liner 코팅",
            "절연 유리막(SOD/HDP SiO₂)을 빈틈없이 부어 채우기(Gap-fill)",
            "CMP(화학·기계적 초정밀 연마)로 윗면을 거울처럼 평평하게 갈아내기",
        ],
        "materials": "단결정 실리콘(Si) · SiN(질화규소) · SiO₂(유리질 절연 산화막)",
        "key_metrics": "Active 폭(CD ≈ 10nm급) · 간격(Pitch) · 도랑 깊이 · ISO 내부 빈 공간(Void)=0",
        "defects": "도랑 채움 빈 공간(Void)으로 옆 칸 누설, 섬이 끊기거나(Pinch) 옆과 붙음(Bridge), CMP 과연마(Dishing)",
        "why_it_matters": "대각선 실리콘 섬 1개가 가운데 수도관 입구(BLC) 1개를 공유하고 양끝에 물탱크 연결관(SNC1) 2개를 올립니다. 같은 땅에 가장 많은 셀을 넣는 6F² 설계의 출발점입니다.",
        "furnace_roles": ["NIT"],
        "furnace_note": "Pad SiN 하드마스크 + STI 벽면 LP-CVD SiN 라이너 증착. 웨이퍼 휨과 Active 가장자리 응력(Stress)을 제어하고 CMP 정지층 역할을 맡습니다.",
    },
    {
        "step_no": 2,
        "phase": "FEOL",
        "code": "BG",
        "title": "매립형 게이트 · 워드라인 (Buried Gate · 땅속 밸브 손잡이)",
        "color": "#b45309",
        "analogy": "밸브 손잡이(전기 스위치)를 지상에 튀어나오게 두면 위쪽 수도관(BL)과 부딪치고 간섭이 심합니다. 그래서 아예 실리콘 땅속에 깊게 파묻어(Buried) U자형 물길(Saddle-Fin)을 만든 구조입니다.",
        "sub_steps": [
            "Active와 ISO를 가로질러 깊은 트렌치(도랑) 파기(Recess 식각)",
            "도랑 벽에 아주 얇고 균일한 절연 산화막(Gate Oxide) 성장 — 스위치와 물길 사이 절연벽",
            "하부에 전기가 잘 통하는 금속 코어(TiN + W, 차세대 Mo) 채운 뒤 절반 높이로 깎아내기",
            "상부에 누수 완화용 특수 층(Low-GIDL Poly-Si) 채우기 — 밸브 틈새 압력 집중 완화",
            "최상단을 SiN 뚜껑으로 막고 실리콘 상단과 정확히 수평이 되도록 CMP 연마(Flush Cap)",
        ],
        "materials": "열산화막(SiO₂) · ALD TiN · 텅스텐(W, 차세대 Mo) · Low-GIDL Poly · SiN Cap",
        "key_metrics": "선 저항(R_WL) 낮을수록 빠른 스위치 · U자 채널 길이 · GIDL 누설 최소화",
        "defects": "GIDL(밸브 틈새 미세 누수로 데이터가 빨리 날아감), Row Hammer(옆줄 반복 호출로 데이터 뒤집힘), 금속 빈틈(Seam)",
        "why_it_matters": "최신 1a/1b/1c nm DRAM은 거의 100% 이 Buried Gate를 씁니다. 밸브를 땅속에 묻어 위쪽 BL과의 전기적 간섭(기생용량)을 획기적으로 줄여줍니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "상부 Low-GIDL Work-Function Poly-Si(누수 완화)와 최상단 Flush SiN Capping(좁은 도랑 Seam-Free Gap-fill & CMP 보호)을 담당합니다.",
    },
    {
        "step_no": 3,
        "phase": "MOL",
        "code": "BLC & GBL",
        "title": "비트라인 콘택 & 셀 비트라인/페리 게이트 통합 (GBL)",
        "color": "#b91c1c",
        "analogy": "땅속 밸브 중앙(ACT)에 수직 엘보 파이프(BLC)를 꽂고, 그 위로 수천 개 셀을 가로지르는 긴 메인 수도관(GBL/BL)을 연결합니다. 옆 수도관과 간섭하지 않게 벽면에 ‘공기 단열층(Air-Gap)’을 넣습니다.",
        "sub_steps": [
            "Active 중앙부 BLC(Bit Line Contact) 수직 구멍 뚫기(1bnm/1cnm는 BLC1/BLC2로 2단 분할)",
            "하부 저손상 Poly-Si(SiP) + 이음새 오믹 층(TiSi₂/TiN) + 상부 저저항 W 플러그 채우기",
            "GBL(셀 BL + Peri Gate 통합) 금속 스택(TiN + W, 차세대 Mo/Ru)과 보호 뚜껑(SiN Cap) 쌓기",
            "매립 게이트(BG)와 90° 직교(십자가 모양)로 가늘게 패터닝·식각",
            "BL 양옆 벽면에 Low-k 절연막 또는 빈 공기층(Air-Gap Spacer) 형성 — 간섭 최소",
        ],
        "materials": "Doped Poly-Si(SiP) · TiSi₂/TiN · W(차세대 Mo/Ru) · Air-Gap 공기층",
        "key_metrics": "접촉 마찰(R_c) ↓ · 배선 저항(R_BL) ↓ · 배관 자체 물부피(기생용량 C_BL) ↓",
        "defects": "구멍 오정렬(Misalign) → 옆 BG/SNC1과 합선(Short), 높은 R_c(반응 속도 저하), Air-Gap 붕괴",
        "why_it_matters": "물탱크(SN)의 아주 미세한 수위 변화를 끝단 압력계(Sense Amp)까지 왜곡 없이 전달하는 고속도로입니다. C_BL을 줄일수록 0과 1을 더 정확하게 구분합니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "BLC 하부 In-situ Doped Poly-Si/SiP 플러그(접촉 저항↓)와 BL 상단 SiN Capping(SAC 식각 시 BL을 지키는 방패막, 치밀도/WER 핵심)을 담당합니다.",
    },
    {
        "step_no": 4,
        "phase": "MOL",
        "code": "SNC1 · SNC2 & SNLP",
        "title": "2단 분할 콘택 (SNC1→SNC2) & 랜딩 패드 (SNLP/LP)",
        "color": "#7e22ce",
        "analogy": "실리콘(ACT)에 쇠파이프를 바로 꽂으면 손상·누수가 생기므로, 먼저 부드러운 완충 어댑터(SNC1)를 끼운 뒤 그 위에 저항 낮은 금속 직관(SNC2)을 올리고, 맨 위에 넓은 철골 받침판(LP)을 얹는 3단 연결 공사입니다.",
        "sub_steps": [
            "SNC1 구멍 열기: BL 뚜껑(SiN)은 안 깎이고 사이 틈만 파내는 자가정렬 식각(SAC) 1단계",
            "SNC1 채우기: 실리콘과 잘 맞는 Poly-Si/SiP를 채워 저손상 접합·금속 오염 차단(tREF 보호) 후 중간 높이로 깎기",
            "계면 세정 및 오믹 코팅: SNC1 윗면 산화막을 없애고 Ti/TiN(TiSi₂) 얇은 전도성 접착층 형성",
            "SNC2 채우기: 저항 낮은 W(차세대 Mo) 금속을 채워 상단 평탄화(CMP)",
            "LP(랜딩 패드): EUV 초미세 노광으로 대각선 배열을 벌집(Honeycomb) 위치로 옮겨 주는 금속 받침판 제작",
        ],
        "materials": "SNC1(Poly-Si/SiP) · 계면(TiSi₂/TiN) · SNC2/LP(W, 차세대 Mo) · Low-k 절연막",
        "key_metrics": "SAC 선택비(BL 뚜껑 보호력) · SNC1-2 계면 저항 · 정렬 오차(Overlay < 1.5nm)",
        "defects": "SNC1-2 사이에 산화막 찌꺼기가 남아 저항 폭등, BL과 합선(SAC Fail), LP 옆 패드와 붙음(Bridge)",
        "why_it_matters": "1b/1c nm급으로 좁아지면서 ‘안 새는 것(SNC1)’과 ‘전기 잘 통하는 것(SNC2)’을 한 재질로 동시에 못 맞추기 때문에 2단 분할이 표준 공정이 되었습니다.",
        "furnace_roles": ["POLY"],
        "furnace_note": "SNC1 하부 In-situ Doped Poly-Si/SiP. 실리콘 접합 손상 방지 및 금속 확산 차단(tREF 보호)이 목적이며, 좁은 홀 Void-Free 충진과 도핑 균일도가 핵심입니다.",
    },
    {
        "step_no": 5,
        "phase": "CAP",
        "code": "SN · Diel · PL",
        "title": "스토리지 노드 커패시터 (SN · Supporter · Diel · PL)",
        "color": "#15803d",
        "analogy": "좁은 한 평 땅에 물을 최대한 많이 담기 위해, 임시 거푸집(Mold)을 60층 높이로 쌓고 수직 드릴(HARC)로 뚫어 안쪽에 얇은 금속 껍데기(SN)를 바른 뒤, 3단 철골 버팀망(Supporter)만 남기고 거푸집을 녹여내는 초고난도 건축입니다.",
        "sub_steps": [
            "다층 거푸집(Mold 산화막)과 하/중/상 3단 버팀망(SiN Supporter) 번갈아 쌓기",
            "초고종횡비 수직 식각(HARC): 높이÷지름 60:1 이상 깊게 수직 홀 뚫기(극저온 식각 등 첨단 장비 필수)",
            "ALD(원자 한 층씩 얇게 바르는 증착)로 구멍 내부 벽면에 초박막 TiN 금속 코팅 → 하부 전극(SN) 완성",
            "지지망 일부를 열어 약품으로 거푸집 산화막만 싹 녹여내기(Wet Dip-out) — 기둥이 우뚝 섬",
            "ALD로 외벽에 고유전율 3층 막(ZAZ: ZrO₂/Al₂O₃/ZrO₂) 코팅 → 물탱크 특수 방수막 완성",
            "기둥 사이 빈 공간 전체를 공통 상부 전극(Plate: TiN/SiGe) 금속으로 덮어 마무리",
        ],
        "materials": "거푸집(TEOS/BPSG 산화막) · 버팀망(SiN) · 전극(ALD TiN) · 절연막(ZAZ) · Plate(SiGe)",
        "key_metrics": "용량 Cs (>10 fF/cell) · 유리막 환산 두께(EOT < 0.5nm) · 누설전류(I_leak) · 10년 수명(TDDB)",
        "defects": "건조 시 물 표면장력으로 기둥이 쓰러져 붙음(Leaning/Bridge), 60:1 드릴이 휘거나 바닥이 안 뚫림(HARC Fail)",
        "why_it_matters": "DRAM 미세화의 가장 큰 벽입니다. 바닥 면적은 계속 줄어드는데 데이터 저장 용량(Cs)은 유지해야 해서, 식각(램리서치)과 증착(ALD) 기술력이 곧 회사의 수율과 수익성이 됩니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "60층 기둥을 붙잡는 3단 SiN Supporter(인장/압축 응력 튜닝으로 Leaning 방지)와 상부 Plate Furnace SiGe/Poly Gap-fill(초고종횡비 틈새 빈틈없는 충진)을 담당합니다.",
    },
    {
        "step_no": 6,
        "phase": "BEOL",
        "code": "MLC · M0 · MLM",
        "title": "금속 콘택 (MLC/M0C) · M0 · 다층 배선 (MLM: M1/M2)",
        "color": "#c2410c",
        "analogy": "수억 개 물탱크와 건물 제어실을 완성한 뒤, 옥상에 고압 전력선과 외부 통신 고속도로(M0→M1→M2)를 층층이 까는 배선 마감 공사입니다.",
        "sub_steps": [
            "Plate(공통 지붕) 및 주변 제어회로로 연결되는 수직 구멍(MLC) 뚫고 텅스텐(W) 채우기",
            "M0(하부 로컬 배선, 텅스텐) 깔고 표면 CMP 평탄화",
            "층간 절연막(IMD) 위에 수직 구멍(V0)과 수평 홈(M1)을 동시에 파기(Dual Damascene)",
            "구리 번짐 방지벽(TaN) → 전해 도금(ECP)으로 구리(Cu) 채우기 → 윗면 구리 연마(Cu CMP)",
            "M2/M3 굵은 전원선 + 최상단 습기/충격 보호막(Passivation) 덮기",
        ],
        "materials": "텅스텐(MLC/M0) · 구리(M1/M2, 전기 저항 최소) · TaN 방지벽 · Low-k 절연막",
        "key_metrics": "신호 지연(RC Delay) ↓ · 전압 강하(IR Drop) ↓ · 고전류 수명(EM) ↑",
        "defects": "구리 내부 빈 구멍(Void), 연마 과다(Dishing), 장시간 전류 흐름으로 배선이 깎여 단선(EM)",
        "why_it_matters": "셀이 아무리 빨라도 옥상 도로가 좁거나 저항이 크면 병목(RC Delay)이 생깁니다. DDR5/HBM 초고속 동작의 마지막 퍼즐입니다.",
        "furnace_roles": [],
        "furnace_note": "",
    },
    {
        "step_no": 7,
        "phase": "PKG",
        "code": "HBM · MR-MUF",
        "title": "HBM 적층 패키징 (TSV · SK하이닉스 MR-MUF)",
        "color": "#0f766e",
        "analogy": "DRAM 단층 칩 8~16장을 얇게 갈아 아파트처럼 수직으로 쌓고, 아파트 정중앙에 수천 개 고속 엘리베이터(TSV 구리 기둥)를 뚫은 뒤 열이 잘 빠지는 액상 콘크리트(MR-MUF)로 빈틈없이 채워 굳히는 공정입니다.",
        "sub_steps": [
            "실리콘 웨이퍼를 수직으로 관통하는 구리 기둥(TSV) 구멍 뚫기 및 도금",
            "웨이퍼 뒷면을 종이 절반보다 얇은 ~30μm 수준으로 갈아내기(Back Grinding)",
            "맨 아래 두뇌 역할(Base Logic Die) 위에 DRAM 코어 칩 8장/12장/16장을 초정밀 적층",
            "SK하이닉스 MR-MUF: 칩 사이 미세 납땜 볼(Micro-Bump)을 한꺼번에 녹여 붙인 뒤 액상 봉지재로 빈틈없이 충진",
            "열·전기 고속 테스트로 불량 없는 완벽한 적층 칩(KGSD)만 선별 출하",
        ],
        "materials": "구리(TSV) · 초미세 납땜(SnAg Micro-Bump) · 방열 액상 봉지재(EMC Underfill)",
        "key_metrics": "데이터 고속도로 폭(1024/2048-bit) · 방열 성능 · 칩 휨(Warpage) 억제 · 수율",
        "defects": "미세 납땜 접합 불량(Cold Joint), 내부 기포(Void)로 열 집중, 얇은 칩이 휘어짐(Warpage)",
        "why_it_matters": "AI GPU(엔비디아)가 기다리지 않고 데이터를 먹게 해주는 핵심 후공정입니다. SK하이닉스가 HBM3/HBM3E에서 앞서간 결정적 비결이 방열·수율이 뛰어난 MR-MUF입니다.",
        "furnace_roles": [],
        "furnace_note": "",
    },
]

DRAM_DEFECT_MATRIX: list[dict] = [
    {
        "defect": "SN Leaning / Bridge (기둥 쓰러짐)",
        "stage": "CAP (SN)",
        "cause": "거푸집을 녹인 뒤 세정액을 말릴 때, 물방울 표면장력(빨판 힘)이 60층 기둥을 옆으로 끌어당겨 서로 휘어 붙음",
        "fix": "3단 지지망(Supporter) 보강 · 표면장력이 없는 초임계 CO₂ 건조기 사용 · 기둥 응력 튜닝",
        "impact": "수율 직격 (셀 합선)",
    },
    {
        "defect": "SNC–BLC Short (SAC 실패)",
        "stage": "MOL (SNC)",
        "cause": "포토 정렬이 살짝 틀어지거나, 좁은 틈을 파는 동안 BL 보호 뚜껑(SiN Cap) 모서리가 깎여 구멍이 옆 배선과 뚫림",
        "fix": "BL 뚜껑은 안 건드리는 고선택비 식각 레시피 · 뚜껑 두께 마진 확대 · EUV 정렬 보정",
        "impact": "치명적 배선 합선",
    },
    {
        "defect": "GIDL / tREF Tail (누수·보존시간 저하)",
        "stage": "FEOL (BG)",
        "cause": "잠근 밸브(BG) 모서리에 강한 전압 차이가 몰려 전자가 강제로 틈새를 뚫고 새어나감(물탱크가 빨리 빔)",
        "fix": "Dual-WF(하부 금속 + 상부 Low-GIDL Poly) 적용으로 모서리 전계 완화 · 접합 농도 완만화",
        "impact": "데이터 증발 · 전력 증가",
    },
    {
        "defect": "Row Hammer (옆줄 흔들림 불량)",
        "stage": "FEOL (BG)",
        "cause": "특정 밸브(WL)를 1초에 수만 번 열었다 닫았다 하면, 전자기 진동 간섭으로 옆 칸 물탱크의 물이 새어 0↔1이 바뀜",
        "fix": "많이 두드린 옆 줄을 미리 재충전해 주는 회로(TRR) · 차폐 구조 · 기판 도핑 개선",
        "impact": "보안·신뢰성 치명",
    },
    {
        "defect": "HARC Not-Open / Twisting",
        "stage": "CAP (SN)",
        "cause": "지름 1에 깊이 60이 넘는 바늘구멍을 뚫을 때, 식각 가스가 바닥까지 못 내려가거나 구멍이 뱀처럼 휘어짐",
        "fix": "영하 70°C 이하 극저온 식각(Cryo Etch) · 펄스형 플라즈마로 옆벽 보호막 정밀 제어",
        "impact": "용량 미달 · 미개통",
    },
    {
        "defect": "CMP Dishing / Erosion (과연마)",
        "stage": "ISO / MLM",
        "cause": "배선이 빽빽한 곳과 텅 빈 곳의 단단함이 달라, 연마 패드가 부드러운 구리/산화막을 그릇처럼 오목하게 더 갈아냄",
        "fix": "빈 공간에 가짜 패턴(Dummy)을 채워 밀도 균일화 · 실시간 연마 종료 감지(EPD) · 연마액 개선",
        "impact": "배선 두께 편차 · 단락",
    },
]

DRAM_GLOSSARY: list[dict] = [
    {"term": "ISO", "full": "소자분리막 (Isolation · 타사 STI)", "desc": "옆 셀과 물/전기가 섞이지 않게 땅을 파고 절연 산화막(SiO₂) + SiN Liner로 채운 방수 격벽."},
    {"term": "ACT", "full": "활성 영역 (Active Region)", "desc": "밸브 본체(1T 트랜지스터)가 들어가는 대각선 실리콘 섬. BG가 파고들어 U자 물길(Saddle-Fin) 형성."},
    {"term": "6F²", "full": "셀 면적 규격 (2F × 3F)", "desc": "DRAM 1칸이 차지하는 땅 넓이. 최소 선폭(F) 기준 가로 2칸 × 세로 3칸. 차세대 목표는 4F² VG."},
    {"term": "BG", "full": "매립 게이트 (Buried Gate · 타사 BCAT)", "desc": "밸브 손잡이(WL)를 실리콘 땅속에 파묻은 구조. 위쪽 GBL(BL)과 전기적 간섭이 확 줄어듦."},
    {"term": "Dual-WF", "full": "이중 일함수 게이트 (Dual Work-Function)", "desc": "BG 아랫부분은 저항 낮은 금속(W/Mo), 윗부분은 누수를 줄이는 Poly로 2단 구성한 1bnm/1cnm 핵심 기술."},
    {"term": "WL / PWL", "full": "워드라인 / 통과 워드라인", "desc": "어떤 가로 줄 밸브를 열지 고르는 제어선(WL). ISO 위를 지나가는 줄(PWL)은 Row Hammer 원인."},
    {"term": "GBL (BL)", "full": "셀 비트라인 + 페리 게이트 통합 모듈", "desc": "SK하이닉스에서 셀 비트라인(BL)과 주변회로(Peri) 게이트를 함께 형성하는 핵심 모듈. Sense Amp로 전하 전달."},
    {"term": "BLC (BLC1/2)", "full": "비트라인 콘택 (Bit Line Contact · 타사 DC)", "desc": "ACT 중앙과 GBL(BL)을 바로 잇는 수직 엘보 파이프. 미세화 따라 하부 Poly(1)·상부 금속(2)으로 분할."},
    {"term": "Air-Gap Spacer", "full": "공기 단열 스페이서", "desc": "BL 양옆 절연막 대신 공기(간섭 최소)를 넣어 옆 수도관과의 전기적 간섭(C_BL)을 줄이는 기술."},
    {"term": "SNC1", "full": "하부 스토리지 노드 콘택", "desc": "Active 실리콘에 직접 닿는 연질 완충 어댑터(Poly-Si/SiP). 접합 손상과 금속 침투를 막아 tREF 보호."},
    {"term": "SNC2", "full": "상부 스토리지 노드 콘택", "desc": "SNC1 위에 오믹 실리사이드(TiSi₂)를 바르고 저항 낮은 금속(W/Mo)을 채워 SNLP까지 올리는 2단 콘택."},
    {"term": "SAC", "full": "자가정렬 식각 (Self-Aligned Contact)", "desc": "BL 보호 뚜껑(SiN Cap)은 안 깎이는 선택적 식각으로, 정렬이 살짝 틀어져도 안전하게 사이 틈만 뚫는 기법."},
    {"term": "SNLP (LP)", "full": "스토리지 노드 랜딩 패드 (Landing Pad)", "desc": "좁은 SNC2 위에 얹어 위쪽 거대 물탱크(SN)를 벌집 배열로 옮겨 주는 넓은 금속 받침판."},
    {"term": "SN", "full": "스토리지 노드 (Storage Node)", "desc": "실제 0/1 전하를 담는 60층 높이 초박막 금속 물탱크(CAP 하부전극). 높을수록 용량(Cs) 증가."},
    {"term": "HARC", "full": "초고종횡비 식각 (High Aspect Ratio)", "desc": "지름 1에 깊이 60 이상인 극한의 수직 바늘구멍을 휘지 않게 뚫는 첨단 플라즈마 식각."},
    {"term": "Supporter", "full": "다층 지지망 (3단 SiN 버팀대)", "desc": "거푸집을 녹인 뒤 60층 SN 기둥이 표면장력으로 쓰러지지 않게 층층이 묶어주는 LP-CVD SiN 철골 브레이싱."},
    {"term": "Diel (ZAZ)", "full": "CAP 고유전율 유전막 (ZrO₂/Al₂O₃/ZrO₂)", "desc": "얇은 두께로 누수 없이 전기를 많이 담는 물탱크 특수 방수막."},
    {"term": "PL (Plate)", "full": "상부 공통전극 (Top Plate)", "desc": "수억 개 물탱크 위를 한 장으로 덮은 지붕 전극(TiN + Furnace SiGe/Poly Gap-fill). V_CP = VDD/2."},
    {"term": "MLC (M0C)", "full": "금속 콘택 (Metal Line Contact)", "desc": "PL 지붕 및 제어회로를 옥상 배선(M0/MLM)과 연결하는 수직 콘택."},
    {"term": "M0 / MLM", "full": "다층 금속배선 (Multi-Layer Metal)", "desc": "M0 로컬 배선과 상부 구리 배선층(M1/M2/M3…)을 통칭하는 SK하이닉스 모듈명."},
    {"term": "SPT", "full": "스페이서 멀티패터닝 (SADP / SAQP)", "desc": "노광 한계를 넘기 위해 스페이서 측벽 두께로 선폭을 반씩 쪼개어 더 가늘게 그리는 패터닝 기술."},
    {"term": "Peri / SWD / PUC", "full": "주변회로 / 서브 WL 드라이버 / 셀 하부 배치", "desc": "셀을 구동하는 주변회로(Peri·SWD)를 셀 아래로 숨겨 면적 효율을 극대화하는 기술(PUC)."},
    {"term": "CMP", "full": "화학기계적 평탄화 연마", "desc": "울퉁불퉁하게 쌓인 웨이퍼 윗면을 약품+연마 패드로 나노미터 단위까지 거울처럼 평평하게 갈아내는 공정."},
    {"term": "ALD / LP-CVD Furnace", "full": "원자층 증착 / 배치형 수직 퍼니스", "desc": "단차피복성이 뛰어난 초박막(ALD)과 웨이퍼 수십~백장을 동시에 증착하는 NIT(SiN)·POLY(SiP/SiGe) 퍼니스."},
    {"term": "GIDL", "full": "게이트 유도 누설 (누수)", "desc": "잠근 밸브 모서리에 걸린 강한 압력차 때문에 전자가 억지로 새어나가 데이터 보존시간(tREF)을 깎는 현상."},
    {"term": "Row Hammer", "full": "인접 행 간섭 불량 (RHH)", "desc": "한 줄의 밸브를 미친 듯이 두드리면 옆 줄 물탱크 전하가 흔들려 0↔1 데이터가 뒤집히는 현상."},
    {"term": "Mo / Ru 배선", "full": "몰리브덴 / 루테늄 차세대 금속", "desc": "선이 너무 가늘어져 텅스텐(W)의 마찰 저항이 급증하자, 더 잘 통하는 금속으로 갈아타는 신소재."},
    {"term": "4F² VG", "full": "수직 게이트 (Vertical Gate · 타사 VCT)", "desc": "누워있던 밸브(ACT)를 수직으로 세워 1셀 면적을 6F²→4F²로 줄이는 SK하이닉스 차세대 플랫폼(Back Gate·BLS·PUC)."},
    {"term": "3D DRAM", "full": "적층형 3D DRAM", "desc": "단층 주택처럼 옆으로만 줄이는 한계를 넘어, 아파트처럼 셀을 층층이 위로 쌓아 올리는 장기 목표."},
    {"term": "TSV / MR-MUF", "full": "수직 관통전극 / 방열 몰딩 접합", "desc": "HBM 칩 여러 장을 뚫는 고속 엘리베이터(TSV)와, 열 잘 빠지는 액상 봉지재로 한 번에 굳히는 SK하이닉스 기술(MR-MUF)."},
    {"term": "Hybrid Bonding", "full": "구리-구리 직접 접합", "desc": "칩 사이 미세 납땜 볼(Bump) 없이 구리 면과 절연 면을 원자 단위로 매끈하게 맞붙여 두께·발열을 확 줄이는 기술."},
]


def _compact(html: str) -> str:
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def render_process_pipeline_strip_html() -> str:
    pills = []
    for i, s in enumerate(DRAM_PROCESS_STEPS):
        arrow = '<span style="color:#a8a29e; font-size:0.95rem; font-weight:700;">→</span>' if i < len(DRAM_PROCESS_STEPS) - 1 else ""
        pills.append(
            f'<div style="background:#ffffff; border:1px solid {s["color"]}38; border-top:3px solid {s["color"]}; border-radius:10px; padding:8px 11px; min-width:112px; text-align:center;">'
            f'<div style="font-size:0.64rem; font-weight:800; color:{s["color"]}; letter-spacing:0.06em;">STEP {s["step_no"]} · {s["phase"]}</div>'
            f'<div style="font-size:0.84rem; font-weight:800; color:#1c1917; margin-top:2px;">{s["code"]}</div>'
            f'</div>{arrow}'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:14px 16px; margin:8px 0 14px 0; overflow-x:auto;">
      <div style="font-size:0.74rem; font-weight:700; color:#57534e; margin-bottom:8px;">🔄 DRAM 웨이퍼 제조 전체 흐름 (기초·밸브 → 배관·콘택 → 물탱크 → 옥상 송전망 → 아파트 적층)</div>
      <div style="display:flex; align-items:center; gap:7px; flex-wrap:nowrap; min-width:max-content;">
        {"".join(pills)}
      </div>
    </div>
    """)


def render_process_step_cards_html(steps: list[dict]) -> str:
    if not steps:
        return '<div class="glass-card" style="padding:18px; color:#57534e;">검색 조건에 맞는 공정 단계가 없습니다.</div>'

    cards = []
    for s in steps:
        li_html = "".join(
            f'<li style="margin-bottom:4px;">{sub}</li>' for sub in s["sub_steps"]
        )
        f_roles = s.get("furnace_roles") or []
        f_pills = "".join(
            (
                '<span style="font-size:0.65rem; font-weight:800; color:#0e7490; background:rgba(6,182,212,0.14); border:1px solid rgba(6,182,212,0.42); padding:2px 7px; border-radius:999px; margin-left:5px;">💎 NIT</span>'
                if r == "NIT"
                else '<span style="font-size:0.65rem; font-weight:800; color:#be185d; background:rgba(236,72,153,0.12); border:1px solid rgba(236,72,153,0.42); padding:2px 7px; border-radius:999px; margin-left:5px;">🟣 POLY</span>'
            )
            for r in f_roles
        )
        f_note_html = (
            f'<div style="font-size:0.79rem; color:#0f172a; margin-bottom:10px; padding:8px 11px; '
            f'background:linear-gradient(90deg, rgba(6,182,212,0.10), rgba(236,72,153,0.10)); '
            f'border:1px solid rgba(8,145,178,0.34); border-radius:8px; line-height:1.5;">'
            f'🔥 <b style="color:#0e7490;">Furnace NIT/POLY 담당 포인트:</b> {s["furnace_note"]}</div>'
            if s.get("furnace_note")
            else ""
        )
        cards.append(
            f'<div class="glass-card" style="padding:16px 18px; border-left:4px solid {s["color"]}; margin-bottom:12px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:8px;">'
            f'<div>'
            f'<span style="font-size:0.68rem; font-weight:800; color:{s["color"]}; background:{s["color"]}14; padding:2px 8px; border-radius:999px; margin-right:6px;">STEP {s["step_no"]} · {s["phase"]}</span>'
            f'<span style="font-size:1.00rem; font-weight:800; color:#1c1917;">{s["code"]} — {s["title"]}</span>'
            f'{f_pills}'
            f'</div>'
            f'<span style="font-size:0.71rem; font-weight:600; color:#57534e; background:rgba(28,25,23,0.05); padding:2px 9px; border-radius:6px;">{s["materials"]}</span>'
            f'</div>'
            f'{f_note_html}'
            f'<div style="font-size:0.80rem; color:#78350f; margin-bottom:7px; padding:8px 11px; background:rgba(245,158,11,0.10); border:1px solid rgba(245,158,11,0.28); border-radius:8px; line-height:1.5;">🔧 <b>기계·생활 비유:</b> {s["analogy"]}</div>'
            f'<div style="font-size:0.80rem; color:#292524; margin-bottom:10px; padding:7px 11px; background:rgba(28,25,23,0.03); border-radius:8px; line-height:1.5;">💡 <b>왜 중요한가요?:</b> {s["why_it_matters"]}</div>'
            f'<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(290px, 1fr)); gap:14px; align-items:start;">'
            f'<div>'
            f'{render_step_diagram_img_html(s["step_no"])}'
            f'<div style="font-size:0.69rem; color:#57534e; margin-top:5px; text-align:center;">📐 STEP {s["step_no"]} 구조 단면도 · 컬러 하이라이트 (우클릭으로 확대/저장 가능)</div>'
            f'</div>'
            f'<div style="display:flex; flex-direction:column; gap:8px;">'
            f'<div>'
            f'<div style="font-size:0.72rem; font-weight:800; color:#57534e; margin-bottom:4px;">세부 작업 순서 (쉬운 풀이)</div>'
            f'<ol style="margin:0 0 0 16px; padding:0; font-size:0.79rem; color:#292524; line-height:1.54;">{li_html}</ol>'
            f'</div>'
            f'<div style="background:rgba(29,78,216,0.05); border:1px solid rgba(29,78,216,0.14); border-radius:8px; padding:8px 10px; font-size:0.78rem; line-height:1.48;">'
            f'<b style="color:#1e40af;">📏 핵심 관리 목표 (KPI)</b><br/><span style="color:#292524;">{s["key_metrics"]}</span>'
            f'</div>'
            f'<div style="background:rgba(185,28,28,0.05); border:1px solid rgba(185,28,28,0.14); border-radius:8px; padding:8px 10px; font-size:0.78rem; line-height:1.48;">'
            f'<b style="color:#b91c1c;">⚠️ 자주 나는 불량</b><br/><span style="color:#292524;">{s["defects"]}</span>'
            f'</div>'
            f'</div>'
            f'</div>'
            f'</div>'
        )
    return _compact("".join(cards))


def render_skhynix_term_compare_html() -> str:
    """Render an SK Hynix Fab vs Competitor/Textbook DRAM terminology comparison table."""
    pairs = [
        ("ISO", "STI (Shallow Trench Isolation)", "소자분리막 · Active 구획 격벽"),
        ("BG (Buried Gate)", "BCAT / RCAT", "매립형 워드라인 게이트"),
        ("BLC (BLC1/2)", "DC (Direct Contact)", "Active 중앙 ↔ 비트라인 연결 콘택"),
        ("GBL (BL)", "BL + Peri Gate", "셀 비트라인 · 주변회로 게이트 통합 공정"),
        ("SNC1 / SNC2", "BC (Buried Contact)", "Active 양끝 ↔ CAP 연결 2단 콘택"),
        ("SNLP (LP)", "Landing Pad", "SNC2 상단 벌집 재배치 금속 패드"),
        ("Diel (ZAZ)", "High-k Dielectric", "CAP 고유전 절연막 (ZrO₂/Al₂O₃/ZrO₂)"),
        ("PL (Plate)", "Top Plate", "CAP 상부 공통전극 · Furnace SiGe/Poly"),
        ("MLC / M0 / MLM", "MC / BEOL Metal", "금속 콘택 · 다층 금속배선 (M1/M2…)"),
        ("SPT", "SADP / SAQP", "스페이서 기반 멀티패터닝"),
        ("4F² VG (Back Gate · BLS · PUC)", "4F² VCT", "차세대 수직 게이트 DRAM 플랫폼"),
    ]
    rows = [
        f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
        f'<td style="padding:7px 10px; font-weight:800; color:#0e7490; white-space:nowrap;">{hx}</td>'
        f'<td style="padding:7px 10px; color:#57534e; white-space:nowrap;">{other}</td>'
        f'<td style="padding:7px 10px; color:#292524;">{desc}</td>'
        f'</tr>'
        for hx, other, desc in pairs
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:16px 18px; margin:14px 0; overflow-x:auto; border-left:4px solid #0891b2;">
      <div style="font-weight:800; font-size:0.95rem; color:#1c1917; margin-bottom:4px;">🏢 SK하이닉스 Fab 표준 용어 ↔ 타사/교과서 용어 대조표</div>
      <div style="font-size:0.75rem; color:#57534e; margin-bottom:9px;">이천·청주 Fab 현장 공식 모듈명 기준 (타사·학회 발표 자료 볼 때도 바로 매칭 가능)</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.79rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.14); color:#78716c; font-size:0.72rem;">
            <th style="padding:7px 10px; text-align:left;">SK하이닉스 공식 용어</th>
            <th style="padding:7px 10px; text-align:left;">타사(삼성 등) / 교과서</th>
            <th style="padding:7px 10px; text-align:left;">쉬운 설명</th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
    """)


def render_nextgen_roadmap_html() -> str:
    """Render 4-column next-generation DRAM & HBM technology roadmap cards in plain Korean."""
    cards_data = [
        ("1bnm / 1cnm (현재 주력)", "#1d4ed8", "6F² · BG · SNC1/2 · GBL", "단층 땅 안에서 최대한 좁히는 단계. 밸브를 땅속에 묻고(BG) 콘택을 완충+금속 2단(SNC1/2)으로 나눠 누수와 저항을 동시에 잡습니다."),
        ("1dnm 이후 (SK하이닉스 차세대)", "#7e22ce", "4F² VG (Vertical Gate)", "누워있던 밸브(트랜지스터)를 수직으로 세워 면적을 6F² → 4F²로 줄이는 SK하이닉스 플랫폼. Back Gate·BLS·PUC를 결합합니다. (타사명: 4F² VCT)"),
        ("장기 (3D 적층)", "#15803d", "3D DRAM (아파트식 적층)", "더 이상 옆으로 줄이기 어려우면 3D NAND처럼 셀 자체를 아파트 층층이 위로 쌓아 올리는 구조로 진화합니다."),
        ("HBM4 · 16H+ (패키징)", "#b45309", "2048-bit · Advanced MR-MUF · Hybrid Bonding", "데이터 고속도로 폭을 2배(1024→2048차선)로 넓히고, Advanced MR-MUF와 구리 직접 접합(Hybrid Bonding)을 세대별로 적용합니다."),
    ]
    cards = [
        f'<div style="background:#ffffff; border:1px solid {col}2e; border-top:3px solid {col}; border-radius:12px; padding:12px 13px;">'
        f'<div style="font-size:0.68rem; font-weight:800; color:{col}; letter-spacing:0.04em;">{era}</div>'
        f'<div style="font-size:0.90rem; font-weight:800; color:#1c1917; margin:3px 0 5px 0;">{title}</div>'
        f'<div style="font-size:0.76rem; color:#57534e; line-height:1.5;">{desc}</div>'
        f'</div>'
        for era, col, title, desc in cards_data
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:16px 18px; margin:14px 0;">
      <div style="font-weight:800; font-size:0.95rem; color:#1c1917; margin-bottom:10px;">🚀 차세대 DRAM · HBM 공정 로드맵 (쉽게 이해하기)</div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:10px;">
        {"".join(cards)}
      </div>
    </div>
    """)


def render_defect_matrix_html() -> str:
    rows = []
    for d in DRAM_DEFECT_MATRIX:
        rows.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:9px 10px; font-weight:800; color:#1c1917; white-space:nowrap;">{d["defect"]}</td>'
            f'<td style="padding:9px 8px; text-align:center;"><span style="font-size:0.70rem; font-weight:700; color:#1e40af; background:rgba(30,64,175,0.08); padding:2px 7px; border-radius:5px; white-space:nowrap;">{d["stage"]}</span></td>'
            f'<td style="padding:9px 10px; color:#292524; line-height:1.45;">{d["cause"]}</td>'
            f'<td style="padding:9px 10px; color:#15803d; font-weight:600; line-height:1.45;">{d["fix"]}</td>'
            f'<td style="padding:9px 8px; color:#b91c1c; font-weight:700; white-space:nowrap;">{d["impact"]}</td>'
            f'</tr>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:18px 20px; margin:14px 0; overflow-x:auto;">
      <div style="font-weight:800; font-size:0.96rem; color:#1c1917; margin-bottom:10px;">⚠️ DRAM 수율 킬러 불량 · 대책 요약표 (쉬운 원인 설명)</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.80rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.14); color:#78716c; font-size:0.73rem;">
            <th style="padding:8px 10px; text-align:left;">불량명</th>
            <th style="padding:8px 8px; text-align:center;">발생 단계</th>
            <th style="padding:8px 10px; text-align:left;">왜 생기나요? (물리적 원인)</th>
            <th style="padding:8px 10px; text-align:left;">어떻게 고치나요? (대책)</th>
            <th style="padding:8px 8px; text-align:left;">영향</th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
    """)


def render_glossary_html(query: str = "") -> str:
    q = query.strip().lower()
    items = [
        g for g in DRAM_GLOSSARY
        if not q or q in g["term"].lower() or q in g["full"].lower() or q in g["desc"].lower()
    ]
    if not items:
        return '<div class="glass-card" style="padding:16px; color:#57534e;">일치하는 용어가 없습니다.</div>'

    cards = [
        f'<div style="background:#ffffff; border:1px solid rgba(28,25,23,0.08); border-radius:10px; padding:10px 12px;">'
        f'<div style="font-size:0.86rem; font-weight:800; color:#1c1917;">{g["term"]}</div>'
        f'<div style="font-size:0.69rem; font-weight:600; color:#1d4ed8; margin:1px 0 4px 0;">{g["full"]}</div>'
        f'<div style="font-size:0.76rem; color:#57534e; line-height:1.48;">{g["desc"]}</div>'
        f'</div>'
        for g in items
    ]
    return _compact(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:9px; margin-top:8px;">
      {"".join(cards)}
    </div>
    """)
