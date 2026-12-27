"""Structured DRAM Process Flow Guide (Mechanical-Engineering Friendly Explanations)."""

from __future__ import annotations

import importlib

import semiconductor.flow_diagrams as _flow_diag_mod
if getattr(_flow_diag_mod, "DIAGRAM_REV", "") != "d5_hidpi_readable_svgs":
    importlib.reload(_flow_diag_mod)
from semiconductor.flow_diagrams import (
    render_6f2_tile_explainer_img_html,
    render_full_dram_cutaway_html,
    render_step_diagram_img_html,
)

import semiconductor.floor_cutaways as _floor_cut_mod
if getattr(_floor_cut_mod, "FLOOR_DIAG_REV", "") != "f1_17_unbundled_floor_svgs":
    importlib.reload(_floor_cut_mod)
from semiconductor.floor_cutaways import render_floor_diagram_img_html

FLOW_REV = "s11_17_visual_floor_cards"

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
        "furnace_note": "① Pad SiN(ISO CMP 정지막) + ② SPT 멀티패터닝 스페이서 SiN + ③ ISO 벽면 LP-CVD SiN Liner(열산화 부피팽창 응력 차단·tREF 누수 방지) 3종 NIT가 투입됩니다.",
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
        "materials": "Doped Poly-Si(SiP) · BLC SiN Liner · TiSi₂/TiN · W(Mo/Ru) · NAN(SiN-Air-SiN) & SAC SiN Cap",
        "key_metrics": "접촉 마찰(R_c) ↓ · 배선 저항(R_BL) ↓ · 배관 간섭(기생용량 C_BL-SNC) ↓",
        "defects": "구멍 오정렬(Misalign) → 옆 BG/SNC1과 합선(Short), 높은 R_c(반응 속도 저하), Air-Gap Sealing 불량·붕괴",
        "why_it_matters": "물탱크(SN)의 아주 미세한 수위 변화를 끝단 압력계(Sense Amp)까지 왜곡 없이 전달하는 고속도로입니다. C_BL을 줄일수록 0과 1을 더 정확하게 구분합니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "🟣 BLC 하부 Poly-Si/SiP 플러그 + 💎 ① BLC 측벽 SiN Liner(SNC1 단락 방지), ② GBL 상단 SAC SiN Cap(방패막), ③ N-O-N → N-A-N 다중 스페이서 내·외벽 SiN(Low-k SiBN/SiCN) 및 상단 Air-Gap Sealing SiN까지 고난도 NIT 공정이 집중됩니다.",
    },
    {
        "step_no": 4,
        "phase": "MOL",
        "code": "SNC1 · SNC2 & SNLP",
        "title": "2단 분할 콘택 (SNC1→SNC2) & 랜딩 패드 (SNLP/LP)",
        "color": "#7e22ce",
        "analogy": "실리콘(ACT)에 쇠파이프를 바로 꽂으면 손상·누수가 생기므로, 먼저 부드러운 완충 어댑터(SNC1)를 끼운 뒤 그 위에 저항 낮은 금속 직관(SNC2)을 올리고, 맨 위에 넓은 철골 받침판(LP)을 얹는 3단 연결 공사입니다.",
        "sub_steps": [
            "SNC Fence SiN 매립: GBL 사이 긴 골짜기를 가로막는 질화막 칸막이(Fence SiN)를 세워 앞뒤 셀 콘택 홀을 개별 분리",
            "SNC1 채우기: 자가정렬 식각(SAC) 후 실리콘과 잘 맞는 Poly-Si/SiP를 채워 저손상 접합(tREF 보호) 후 중간 높이로 에치백",
            "SNC2 측벽 SiN Spacer & 계면 오믹: 상부 SNC2 측벽에 초박막 SiN(또는 Low-k SiBN/SiCN) 스페이서·Air-Gap 밀봉막을 입히고 바닥에 TiSi₂/TiN 형성",
            "SNC2 & SNLP 금속화: 저항 낮은 W(차세대 Mo)을 채운 뒤 EUV로 벌집(Honeycomb) 랜딩패드(SNLP) 및 상부 SNC2 분리 홈 식각",
            "LP Isolation & SN ESL SiN: 패드 사이 분리 홈을 SiN으로 Void 없이 꽉 채워 절연하고, 그 위에 60:1 SN 식각 정지막(ESL SiN) 증착",
        ],
        "materials": "SNC1(Poly/SiP) · SNC Fence SiN · SNC2 Spacer SiN(SiBN/SiCN) · TiSi₂/W/Mo · LP Iso & ESL SiN",
        "key_metrics": "Fence/LP SiN Void=0 · SAC 선택비 · 기생용량(C_BL-SNC) ↓ · SNC1-2 계면 저항 · Overlay < 1.5nm",
        "defects": "Fence/LP SiN 내부 Void로 인접 콘택·패드 합선(Bridge), 측벽 SiN 손상으로 BL Air-Gap 침투, 계면 산화막 잔류(Open)",
        "why_it_matters": "1bnm/1cnm에서 ‘안 새는 하부(SNC1 Poly)’와 ‘저항 낮은 상부(SNC2 금속)’를 나누면서, 좁아진 상부 SNC2~SNLP 사이를 각종 고품위 NIT(Fence · Spacer · LP Iso · ESL)로 빈틈없이 격리하는 것이 수율의 핵심입니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "🟣 SNC1 In-situ Doped Poly/SiP + 💎 SNC2·SNLP 핵심 NIT 3종: ① SNC Fence SiN(셀 간 콘택 칸막이), ② SNC2 Sidewall Spacer & Air-Gap Sealing SiN(금속 침투 차단·기생용량 제어), ③ SNLP Isolation Gap-fill & SN HARC ESL SiN(패드 절연 및 후속 불산 Dip-out 방수 바닥판).",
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
        "furnace_roles": ["NIT"],
        "furnace_note": "참고(BEOL 저온 NIT): 고온 LP-CVD 대신 하부 구리 배선이 녹지 않는 저온 PE-CVD 계열로 비아 식각정지·구리 확산방지막(SiCN/SiN ESL)과 최외곽 습기 차단막(Passivation SiN)을 증착합니다.",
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
    {"term": "Air-Gap / NAN Spacer", "full": "Nitride-Air-Nitride 다중 스페이서", "desc": "GBL 측벽에 내측 SiN – 빈 공기층(k≈1.0) – 외측 SiN(SiBN/SiCN) 및 상단 Sealing SiN을 씌워 기생용량을 극한으로 낮춘 구조."},
    {"term": "SNC Fence SiN", "full": "콘택 분리 칸막이 질화막 (Fence Nitride)", "desc": "GBL 사이 긴 골짜기를 가로막아 앞뒤 셀의 SNC1/SNC2 구멍을 개별 칸으로 뚝뚝 끊어주는 핵심 LP-CVD/ALD SiN 격벽."},
    {"term": "SNC1", "full": "하부 스토리지 노드 콘택", "desc": "Active 실리콘에 직접 닿는 연질 완충 어댑터(Poly-Si/SiP). 접합 손상과 금속 침투를 막아 tREF 보호."},
    {"term": "SNC2", "full": "상부 스토리지 노드 콘택", "desc": "측벽 SiN Spacer로 BL과 절연된 채 TiSi₂ 오믹층 위에 W/Mo 금속을 채워 SNLP까지 올리는 2단 콘택."},
    {"term": "SAC", "full": "자가정렬 식각 (Self-Aligned Contact)", "desc": "BL 보호 뚜껑(SiN Cap)과 Fence/Spacer SiN은 안 깎이는 고선택비 식각으로 좁은 콘택 구멍을 여는 기법."},
    {"term": "SNLP & LP Iso/ESL SiN", "full": "랜딩 패드 & 패드 분리/식각정지 질화막", "desc": "벌집 배열 금속 패드(SNLP) 사이 분리 홈을 SiN으로 메워 쇼트를 막고, 위쪽 60:1 SN 식각·불산 세정을 막아내는 방수 바닥판."},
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


def _clean_html_md(txt: str) -> str:
    """Convert simple **bold** and `code` inside LAYER_BY_LAYER_STORY strings into clean HTML."""
    import re
    txt = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", txt)
    txt = re.sub(r"`([^`]+)`", r'<code style="background:rgba(28,25,23,0.07); padding:1px 5px; border-radius:4px; font-size:0.90rem; font-weight:700;">\1</code>', txt)
    return txt


def render_beginner_zero_base_guide_html() -> str:
    """Render a zero-prerequisite guide explaining 1T1C, F / 6F², doping/ohmic, and the 4 basic fab actions."""
    tile_img = render_6f2_tile_explainer_img_html()
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:10px 0 16px 0; border-left:5px solid #2563eb; background:linear-gradient(180deg, rgba(37,99,235,0.05), #faf9f6);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
        <div style="font-size:1.18rem; font-weight:800; color:#1c1917;">🐣 완전 비전공자용 0단계 기초 — DRAM · 6F² · 반도체 4대 작업부터 1분 만에 이해하기</div>
        <span style="font-size:0.84rem; font-weight:800; color:#1d4ed8; background:rgba(37,99,235,0.11); padding:3px 11px; border-radius:999px;">전기·물리 몰라도 OK</span>
      </div>

      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:13px; margin-bottom:14px; font-size:0.95rem; line-height:1.65;">
        <div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:11px; padding:14px 16px;">
          <b style="color:#1d4ed8; font-size:1.02rem;">1️⃣ DRAM 1칸(1셀) = 물탱크 1개 + 수도꼭지 1개 (1T1C)</b><br/>
          컴퓨터는 모든 정보를 <b>0</b>과 <b>1</b>로 기억합니다. 아주 작은 <b>물탱크(커패시터 1C = SN)</b>에 물(전기 알갱이)을 가득 채우면 <b>1</b>, 비우면 <b>0</b>입니다. 그 물탱크 입구를 잠그고 여는 <b>수도꼭지 밸브(트랜지스터 1T = ACT)</b>가 딱 1개 붙어 있어서 <b>1T1C</b>라고 부릅니다. 손톱만 한 칩 안에 이 ‘물탱크+밸브 세트’가 수백억 개 들어 있습니다.
        </div>
        <div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:11px; padding:14px 16px;">
          <b style="color:#b45309; font-size:1.02rem;">2️⃣ 반도체 공장에서 매일 반복하는 딱 4가지 동작</b><br/>
          • <b>증착(바르기)</b>: 페인트·시멘트처럼 얇은 막을 위에서 덮어 쌓기 <i>(NIT/POLY 퍼니스가 바로 여기!)</i><br/>
          • <b>노광(밑그림)</b>: 빛(EUV 등)으로 어디를 남기고 파낼지 도장 찍기<br/>
          • <b>식각(파내기)</b>: 밑그림대로 구멍·도랑을 플라즈마/약품으로 파내기<br/>
          • <b>연마(CMP·갈아내기)</b>: 윗면을 사포로 갈아 거울처럼 평평하게 수평 맞추기
        </div>
        <div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:11px; padding:14px 16px;">
          <b style="color:#7e22ce; font-size:1.02rem;">3️⃣ 자주 나오는 외계어 3개만 미리 번역!</b><br/>
          • <b>도핑(Doping)</b>: 순수 실리콘(모래 성분)은 전기가 안 통합니다. 여기에 인(P) 같은 알갱이를 살짝 섞어 전기가 통하게 만드는 작업입니다.<br/>
          • <b>오믹(Ohmic) 층</b>: 실리콘과 금속을 그냥 붙이면 전기가 튕겨 나가서, 둘 사이에 발라주는 ‘전기 잘 통하는 접착제(TiSi₂)’입니다.<br/>
          • <b>선택비(Selectivity)</b>: “유리(SiO₂)만 싹 녹이고 질화막(SiN)은 절대 안 깎는” 약품의 편식 능력입니다.
        </div>
      </div>

      {tile_img}
    </div>
    """)


LAYER_BY_LAYER_STORY: list[dict] = [
    {
        "floor": "01층 (지하 암반)",
        "code": "P-Si 기판 (SUB)",
        "role_tag": "기초 바닥판",
        "furnace": [],
        "color": "#475569",
        "what": "동그란 300mm 실리콘 원판(웨이퍼) 그 자체입니다. 아파트 단지 전체가 올라갈 ‘단단한 암반 지반’입니다.",
        "why_here": "맨 아래 바닥이 있어야 그 위를 파서 방수벽도 세우고 밸브도 심을 수 있습니다. 바닥에 약한 음(-) 압력을 걸어두어 위층 물이 바닥으로 새지 않게 잡아줍니다.",
        "how": "모래에서 뽑아낸 초고순도 실리콘 기둥을 얇은 원판으로 썰어 거울처럼 매끈하게 닦아 준비합니다.",
    },
    {
        "floor": "02층 (땅속 방수벽)",
        "code": "ISO (소자분리막 & SiN Liner)",
        "role_tag": "옆집 칸막이 벽",
        "furnace": ["NIT"],
        "color": "#0284c7",
        "what": "옆집(옆 셀)과 물·전기가 절대 섞이지 않게 땅을 파고 유리 성분의 절연재(`SiO₂`)를 부어 굳힌 ‘지하 콘크리트 방수 격벽’입니다.",
        "why_here": "이 벽을 가장 먼저 쳐서 땅을 한 집씩 구획해 놓아야, 옆집 밸브를 열 때 우리 집 데이터가 같이 새어나가는 대형 사고를 막습니다.",
        "how": "실리콘 땅에 좁은 도랑을 판 뒤, 벽면에 **💎 퍼니스 질화막(`ISO SiN Liner` — 콘크리트가 열팽창할 때 실리콘이 찌그러지지 않게 감싸는 완충 시트)**을 먼저 바르고 유리막으로 채운 뒤 윗면을 평평하게 갑니다(CMP).",
    },
    {
        "floor": "03층 (밸브 몸통)",
        "code": "ACT (Active · 6F² 대각선 섬)",
        "role_tag": "수도꼭지 몸통 (1T)",
        "furnace": ["NIT"],
        "color": "#2563eb",
        "what": "02층 방수벽(`ISO`)을 치고 남아서 섬처럼 솟아 있는 ‘실리콘 땅덩어리’입니다. 물이 지나가는 **수도꼭지 밸브 몸통**이 됩니다.",
        "why_here": "위 그림에서 보셨듯 땅(타일 6장 = `6F²`)을 아끼려고 **약 15~20° 대각선**으로 길쭉하게 만듭니다. 한 덩어리의 정중앙은 공동 현관(수도관 입구 `BLC`)이 되고, 양쪽 끝은 두 집의 물탱크 입구(`SNC1`)가 됩니다.",
        "how": "선폭이 너무 가늘어 일반 빛으로는 못 그리므로, 임시 벽 옆에 **💎 질화막 자(`SPT SiN`)**를 덧대 선을 반씩 쪼개 그리는 기법으로 깎아 만든 뒤, 위쪽에 인(`P`)을 섞어(`n+` 도핑) 전기가 잘 드나들게 합니다.",
    },
    {
        "floor": "04층 (땅속 밸브 손잡이)",
        "code": "BG (Buried Gate · 워드라인 WL)",
        "role_tag": "지하 매립 레버",
        "furnace": ["NIT", "POLY"],
        "color": "#d97706",
        "what": "수도꼭지 밸브(`ACT`)를 열고 잠그는 ‘긴 가로 방향 스위치 레버(워드라인)’입니다. 특이하게 땅 위로 튀어나오지 않고 **03층 실리콘 땅속에 깊숙이 파묻혀(Buried)** 있습니다.",
        "why_here": "레버가 땅 위에 튀어나와 있으면 바로 위에 깔릴 수도관(`GBL`)과 부딪치고 전기 간섭이 심해집니다. 땅속에 파묻으면 지상 공간이 평평해지고, 밸브 속 물길이 **U자 모양(Saddle-Fin)**으로 길어져 잠갔을 때 물이 훨씬 덜 샙니다!",
        "how": "실리콘 섬을 가로질러 홈을 깊게 판 뒤 4층으로 채웁니다: ① 얇은 절연막 → ② 하부 고속 금속(`W/Mo`) → ③ **🟣 상부 누수 완화용 `Low-GIDL Poly`(퍼니스)** → ④ **💎 맨 위 맨홀 뚜껑 `Flush SiN Cap`(퍼니스 질화막)**으로 덮고 땅 표면과 똑같은 높이로 평평하게 갑니다.",
    },
    {
        "floor": "05층 (중앙 직결 파이프)",
        "code": "BLC (비트라인 콘택 + SiN Liner)",
        "role_tag": "밸브 중앙 엘보 관",
        "furnace": ["NIT", "POLY"],
        "color": "#e11d48",
        "what": "땅속 밸브(`ACT`)의 정중앙 입구와, 바로 위층에 지나갈 긴 수도관(`GBL`)을 수직으로 이어주는 ‘짧은 연결 기둥(엘보 피팅)’입니다.",
        "why_here": "밸브는 땅바닥에 있고 수도관은 공중에 지나가므로, 둘을 연결해 줄 수직 파이프가 먼저 꽂혀야 합니다.",
        "how": "중앙 땅을 뚫고 옆벽에 **💎 절연 테이프(`BLC SiN Liner`)**를 두른 뒤, 실리콘 땅과 부드럽게 잘 붙는 **🟣 도핑 폴리실리콘(`Poly/SiP`, 퍼니스)**과 금속을 채워 넣습니다.",
    },
    {
        "floor": "06층 (메인 수도관 + 공기 단열벽)",
        "code": "GBL / BL (셀 비트라인 + SAC Cap + NAN Air-Gap)",
        "role_tag": "긴 데이터 수도관",
        "furnace": ["NIT"],
        "color": "#dc2626",
        "what": "04층 스위치 선(`BG`)과 십자가(90°) 방향으로 가로지르며, 수천 개 물탱크에서 나온 물을 끝단 센서(Sense Amp)까지 실어 나르는 ‘긴 메인 수도관’입니다.",
        "why_here": "05층 `BLC` 바로 위에 얹혀야 중앙 입구와 직결됩니다. 이때 수도관 위에는 **두꺼운 방탄 헬멧(`SAC SiN Cap`)**을 씌우고, 양옆 벽에는 **빈 공기 터널(`NAN: 질화막-공기-질화막`)**을 만듭니다.",
        "how": "금속(`W` 또는 `Mo`) 위에 **💎 두꺼운 퍼니스 질화막 헬멧(`SiN Cap`)**을 올린 뒤 가늘게 깎습니다. 그다음 양옆에 **💎 얇은 질화막-임시유리막-질화막**을 바르고 가운데 유리막만 빼내어 ‘빈 공기 단열층(Air-Gap)’을 만든 뒤 상단을 **💎 질화막으로 밀봉(`Sealing SiN`)**합니다(옆 배관과 신호 간섭 최소화!).",
    },
    {
        "floor": "07층 (물탱크 쪽 1단 완충관)",
        "code": "SNC1 (하부 스토리지 노드 콘택)",
        "role_tag": "실리콘 완충 어댑터",
        "furnace": ["POLY"],
        "color": "#7c3aed",
        "what": "이제 밸브(`ACT`)의 양쪽 끝에서 위쪽 물탱크(`SN`)로 올라가는 기둥을 세울 차례입니다. 그중 **아랫부분 절반**을 차지하는 ‘부드러운 실리콘 완충 파이프’입니다.",
        "why_here": "06층 수도관(`GBL`)과 수도관 사이의 좁은 골짜기 바닥(`ACT` 양끝)에 쇠파이프(금속)를 바로 꽂으면 실리콘 땅이 상처 나고 금속 가루가 스며들어 물탱크 물이 줄줄 샙니다(`tREF` 불량). 그래서 땅과 같은 성분인 폴리실리콘 완충관을 먼저 끼웁니다!",
        "how": "수도관 위에 씌워둔 질화막 헬멧(`SiN Cap`) 덕분에 위에서 파내도 수도관은 안 다치고 사이 골짜기만 저절로 뚫립니다(자가정렬 식각 `SAC`). 이 구멍에 **🟣 인(`P`)이 섞인 폴리실리콘(`In-situ Doped Poly/SiP`)을 퍼니스 장비로 빈틈없이 채운 뒤** 절반 높이까지 깎아냅니다.",
    },
    {
        "floor": "08층 (전도성 접착 링)",
        "code": "TiSi₂ / TiN 오믹(Ohmic) 계면층",
        "role_tag": "이종 배관 용접 링",
        "furnace": [],
        "color": "#c084fc",
        "what": "07층 실리콘 관(`SNC1`)과 09층 금속 관(`SNC2`)이 만나는 허리 이음새에 아주 얇게 발라주는 ‘전기 잘 통하는 금속-실리콘 합금 접착층’입니다.",
        "why_here": "성질이 다른 폴리실리콘과 텅스텐 금속을 그냥 맞대 놓으면 경계면에서 전기가 튕겨 나가 저항이 엄청 커집니다. 이 얇은 용접 링이 있어야 전하가 막힘없이 통과합니다.",
        "how": "`SNC1` 윗면의 먼지(자연산화막)를 깨끗이 닦아낸 직후 티타늄(`Ti/TiN`)을 얇게 입히고 열을 가해 실리사이드(`TiSi₂`) 합금 막을 만듭니다.",
    },
    {
        "floor": "09층 (2단 고속 금속관 + 칸막이 벽)",
        "code": "SNC2 & SNC Fence / Spacer SiN",
        "role_tag": "상부 금속관 + 옆집 칸막이",
        "furnace": ["NIT"],
        "color": "#9333ea",
        "what": "08층 이음새 위로 올라가는 **저항 낮은 고속 금속 파이프(`W/Mo`)**와, 앞뒤·옆 파이프끼리 절대 붙지 않게 감싸는 **질화막 칸막이(`Fence SiN`) 및 옆벽 보호관(`Spacer SiN`)**입니다.",
        "why_here": "기둥 전체를 폴리실리콘(`SNC1`)으로만 채우면 전기 마찰(저항)이 너무 커서 읽고 쓰는 속도가 느려집니다. 그래서 위쪽 절반(`SNC2`)은 전기가 쌩쌩 통하는 금속으로 바꾸고, 바로 옆 수도관 공기층(`Air-Gap`)이 터지지 않게 질화막으로 겹겹이 방어합니다.",
        "how": "수도관 사이 긴 골짜기를 **💎 질화막 내력벽(`SNC Fence SiN`)**으로 칸칸이 막아 독립된 구멍으로 나누고, 구멍 옆벽에도 **💎 초박막 질화막(`SNC2 Spacer SiN`)**을 두른 뒤 텅스텐(`W`) 금속을 꽉 채웁니다.",
    },
    {
        "floor": "10층 (벌집 받침판 + 방수 바닥판)",
        "code": "SNLP (랜딩 패드) & LP Iso / ESL SiN",
        "role_tag": "자리 옮김 베이스판",
        "furnace": ["NIT"],
        "color": "#a855f7",
        "what": "09층 `SNC2` 기둥 꼭대기에 얹는 **넓은 육각형 금속 받침판(`SNLP`)**과, 받침판 사이 틈을 메우고 덮는 **질화막 방수 바닥판(`LP Iso & ESL SiN`)**입니다.",
        "why_here": "아래쪽 콘택들은 대각선으로 삐뚤게 올라왔는데, 그 위에 세울 거대한 60층 물탱크(`SN`)들은 **벌집(Honeycomb) 모양**으로 정돈해서 세워야 가장 많이 들어가고 안 쓰러집니다. 그래서 징검다리처럼 위치를 살짝 옆으로 옮겨 넓혀주는 받침판이 필수입니다!",
        "how": "금속판을 깔고 EUV 초정밀 빛으로 벌집 모양 패드들만 남기고 사이 홈을 깊게 파냅니다. 그 패드 사이 빈틈을 **💎 퍼니스/ALD 질화막(`LP Isolation SiN`)**으로 빈틈없이 메우고, 그 위를 **💎 식각정지 방수판(`SN ESL SiN` — 위층 60층 공사 약품이 아래로 못 새게 막는 바닥)**으로 덮습니다.",
    },
    {
        "floor": "11층 (60층 임시 거푸집 + 3단 철골 지지망)",
        "code": "Mold 산화막 & 3단 Supporter SiN",
        "role_tag": "초고층 비계 + 3단 브레이싱",
        "furnace": ["NIT"],
        "color": "#0d9488",
        "what": "60층짜리 물탱크 기둥을 세우기 위해 먼저 허공 높이 쌓아 올리는 **임시 유리 거푸집(`Mold`)**과, 나중에 거푸집을 녹여 없애도 기둥들이 안 쓰러지게 20층·40층·55층 높이에서 붙잡아 줄 **3단 질화막 철골 그물망(`Supporter SiN`)**입니다.",
        "why_here": "허공에 바로 가느다란 60층 기둥을 세울 수는 없습니다! 먼저 두꺼운 시멘트 거푸집 사이에 ‘절대 약품에 안 녹는 철골 슬래브(`Supporter SiN`)’ 3장을 샌드위치처럼 끼워 높이 쌓아 올려야 구멍을 뚫을 수 있습니다.",
        "how": "녹여 없앨 유리막(`Mold Oxide`)과 **💎 안 녹는 퍼니스 질화막(`하/중/상 3단 Supporter SiN` — 웨이퍼가 휘지 않고 기둥을 팽팽히 잡아주도록 응력 Stress를 정밀 조절)**을 번갈아 아파트 높이만큼 쌓은 뒤, 초고난도 수직 드릴(`HARC` 식각, 지름 대비 깊이 60배 이상)로 바늘구멍을 10층 `SNLP`까지 뻥 뚫습니다.",
    },
    {
        "floor": "12층 (60층 물탱크 내벽 금속)",
        "code": "SN (Storage Node · 하부전극 TiN)",
        "role_tag": "물탱크 본체 (1C 내벽)",
        "furnace": [],
        "color": "#10b981",
        "what": "실제로 데이터 **‘1(전하 가득)’과 ‘0(전하 빔)’을 담아두는 초고층 원통/기둥 모양 금속 그릇**입니다.",
        "why_here": "칩이 작아져서 바닥 넓이는 한 뼘밖에 안 되는데 담아야 할 물의 양(용량 `Cs`)은 그대로여야 컴퓨터가 0과 1을 헷갈리지 않습니다. 바닥이 좁으니 위로 60층짜리 길쭉한 물통을 세워 옆면 넓이를 확보하는 것입니다!",
        "how": "11층에서 뚫어놓은 깊은 바늘구멍 안쪽 벽에 원자 한 겹씩 코팅하는 `ALD` 장비로 얇고 튼튼한 금속(`TiN`)을 칠한 뒤, 불산(`HF`) 약품으로 바깥 유리 거푸집(`Mold`)만 싹 녹여냅니다(Wet Dip-out). 이때 **11층 3단 `Supporter SiN` 그물망이 기둥 허리를 꽉 잡고 있어서** 60층 기둥들이 쓰러지지 않고 우뚝 서 있게 됩니다!",
    },
    {
        "floor": "13층 (초박막 특수 방수 고무막)",
        "code": "Diel (ZAZ 고유전막)",
        "role_tag": "물탱크 절연 방수막",
        "furnace": [],
        "color": "#06b6d4",
        "what": "우뚝 선 12층 물탱크(`SN`) 기둥들의 겉면을 빈틈없이 감싸는 ‘나노 두께 3중 특수 절연 방수막(`ZrO₂ / Al₂O₃ / ZrO₂`)’입니다.",
        "why_here": "배터리(커패시터)가 전기를 담으려면 **‘안쪽 금속(`SN`) – 전기가 안 통하는 얇은 막(`Diel`) – 바깥 금속(`PL`)’** 샌드위치 구조여야 합니다. 이 막이 얇고 성능(유전율)이 좋을수록 전기가 새지 않으면서 훨씬 많은 전하를 끌어당겨 저장합니다.",
        "how": "`ALD` 장비로 기둥 사이 깊은 골짜기 표면까지 지르코니아-알루미나-지르코니아 3겹을 원자 단위로 균일하게 코팅합니다.",
    },
    {
        "floor": "14층 (수억 개 물탱크를 덮는 공통 지붕)",
        "code": "PL (Plate · 상부 공통전극 TiN + SiGe/Poly)",
        "role_tag": "물탱크 통합 지붕 전극",
        "furnace": ["POLY"],
        "color": "#059669",
        "what": "13층 방수막 바깥의 기둥 사이사이 좁은 빈틈을 전부 꽉 채우고 위를 한 장으로 덮어버리는 ‘거대한 공통 지붕 전극’입니다.",
        "why_here": "안쪽 물탱크(`SN`)는 집마다 따로따로 0과 1을 담아야 하지만, 반대편 바깥 전극(`PL`)은 모든 집을 하나로 묶어 기준 전압(절반 수압 `VDD/2`)을 걸어주면 방수막(`ZAZ`)이 받는 압력 부담이 딱 절반으로 줄어 10년 넘게 안 터지고 버팁니다!",
        "how": "얇은 `TiN` 금속을 먼저 바른 뒤, 60층 기둥 사이의 좁고 깊은 틈새 전체를 **🟣 퍼니스 장비(`LP-CVD`)로 실리콘게르마늄(`SiGe` / 도핑 `Poly`)을 빈틈(Void) 하나 없이 꽉 채워** 단단한 통짜 블록으로 마감합니다.",
    },
    {
        "floor": "15층 (옥상 연결 수직 전선)",
        "code": "MLC / M0C (금속 라인 콘택)",
        "role_tag": "지붕 ↔ 옥상 수직 케이블",
        "furnace": [],
        "color": "#64748b",
        "what": "14층 지붕(`PL`)과 아래층 주변 제어실(`Peri` 회로)에서 옥상 도로(`M0`)로 전기를 끌어 올리는 ‘굵은 수직 금속 기둥’입니다.",
        "why_here": "물탱크 공사가 다 끝났으니, 이제 외부에서 들어오는 전원과 명령 신호를 아래층 제어실과 지붕 전극에 연결해 줄 수직 엘리베이터 전선이 필요합니다.",
        "how": "두꺼운 절연막을 덮고 위에서 수직 구멍을 깊게 뚫은 뒤 저항이 낮은 텅스텐(`W`) 금속으로 꽉 채우고 윗면을 평평하게 갑니다.",
    },
    {
        "floor": "16층 (옥상 1차 단지 내 도로)",
        "code": "M0 (하부 텅스텐 로컬 배선)",
        "role_tag": "단지 내 2차선 도로",
        "furnace": [],
        "color": "#94a3b8",
        "what": "15층 수직 전선(`MLC`)들을 가로로 이어 가까운 주변 회로끼리 신호를 주고받게 하는 ‘첫 번째 옥상 금속 배선층’입니다.",
        "why_here": "바로 위 고속도로(`M1/M2`)로 올리기 전에, 좁은 구역 안의 세밀한 신호선들을 먼저 깔끔하게 정리해 묶어주는 로컬 도로가 있어야 배선이 꼬이지 않습니다.",
        "how": "가공이 정교하고 열에 강한 텅스텐(`W`)으로 세밀한 배선 길을 깔고 평탄화합니다.",
    },
    {
        "floor": "17층 (초고속 구리 송전망 & HBM 아파트 적층)",
        "code": "MLM (M1 · M2 구리 배선) & HBM (TSV · MR-MUF)",
        "role_tag": "고속도로 본선 + 칩 아파트",
        "furnace": ["NIT"],
        "color": "#ea580c",
        "what": "전기 저항이 가장 낮은 **구리(`Cu`)로 깐 왕복 8차선 고속도로(`M1·M2`)**이며, HBM의 경우 이렇게 완성된 칩 8~16장을 아파트처럼 쌓아 **수직 구리 엘리베이터(`TSV`)**로 관통시킨 최종 완성 단계입니다.",
        "why_here": "칩 바깥(CPU·엔비디아 GPU)에서 들어오는 막대한 전력과 초고속 데이터가 병목이나 전압 손실 없이 칩 구석구석까지 한 번에 퍼져야 하기 때문입니다.",
        "how": "구리 도금(`ECP`)으로 굵은 배선을 깔고 맨 위를 **💎 습기·충격 보호용 질화막(`Passivation SiN`)**으로 코팅하면 단층 DRAM 완성! HBM은 이 웨이퍼를 종이보다 얇게 갈아 8~16장 쌓고, 틈새에 SK하이닉스 비장의 무기인 **방열 액상 보호재(`MR-MUF`)**를 부어 굳혀 출하합니다.",
    },
]


def render_layer_by_layer_story_html(only_furnace: bool = False, keyword: str = "") -> str:
    """Render all 17 DRAM layers from bottom (01층) to top (17층) with unbundled progressive diagrams side-by-side."""
    kw = keyword.strip().lower()
    indexed_items = [
        (idx, it)
        for idx, it in enumerate(LAYER_BY_LAYER_STORY, start=1)
        if (not only_furnace or bool(it["furnace"]))
        and (
            not kw
            or kw in it["floor"].lower()
            or kw in it["code"].lower()
            or kw in it["role_tag"].lower()
            or kw in it["what"].lower()
            or kw in it["why_here"].lower()
            or kw in it["how"].lower()
        )
    ]
    if not indexed_items:
        return '<div class="glass-card" style="padding:20px; font-size:0.95rem; color:#57534e;">검색 조건에 맞는 층이 없습니다.</div>'

    rows = []
    for idx, it in indexed_items:
        badges = "".join(
            (
                '<span style="font-size:0.80rem; font-weight:800; color:#0e7490; background:rgba(6,182,212,0.15); border:1px solid rgba(6,182,212,0.45); padding:2px 9px; border-radius:999px; margin-left:6px;">💎 NIT 투입</span>'
                if b == "NIT"
                else '<span style="font-size:0.80rem; font-weight:800; color:#be185d; background:rgba(236,72,153,0.13); border:1px solid rgba(236,72,153,0.45); padding:2px 9px; border-radius:999px; margin-left:6px;">🟣 POLY 투입</span>'
            )
            for b in it["furnace"]
        )
        floor_img = render_floor_diagram_img_html(idx)
        rows.append(
            f'<div style="background:#ffffff; border:1px solid rgba(28,25,23,0.10); border-left:5px solid {it["color"]}; border-radius:13px; padding:18px 20px; margin-bottom:14px; box-shadow:0 2px 10px rgba(28,25,23,0.03);">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">'
            f'<div>'
            f'<span style="font-size:0.86rem; font-weight:800; color:#ffffff; background:{it["color"]}; padding:3px 11px; border-radius:7px; margin-right:9px;">{it["floor"]}</span>'
            f'<span style="font-size:1.15rem; font-weight:800; color:#1c1917;">{it["code"]}</span>'
            f'{badges}'
            f'</div>'
            f'<span style="font-size:0.86rem; font-weight:700; color:#44403c; background:rgba(28,25,23,0.06); padding:3px 11px; border-radius:7px;">비유: {it["role_tag"]}</span>'
            f'</div>'
            f'<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(390px, 1fr)); gap:18px; align-items:center;">'
            f'<div>'
            f'{floor_img}'
            f'<div style="font-size:0.83rem; color:#57534e; margin-top:6px; text-align:center;">📐 {it["floor"]} 단독 적층 단면도 · 이전 층은 흐리게, <b>이번 층만 밝게</b> 표시 (우클릭 확대/저장)</div>'
            f'</div>'
            f'<div style="display:flex; flex-direction:column; gap:10px; font-size:0.96rem; line-height:1.65;">'
            f'<div style="background:rgba(245,158,11,0.08); border:1px solid rgba(245,158,11,0.26); border-radius:9px; padding:11px 14px;">'
            f'<b style="color:#92400e; font-size:0.99rem;">🧱 이 층은 뭔가요?</b><br/><span style="color:#1c1917;">{_clean_html_md(it["what"])}</span></div>'
            f'<div style="background:rgba(37,99,235,0.05); border:1px solid rgba(37,99,235,0.18); border-radius:9px; padding:11px 14px;">'
            f'<b style="color:#1e40af; font-size:0.99rem;">❓ 왜 바로 이 순서에 쌓나요?</b><br/><span style="color:#1c1917;">{_clean_html_md(it["why_here"])}</span></div>'
            f'<div style="background:rgba(14,116,144,0.06); border:1px solid rgba(14,116,144,0.20); border-radius:9px; padding:11px 14px;">'
            f'<b style="color:#0e7490; font-size:0.99rem;">🛠️ 어떻게 만드나요? (쉬운 풀이)</b><br/><span style="color:#1c1917;">{_clean_html_md(it["how"])}</span></div>'
            f'</div>'
            f'</div>'
            f'</div>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:14px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">
        <div style="font-size:1.18rem; font-weight:800; color:#1c1917;">🪜 지하 01층(기판)부터 지상 17층(옥상 배선)까지 — 한 층 한 층 그림으로 쌓아 올리는 DRAM 건축 일지</div>
        <span style="font-size:0.86rem; font-weight:700; color:#57534e;">3D 뷰어의 17개 레이어와 1:1 동일 순서 · 층마다 전용 단면도 탑재</span>
      </div>
      <div style="font-size:0.94rem; color:#44403c; margin-bottom:14px;">
        여러 층을 묶어 놓았던 그림들을 <b>01층부터 17층까지 17장의 개별 적층 단면도로 완전히 분리</b>해 설명 바로 옆에 붙였습니다. 위에서 아래로 내리면서 웨이퍼가 한 층씩 높아지는 과정을 그대로 따라가 보세요!
      </div>
      {"".join(rows)}
    </div>
    """)


def render_process_pipeline_strip_html() -> str:
    pills = []
    for i, s in enumerate(DRAM_PROCESS_STEPS):
        arrow = '<span style="color:#a8a29e; font-size:1.15rem; font-weight:800;">→</span>' if i < len(DRAM_PROCESS_STEPS) - 1 else ""
        pills.append(
            f'<div style="flex:1 1 135px; background:#ffffff; border:1px solid {s["color"]}38; border-top:3.5px solid {s["color"]}; border-radius:10px; padding:10px 12px; min-width:130px; text-align:center;">'
            f'<div style="font-size:0.78rem; font-weight:800; color:{s["color"]}; letter-spacing:0.05em;">STEP {s["step_no"]} · {s["phase"]}</div>'
            f'<div style="font-size:0.98rem; font-weight:800; color:#1c1917; margin-top:3px;">{s["code"]}</div>'
            f'</div>{arrow}'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:16px 20px; margin:10px 0 16px 0; overflow-x:auto;">
      <div style="font-size:0.92rem; font-weight:800; color:#44403c; margin-bottom:10px;">🔄 DRAM 웨이퍼 제조 전체 흐름 (기초·밸브 → 배관·콘택 → 물탱크 → 옥상 송전망 → 아파트 적층)</div>
      <div style="display:flex; align-items:center; justify-content:space-between; gap:8px; flex-wrap:nowrap; width:100%;">
        {"".join(pills)}
      </div>
    </div>
    """)


def render_process_step_cards_html(steps: list[dict]) -> str:
    if not steps:
        return '<div class="glass-card" style="padding:20px; font-size:0.95rem; color:#57534e;">검색 조건에 맞는 공정 단계가 없습니다.</div>'

    cards = []
    for s in steps:
        li_html = "".join(
            f'<li style="margin-bottom:6px;">{sub}</li>' for sub in s["sub_steps"]
        )
        f_roles = s.get("furnace_roles") or []
        f_pills = "".join(
            (
                '<span style="font-size:0.80rem; font-weight:800; color:#0e7490; background:rgba(6,182,212,0.14); border:1px solid rgba(6,182,212,0.42); padding:2px 9px; border-radius:999px; margin-left:6px;">💎 NIT</span>'
                if r == "NIT"
                else '<span style="font-size:0.80rem; font-weight:800; color:#be185d; background:rgba(236,72,153,0.12); border:1px solid rgba(236,72,153,0.42); padding:2px 9px; border-radius:999px; margin-left:6px;">🟣 POLY</span>'
            )
            for r in f_roles
        )
        f_note_html = (
            f'<div style="font-size:0.94rem; color:#0f172a; margin-bottom:11px; padding:10px 13px; '
            f'background:linear-gradient(90deg, rgba(6,182,212,0.10), rgba(236,72,153,0.10)); '
            f'border:1px solid rgba(8,145,178,0.34); border-radius:9px; line-height:1.6;">'
            f'🔥 <b style="color:#0e7490;">Furnace NIT/POLY 담당 포인트:</b> {s["furnace_note"]}</div>'
            if s.get("furnace_note")
            else ""
        )
        cards.append(
            f'<div class="glass-card" style="padding:20px 22px; border-left:5px solid {s["color"]}; margin-bottom:14px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">'
            f'<div>'
            f'<span style="font-size:0.82rem; font-weight:800; color:{s["color"]}; background:{s["color"]}14; padding:3px 10px; border-radius:999px; margin-right:8px;">STEP {s["step_no"]} · {s["phase"]}</span>'
            f'<span style="font-size:1.15rem; font-weight:800; color:#1c1917;">{s["code"]} — {s["title"]}</span>'
            f'{f_pills}'
            f'</div>'
            f'<span style="font-size:0.84rem; font-weight:700; color:#44403c; background:rgba(28,25,23,0.06); padding:3px 11px; border-radius:6px;">{s["materials"]}</span>'
            f'</div>'
            f'{f_note_html}'
            f'<div style="font-size:0.95rem; color:#78350f; margin-bottom:8px; padding:10px 13px; background:rgba(245,158,11,0.10); border:1px solid rgba(245,158,11,0.28); border-radius:9px; line-height:1.6;">🔧 <b>기계·생활 비유:</b> {s["analogy"]}</div>'
            f'<div style="font-size:0.95rem; color:#1c1917; margin-bottom:12px; padding:10px 13px; background:rgba(28,25,23,0.04); border-radius:9px; line-height:1.6;">💡 <b>왜 중요한가요?:</b> {s["why_it_matters"]}</div>'
            f'<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(380px, 1fr)); gap:18px; align-items:start;">'
            f'<div>'
            f'{render_step_diagram_img_html(s["step_no"])}'
            f'<div style="font-size:0.83rem; color:#57534e; margin-top:6px; text-align:center;">📐 STEP {s["step_no"]} 구조 단면도 · 컬러 하이라이트 (우클릭으로 확대/저장 가능)</div>'
            f'</div>'
            f'<div style="display:flex; flex-direction:column; gap:10px;">'
            f'<div>'
            f'<div style="font-size:0.88rem; font-weight:800; color:#44403c; margin-bottom:6px;">세부 작업 순서 (쉬운 풀이)</div>'
            f'<ol style="margin:0 0 0 20px; padding:0; font-size:0.95rem; color:#1c1917; line-height:1.65;">{li_html}</ol>'
            f'</div>'
            f'<div style="background:rgba(29,78,216,0.05); border:1px solid rgba(29,78,216,0.16); border-radius:9px; padding:10px 13px; font-size:0.93rem; line-height:1.58;">'
            f'<b style="color:#1e40af;">📏 핵심 관리 목표 (KPI)</b><br/><span style="color:#1c1917;">{s["key_metrics"]}</span>'
            f'</div>'
            f'<div style="background:rgba(185,28,28,0.05); border:1px solid rgba(185,28,28,0.16); border-radius:9px; padding:10px 13px; font-size:0.93rem; line-height:1.58;">'
            f'<b style="color:#b91c1c;">⚠️ 자주 나는 불량</b><br/><span style="color:#1c1917;">{s["defects"]}</span>'
            f'</div>'
            f'</div>'
            f'</div>'
            f'</div>'
        )
    return _compact("".join(cards))


def render_nit_deep_dive_html() -> str:
    """Render an 8-stage deep-dive master table of SK Hynix DRAM NIT (SiN / SiCN / SiBN) processes."""
    nit_stages = [
        (
            "1. ISO · SPT",
            "Pad SiN · SPT Spacer SiN · ISO Wall Liner SiN",
            "LP-CVD / Batch ALD SiN",
            "기초 지반 연마 스토퍼(Pad) + 미세 선폭 분할 자(SPT) + 콘크리트 열팽창 완충 시트(ISO Liner)",
            "두께 균일도(U%) · 압축/인장 응력(Active 스트레스→tREF 열화 방지) · CMP 선택비",
        ),
        (
            "2. BG (WL)",
            "BG Flush Capping SiN",
            "LP-CVD / Batch ALD SiN",
            "지하 매립 밸브(BG) 맨 위를 도로면과 똑같은 높이로 덮어 밀봉하는 맨홀 강철 뚜껑",
            "좁은 트렌치 Seam/Void-Free 100% Gap-fill · 후속 BLC/SNC 식각 시 게이트 노출(Short) 방지",
        ),
        (
            "3. BLC",
            "BLC Sidewall Liner / Spacer SiN",
            "초박막 Batch ALD / LP-CVD SiN",
            "중앙 엘보 파이프(BLC) 외벽에 감는 절연 테이프 — 바로 옆 SNC1과의 누전·접촉 차단",
            "Step Coverage(>95%) · 초박막 핀홀(Pinhole) 제로 · 유효 홀 직경(CD) 축소 최소화",
        ),
        (
            "4. GBL (BL)",
            "GBL SAC Cap SiN + NAN(내·외벽) & Air-Gap Sealing SiN",
            "LP-CVD SiN + Low-k SiBN/SiCN",
            "수도관 위 두꺼운 방탄 헬멧(SAC Cap) + 옆면 이중 진공 단열벽(Nitride-Air-Nitride)과 상단 밀봉 뚜껑",
            "건식 SAC 고선택비 · Air-Gap 상단 Pinch-off Sealing(내부 침투 방지) · 저유전율(k↓ → C_BL↓)",
        ),
        (
            "5. SNC1~SNC2",
            "SNC Fence SiN (콘택 분리 칸막이)",
            "LP-CVD / ALD Gap-fill SiN",
            "GBL 사이 긴 복도를 원룸 칸칸이 막아 앞뒤 셀 콘택(SNC1/2)이 섞이지 않게 쪼개는 내력벽",
            "고종횡비 골짜기 Void-Free 충진 · HF 세정 시 Seam 벌어짐(WER 폭증→인접 SNC Bridge) 억제",
        ),
        (
            "6. SNC2",
            "SNC2 Sidewall Spacer & Air-Gap Reinforce SiN",
            "저온 Batch ALD SiN / SiBCN",
            "상부 금속관(SNC2 W/Mo) 옆벽 보호관 — 금속 증착 가스(WF₆ 등)가 옆 BL Air-Gap으로 새는 것을 봉쇄",
            "저온 증착(하부 도핑 확산 억제) · 완벽한 단차피복성 · 기생용량(C_BL-SNC) 최소화",
        ),
        (
            "7. SNLP (LP)",
            "LP Isolation Gap-fill SiN & SN HARC ESL SiN",
            "LP-CVD / ALD SiN (치밀막)",
            "벌집 받침판(SNLP)과 상부 SNC2 사이 틈을 메운 에폭시 줄눈 + 60층 공사 약품을 막는 방수 바닥판(ESL)",
            "미세 역테이퍼 홈 Seam-Free 매립 · 60:1 건식 HARC 스토퍼 내성 · 불산(HF) Dip-out 침투 제로",
        ),
        (
            "8. CAP · MLM",
            "3-Tier Supporter SiN (하/중/상) + BEOL SiCN/Passivation",
            "LP-CVD Stress-Tuned SiN / PE-SiCN",
            "60층 물탱크(SN) 도미노 붕괴를 막는 3단 철골 슬래브 + 옥상 구리 배선 방청·방수 코팅",
            "극저 WER(산화막 거푸집 녹일 때 절대 안 녹음) · 인장/압축 Film Stress 정밀 튜닝(Leaning·휨 방지)",
        ),
    ]
    rows = [
        f'<tr style="border-bottom:1px solid rgba(28,25,23,0.08); vertical-align:top;">'
        f'<td style="padding:10px 11px; font-weight:800; color:#0e7490; white-space:nowrap;">{mod}</td>'
        f'<td style="padding:10px 11px; font-weight:700; color:#1c1917;">{film}<div style="font-size:0.82rem; color:#0891b2; font-weight:600; margin-top:2px;">{dep}</div></td>'
        f'<td style="padding:10px 11px; color:#1c1917; line-height:1.58;">{role}</td>'
        f'<td style="padding:10px 11px; color:#1e40af; font-weight:600; line-height:1.58;">{kpi}</td>'
        f'</tr>'
        for mod, film, dep, role, kpi in nit_stages
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:16px 0; overflow-x:auto; border-left:5px solid #06b6d4; background:linear-gradient(180deg, rgba(6,182,212,0.05), #faf9f6);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">
        <div style="font-weight:800; font-size:1.14rem; color:#1c1917;">💎 SK하이닉스 DRAM 전 공정 NIT (SiN · SiCN · SiBN) 8단계 심층 해부표</div>
        <span style="font-size:0.82rem; font-weight:800; color:#0e7490; background:rgba(6,182,212,0.14); border:1px solid rgba(6,182,212,0.4); padding:3px 10px; border-radius:999px;">NIT Furnace / Batch ALD 엔지니어 실무 요약</span>
      </div>
      <div style="font-size:0.93rem; color:#44403c; margin-bottom:12px;">
        단순 절연막이 아니라 <b>식각 방패(SAC/ESL) · 셀 칸막이(SNC Fence) · 공기층 밀봉(NAN Sealing) · 60층 구조 버팀목(Supporter)</b>까지 DRAM 수율을 좌우하는 핵심 NIT 공정입니다.
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.15); color:#44403c; font-size:0.84rem;">
            <th style="padding:9px 11px; text-align:left;">모듈</th>
            <th style="padding:9px 11px; text-align:left;">투입 NIT 막질 · 증착 방식</th>
            <th style="padding:9px 11px; text-align:left;">왜 들어가나요? (기계·구조 비유)</th>
            <th style="padding:9px 11px; text-align:left;">NIT 엔지니어 핵심 관리 스펙 (KPI &amp; 불량 방어)</th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
    """)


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
        f'<td style="padding:9px 11px; font-weight:800; color:#0e7490; white-space:nowrap;">{hx}</td>'
        f'<td style="padding:9px 11px; color:#57534e; white-space:nowrap;">{other}</td>'
        f'<td style="padding:9px 11px; color:#1c1917;">{desc}</td>'
        f'</tr>'
        for hx, other, desc in pairs
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:16px 0; overflow-x:auto; border-left:5px solid #0891b2;">
      <div style="font-weight:800; font-size:1.12rem; color:#1c1917; margin-bottom:5px;">🏢 SK하이닉스 Fab 표준 용어 ↔ 타사/교과서 용어 대조표</div>
      <div style="font-size:0.91rem; color:#57534e; margin-bottom:11px;">이천·청주 Fab 현장 공식 모듈명 기준 (타사·학회 발표 자료 볼 때도 바로 매칭 가능)</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.14); color:#57534e; font-size:0.84rem;">
            <th style="padding:8px 11px; text-align:left;">SK하이닉스 공식 용어</th>
            <th style="padding:8px 11px; text-align:left;">타사(삼성 등) / 교과서</th>
            <th style="padding:8px 11px; text-align:left;">쉬운 설명</th>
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
        f'<div style="background:#ffffff; border:1px solid {col}2e; border-top:3.5px solid {col}; border-radius:12px; padding:14px 16px;">'
        f'<div style="font-size:0.82rem; font-weight:800; color:{col}; letter-spacing:0.04em;">{era}</div>'
        f'<div style="font-size:1.05rem; font-weight:800; color:#1c1917; margin:4px 0 6px 0;">{title}</div>'
        f'<div style="font-size:0.92rem; color:#44403c; line-height:1.6;">{desc}</div>'
        f'</div>'
        for era, col, title, desc in cards_data
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:16px 0;">
      <div style="font-weight:800; font-size:1.12rem; color:#1c1917; margin-bottom:12px;">🚀 차세대 DRAM · HBM 공정 로드맵 (쉽게 이해하기)</div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:12px;">
        {"".join(cards)}
      </div>
    </div>
    """)


def render_defect_matrix_html() -> str:
    rows = []
    for d in DRAM_DEFECT_MATRIX:
        rows.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:10px 11px; font-weight:800; color:#1c1917; white-space:nowrap;">{d["defect"]}</td>'
            f'<td style="padding:10px 9px; text-align:center;"><span style="font-size:0.82rem; font-weight:700; color:#1e40af; background:rgba(30,64,175,0.08); padding:3px 9px; border-radius:6px; white-space:nowrap;">{d["stage"]}</span></td>'
            f'<td style="padding:10px 11px; color:#1c1917; line-height:1.58;">{d["cause"]}</td>'
            f'<td style="padding:10px 11px; color:#15803d; font-weight:600; line-height:1.58;">{d["fix"]}</td>'
            f'<td style="padding:10px 9px; color:#b91c1c; font-weight:700; white-space:nowrap;">{d["impact"]}</td>'
            f'</tr>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:16px 0; overflow-x:auto;">
      <div style="font-weight:800; font-size:1.12rem; color:#1c1917; margin-bottom:11px;">⚠️ DRAM 수율 킬러 불량 · 대책 요약표 (쉬운 원인 설명)</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.14); color:#57534e; font-size:0.84rem;">
            <th style="padding:9px 11px; text-align:left;">불량명</th>
            <th style="padding:9px 9px; text-align:center;">발생 단계</th>
            <th style="padding:9px 11px; text-align:left;">왜 생기나요? (물리적 원인)</th>
            <th style="padding:9px 11px; text-align:left;">어떻게 고치나요? (대책)</th>
            <th style="padding:9px 9px; text-align:left;">영향</th>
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
        return '<div class="glass-card" style="padding:18px; font-size:0.94rem; color:#57534e;">일치하는 용어가 없습니다.</div>'

    cards = [
        f'<div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:11px; padding:13px 15px;">'
        f'<div style="font-size:1.02rem; font-weight:800; color:#1c1917;">{g["term"]}</div>'
        f'<div style="font-size:0.83rem; font-weight:700; color:#1d4ed8; margin:2px 0 5px 0;">{g["full"]}</div>'
        f'<div style="font-size:0.91rem; color:#44403c; line-height:1.58;">{g["desc"]}</div>'
        f'</div>'
        for g in items
    ]
    return _compact(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(290px, 1fr)); gap:11px; margin-top:10px;">
      {"".join(cards)}
    </div>
    """)
