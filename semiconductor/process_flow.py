"""Structured SK Hynix DRAM Process Flow Guide (Front -> Middle -> End 8-Step & Non-Major Friendly)."""

from __future__ import annotations

import importlib

import semiconductor.flow_diagrams as _flow_diag_mod
if getattr(_flow_diag_mod, "DIAGRAM_REV", "") != "d7_skhynix_newsroom_8step_m0":
    importlib.reload(_flow_diag_mod)
from semiconductor.flow_diagrams import (
    render_6f2_tile_explainer_img_html,
    render_full_dram_cutaway_html,
    render_newsroom_8step_overview_html,
    render_step_diagram_img_html,
)

import semiconductor.floor_cutaways as _floor_cut_mod
if getattr(_floor_cut_mod, "FLOOR_DIAG_REV", "") != "f4_skhynix_peri_hkmg_5dept":
    importlib.reload(_floor_cut_mod)
from semiconductor.floor_cutaways import render_floor_diagram_img_html

import semiconductor.process_easy as _notes_mod
if getattr(_notes_mod, "EASY_REV", "") != "e2_public_notes":
    importlib.reload(_notes_mod)
from semiconductor.process_easy import render_floor_note_html, render_step_note_html

FLOW_REV = "s16_original_plus_public_notes"

# SK Hynix Official 3-Phase (Front / Middle / End) 8-Step Process Flow + Step 9 HBM PKG
DRAM_PROCESS_STEPS: list[dict] = [
    {
        "step_no": 1,
        "phase": "Front",
        "code": "ISO",
        "title": "Isolation · 실리콘(Si) 식각 및 셀 액티브(Active) 영역 생성",
        "color": "#1d4ed8",
        "analogy": "아파트 기초공사에서 옆 세대와 물·전기가 섞이지 않게 실리콘 땅을 파서 방수 격벽(ISO)을 치고, 각 집마다 밸브 몸통이 될 알약 모양의 셀 액티브(Active) 섬을 대각선(6F²)으로 촘촘하게 만드는 첫 단계입니다.",
        "sub_steps": [
            "[Diffusion · Thinfilm] 실리콘 표면에 Pad 산화막 및 고선택비 하드마스크(Hard-mask: Pad SiN 등) 균일 증착",
            "[Photo · Diffusion] 트랙 PR 코팅 · EUV/ArF-i 노광(Overlay·CD 관리) + 퍼니스 SPT SiN 스페이서로 대각선 알약 액티브 정의",
            "[Etch] Front Etch 1단계 — 웨이퍼 실리콘(Si)을 이방성 식각해 셀·페리 분리 도랑(Profile) 형성",
            "[Diffusion · Thinfilm] 도랑 내벽에 열응력 완충용 KE 퍼니스 SiN Liner 코팅 후 절연 산화막(SOD/HDP SiO₂) 무보이드 Gap-fill",
            "[C&C · Diffusion] 슬러리+패드 ISO CMP 평탄화(MICO 제어) 및 세정 → 이온주입(IMP: Well & S/D) 후 어닐링(Anneal) 결정 회복",
        ],
        "materials": "단결정 실리콘(Si) · Hard-mask/Liner SiN · 절연 산화막(SiO₂)",
        "key_metrics": "액티브 CD 산포 · 식각 단면 형태(Profile) · Not Open / Bridge 마진 · ISO Void=0",
        "defects": "액티브 패턴이 끊기거나 옆 섬과 붙음(Bridge), 도랑 내부 빈틈(Void) 누설, CMP 과연마(Dishing)",
        "why_it_matters": "식각은 한 번 잘못 깎아내면 같은 물질로 다시 메울 수 없는 비가역 공정입니다. 대각선 알약 액티브 1개를 두 셀이 공유하는 6F² 집적도의 출발점입니다.",
        "furnace_roles": ["NIT"],
        "furnace_note": "① Pad/Hard-mask SiN(식각 마스크 & CMP 스토퍼) + ② SPT 멀티패터닝 스페이서 SiN + ③ ISO 내벽 LP-CVD SiN Liner(열산화 부피팽창 응력 차단·누설 방지) 3종 NIT가 투입됩니다.",
    },
    {
        "step_no": 2,
        "phase": "Front",
        "code": "BG",
        "title": "Buried Gate · 워드라인(Word Line) & 전자 이동 채널 구현",
        "color": "#b45309",
        "analogy": "읽기와 쓰기를 담당하는 스위치 레버(워드라인)를 땅 위에 두면 위쪽 비트라인과 부딪치고 간섭이 심합니다. 그래서 아예 액티브 실리콘 땅속에 깊숙이 파묻어(Buried) U자형 전자 이동 채널을 구현합니다.",
        "sub_steps": [
            "[Photo · Etch] 셀 액티브와 ISO를 가로질러 일정한 깊이(LSR 반사 깊이 계측 활용)로 워드라인 트렌치 식각",
            "[C&C · Diffusion] 세정으로 식각 잔여물 제거 후 고온 산화(Oxidation)로 내벽에 초균일 Gate Oxide 성장",
            "[Thinfilm · Etch] PVD/CVD로 하부 고속 전도 금속(TiN + W, 차세대 Mo) 매립 후 절반 높이로 정밀 에치백",
            "[Diffusion] KE 수직 퍼니스(LP-CVD)로 상부에 누설 완화용 Low-GIDL Poly-Si를 채워 이중 일함수(Dual-WF) 구현",
            "[Diffusion · C&C] 최상단을 Flush SiN Cap(KE 퍼니스)으로 무보이드 매립한 뒤 액티브 표면과 일치하도록 CMP 평탄화",
        ],
        "materials": "Gate Oxide · TiN + W(Mo) · 🟣 Low-GIDL Poly · 💎 Flush SiN Cap",
        "key_metrics": "워드라인 저항(R_WL) ↓ · U자 전자 이동 채널 길이 산포 · GIDL 누설 최소화",
        "defects": "GIDL(게이트 모서리 누수로 tREF 저하), Row Hammer(인접 워드라인 반복 구동 간섭), 금속 Seam",
        "why_it_matters": "워드라인을 땅속에 완전 매립해 지상 평탄도를 확보하고, 후속 비트라인(GBL)과의 기생용량을 획기적으로 낮춥니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "🟣 상부 Low-GIDL Work-Function Poly-Si(전계 집중 완화)와 💎 최상단 Flush SiN Cap(좁은 트렌치 Seam-Free 매립 & 후속 콘택 식각 쇼트 방어)을 담당합니다.",
    },
    {
        "step_no": 3,
        "phase": "Front",
        "code": "BLC",
        "title": "Bit Line Contact · 셀 액티브와 비트라인(Bit Line)의 연결점",
        "color": "#e11d48",
        "analogy": "이천 DRAM Front Etch의 3번째(마지막) 공정입니다! 땅속 액티브 중앙(공동 현관)에서 바로 위층에 지나갈 비트라인 수도관까지 수직으로 이어주는 직결 연결점(엘보 파이프)을 먼저 꽂아 둡니다.",
        "sub_steps": [
            "[Photo · Etch] OPC 보정 마스크 노광(Overlay 엄격 관리) 및 하드마스크 식각으로 셀 액티브 중앙 S/D 위 BLC 홀 개구(Not Open/Bridge 제어)",
            "[Diffusion · Etch] 홀 측벽에 초박막 절연 테이프(💎 BLC Sidewall SiN Liner) 증착 후 바닥면만 이방성 개구",
            "[C&C · Diffusion] 사전 세정(자연산화막 제거) 직후 KE 퍼니스로 저손상 도핑 폴리실리콘(🟣 Poly/SiP) 및 상부 금속 채움",
            "[C&C] 상단 단차를 CMP/에치백으로 평평하게 다듬어 다음 Middle 구간 GBL과 직결될 연결점 완성",
        ],
        "materials": "🟣 Doped Poly-Si(SiP) · 💎 BLC 측벽 SiN Liner · 오믹 금속/W",
        "key_metrics": "홀 CD 허용치(Not Open ↔ Bridge 마진) · 접촉 저항(R_c) 최소화 · 옆 SNC1 절연 내성",
        "defects": "홀이 작아 바닥이 막히는 Not Open, 홀이 커서 옆 패턴과 붙는 Bridge, 오정렬로 인한 BG/SNC 단락",
        "why_it_matters": "액티브 알약 섬 1개의 중앙 BLC 연결점 1개를 양쪽 두 셀이 공유함으로써 콘택 개수를 절반으로 줄입니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "🟣 저손상 접합용 In-situ Doped Poly/SiP 플러그 + 💎 바로 옆 SNC1과의 단락(Bridge)을 원천 차단하는 초박막 BLC 측벽 SiN Liner가 투입됩니다.",
    },
    {
        "step_no": 4,
        "phase": "Middle",
        "code": "GBL",
        "title": "Peri Gate + Cell Bit Line · 셀 비트라인과 페리 게이트 동시 형성",
        "color": "#dc2626",
        "analogy": "이천 DRAM Middle Etch의 첫 단계입니다! SK하이닉스 공식 용어 그대로 셀 영역에는 데이터 수도관(Cell Bit Line)을 깔고, 동시에 셀 작동을 관장하는 주변부 페리(Peri) 영역에는 스위치 게이트(Peri Gate)를 한 번에 조각합니다.",
        "sub_steps": [
            "[Thinfilm · Diffusion] 셀(BLC 위)과 페리(HKMG High-k HfO₂·일함수 금속·🟣 Poly 위)에 저저항 금속(W, 차세대 Mo/Ru) + 두꺼운 💎 SAC SiN Cap 도화지 적층",
            "[Photo · Etch] 셀 영역은 워드라인과 직교하는 미세 비트라인으로, 페리 영역은 고속 HKMG 페리 게이트로 동시 식각(GBL 통합!)",
            "[Diffusion · C&C] 셀 비트라인 양옆에 N-O-N 다중 스페이서를 입힌 뒤 중간 산화막만 습식 제거해 빈 공기층(NAN Air-Gap) 형성(페리 게이트엔 SiN Spacer 및 S/D IMP·어닐)",
            "[Diffusion] 공기 터널 상단을 💎 Air-Gap Sealing SiN으로 Pinch-off 밀봉해 후속 약품·금속 가스 침투 봉쇄",
        ],
        "materials": "W(차세대 Mo/Ru) · 페리 Gate Poly · 💎 SAC SiN Cap · 💎 NAN(SiN-Air-SiN) & Sealing SiN",
        "key_metrics": "비트라인 기생용량(C_BL) ↓ · 배선 저항(R_BL) ↓ · 페리 게이트 CD 산포 · Air-Gap 밀봉성",
        "defects": "인접 비트라인 Bridge, SAC Cap 손상으로 후속 SNC와 단락, Air-Gap 상단 밀봉 불량",
        "why_it_matters": "셀 비트라인과 페리 게이트를 따로 만들지 않고 통합 형성(GBL)해 공정 수를 줄이고 셀-페리 간 단차를 혁신적으로 낮춥니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "💎 ① 상단 두꺼운 GBL SAC SiN Cap(자가정렬 식각 방탄헬멧), ② 측벽 NAN(내·외벽 SiN/SiBN) 공기 단열벽, ③ 상단 Air-Gap Sealing SiN + 🟣 페리 게이트 하부 Poly 스택이 투입됩니다.",
    },
    {
        "step_no": 5,
        "phase": "Middle",
        "code": "SNC",
        "title": "Storage Node Contact · 셀 액티브와 스토리지 노드 연결점 (SNC1·2)",
        "color": "#7e22ce",
        "analogy": "비트라인(GBL) 사이 좁은 골짜기를 뚫어, 땅속 액티브 양끝과 위쪽 물탱크(스토리지 노드)를 이어줄 수직 기둥을 세웁니다. 아래는 실리콘 완충관(SNC1), 허리는 용접 링(TiSi₂), 위는 고속 금속관(SNC2)으로 2단 구축합니다.",
        "sub_steps": [
            "[Diffusion · Etch] SNC Fence SiN 매립: 비트라인 사이 긴 골짜기 복도에 💎 질화막 칸막이(Fence)를 세워 셀별 홀 분리",
            "[Etch · Diffusion] SNC1(하부): GBL 헬멧을 가이드 삼아 자가정렬 식각(SAC) 후 🟣 KE 퍼니스 도핑 Poly/SiP 매립 및 절반 에치백",
            "[C&C · Thinfilm] 자연산화막 세정 직후 PVD/CVD로 Ti/TiN을 입히고 어닐링해 TiSi₂ 오믹 합금 용접 링 형성(접촉 저항 1/10 축소)",
            "[Diffusion · Thinfilm · C&C] 측벽에 💎 저온 SiN Spacer(공기층 보호)를 두른 뒤 저저항 금속(W/Mo) Gap-fill 및 CMP 평탄화",
        ],
        "materials": "🟣 SNC1(Poly/SiP) · TiSi₂/TiN · SNC2(W/Mo) · 💎 SNC Fence & Spacer SiN",
        "key_metrics": "SAC Not Open 제로 · Fence SiN Void=0(앞뒤 Bridge 방지) · C_BL-SNC 기생용량 · 계면 저항",
        "defects": "홀 바닥 미개구(Not Open), Fence 빈틈으로 앞뒤 콘택 붙음(Bridge), 옆 GBL Air-Gap 침투 쇼트",
        "why_it_matters": "액티브 손상을 막는 하부 폴리실리콘(SNC1)과 속도를 높이는 상부 금속(SNC2) 분리로 데이터 보존시간(tREF)과 속도를 동시에 잡습니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "🟣 SNC1 In-situ Doped Poly/SiP + 💎 ① 앞뒤 셀 콘택을 쪼개는 SNC Fence SiN, ② 옆 비트라인 Air-Gap을 지키는 SNC2 Sidewall Spacer SiN이 집중 투입됩니다.",
    },
    {
        "step_no": 6,
        "phase": "Middle",
        "code": "M0",
        "title": "Metal 0 · 페리 S/D 연결점 + 비트라인·스토리지 노드 연결점 형성",
        "color": "#ca8a04",
        "analogy": "★SK하이닉스 뉴스룸 공식 순서의 핵심! 60층짜리 거대한 물탱크(SN)를 올리기 직전(Middle 마지막 단계)에, 낮은 높이에서 관리사무소(페리 영역 S/D) 배선과 비트라인 연결점, 셀 물탱크 받침판(SN 연결점/SNLP)을 먼저 싹 깔아두는 공정입니다!",
        "sub_steps": [
            "[Photo · Etch] 페리(Peri) 영역 NMOS/PMOS S/D, HKMG 게이트 픽업 및 셀 비트라인(BL) 센스앰프 입력단까지 수직 콘택 홀 식각",
            "[Thinfilm · Photo · Etch] 텅스텐(W) 증착 후 EUV 노광(Overlay < 1.5nm) 및 정밀 식각으로 페리 최하단 배선(M0)과 셀 벌집 받침판(SNLP) 동시 패터닝",
            "[Diffusion · C&C] 패드·배선 사이 미세 분리 홈을 💎 LP Isolation SiN으로 무보이드 매립 후 CMP 평탄화",
            "[Diffusion] 맨 위에 다음 단계(60층 SN 식각 및 불산 세정) 약품을 막아줄 고치밀 방수 바닥판(💎 SN ESL SiN) 증착",
        ],
        "materials": "텅스텐(W · M0 배선 & SNLP 패드) · Ti/TiN · 💎 LP Isolation SiN & SN ESL SiN",
        "key_metrics": "페리 S/D 콘택 Not Open 방지 · 미세 M0/SNLP 간 Bridge 제로 · EUV Overlay < 1.5nm",
        "defects": "좁은 패드·배선 간 붙음(Bridge), 분리 질화막 Void로 후속 불산 세정액 하부 침투",
        "why_it_matters": "만약 60층 높이 커패시터(SN)를 먼저 지은 뒤 페리 S/D에 구멍을 뚫으면 깊이가 너무 깊어져 Not Open이 납니다. 그래서 SN 직전에 M0를 먼저 완성해 두는 것이 실제 Fab의 핵심 지혜입니다!",
        "furnace_roles": ["NIT"],
        "furnace_note": "💎 ① M0/SNLP 사이 미세 분리 홈을 빈틈없이 메우는 Isolation Gap-fill SiN + ② 상부 60:1 건식 식각 스토퍼이자 불산 Dip-out 방수판인 고치밀 SN ESL SiN을 담당합니다.",
    },
    {
        "step_no": 7,
        "phase": "End",
        "code": "SN",
        "title": "Storage Node · 하부전극 · Supporter · 유전체 · PL (셀 캐퍼시티 완성)",
        "color": "#15803d",
        "analogy": "이천 DRAM End Etch의 대표 난코스! 60층 높이 임시 거푸집(Mold)과 3단 철골망(Supporter)을 쌓고 하드마스크로 바늘구멍을 뚫어, 데이터를 저장하는 하부전극(SN)·유전체(ZAZ)·상부전극(PL) 물탱크를 완성합니다.",
        "sub_steps": [
            "[Thinfilm · Diffusion] 두꺼운 몰드 산화막과 💎 KE 퍼니스 3단 Supporter SiN을 번갈아 쌓고 고선택비 하드마스크(Hard-mask) 형성",
            "[Photo · Etch] 60:1 초고종횡비 식각(HARC): APC·ADCC·LSR 실시간 제어로 Not Open(막힘)과 Bridge(붙음) 동시 회피",
            "[Thinfilm · C&C] ALD TiN 하부전극 증착 → 노드 분리 CMP → 불산(HF)으로 몰드 거푸집만 습식 제거(Dip-out) 후 ★표면장력 제로 초임계 CO₂ 건조(Supercritical Cleaning)로 기둥 쓰러짐(Leaning) 원천 방지!",
            "[Thinfilm] ALD 장비로 60층 기둥 표면에 데이터 저장용 3중 고유전체(ZAZ: ZrO₂/Al₂O₃/ZrO₂) 원자 단위 균일 코팅",
            "[Diffusion · Etch] 상부전극(PL: TiN + 🟣 KE 퍼니스 저온 SiGe/Poly)으로 기둥 사이 100% 매립 후 페리 영역 위만 제거해 셀 캐퍼시티 완성",
        ],
        "materials": "Mold 산화막 · Hard-mask · 💎 3단 Supporter SiN · ALD TiN(SN) · ZAZ 유전체 · 🟣 PL(SiGe/Poly)",
        "key_metrics": "셀 캐퍼시티 Cs(>10 fF) · 홀 Profile 수직도 · Not Open / Bridge 허용 마진 · Leaning=0",
        "defects": "홀 축소 시 바닥 미개구(Not Open), 홀 확대·건조 장력 시 기둥 붙음(Leaning/Bridge), 유전체 누설",
        "why_it_matters": "반도체 식각·증착의 꽃이라 불리는 단계입니다. 셀 면적이 줄어도 저장 용량(Capacity)을 지켜내야 0과 1 신호가 뚜렷해집니다.",
        "furnace_roles": ["NIT", "POLY"],
        "furnace_note": "💎 뉴스룸 SN 단면 사진 속 기둥을 잡아주는 3단 Supporter SiN(막 응력 정밀 제어로 Leaning 방어) + 🟣 60층 기둥 사이를 Void 없이 채우는 상부 PL SiGe/Poly Gap-fill을 담당합니다.",
    },
    {
        "step_no": 8,
        "phase": "End",
        "code": "MLM",
        "title": "Multi Layer Metal · 외부 공급 전원과 내부 다층 배선으로 전공정 마무리",
        "color": "#c2410c",
        "analogy": "End Etch의 피날레! 높은 셀 커패시터 지붕(PL)과 6단계에서 미리 깔아둔 낮은 페리 M0 배선 위로 수직 케이블(MC/MLC)을 뽑아 올린 뒤, 저저항 구리(Cu)로 내부 배선(M1)과 외부 공급 전원선(M2+)을 깔아 웨이퍼 전공정을 마무리합니다.",
        "sub_steps": [
            "[Thinfilm · C&C] 높은 셀 커패시터(PL)와 낮은 페리(M0) 영역의 큰 높이차를 두꺼운 절연막 증착 및 MICO 제어 CMP로 거울처럼 평탄화",
            "[Photo · Etch · Thinfilm] 셀 상부전극(PL)용 짧은 MLC와 하부 페리 M0 배선까지 내려가는 깊은 MC 수직 홀을 뚫고 텅스텐(W) 충진·연마",
            "[Photo · Etch · Thinfilm · C&C] Dual Damascene 식각 → PVD TaN 배리어/Cu Seed → 구리 전해도금(ECP) → Cu CMP로 내부 배선(M1) 완성",
            "[Thinfilm · Etch] 상부 굵은 외부 공급 전원 배선(M2/M3) 형성 후 최상층 방수·방청 보호막(💎 Passivation SiN) 코팅으로 웨이퍼 전공정 최종 완료!",
        ],
        "materials": "텅스텐(MC/MLC) · 구리(M1 내부배선 / M2+ 외부전원) · TaN 배리어 · PE-SiCN / Passivation SiN",
        "key_metrics": "내부 배선 신호 지연(RC Delay) ↓ · 외부 전원 전압 강하(IR Drop) ↓ · 고전류 수명(EM) ↑",
        "defects": "깊은 페리 MC 홀 Not Open, 구리 내부 Void, CMP 과연마(Dishing), 전류 이동 단선(EM)",
        "why_it_matters": "외부에서 들어오는 공급 전원과 입출력 데이터를 병목 없이 셀과 페리 전역에 연결해 DRAM 웨이퍼 제조를 완성합니다.",
        "furnace_roles": ["NIT"],
        "furnace_note": "하부 구리 배선이 손상되지 않는 저온 PE-CVD 계열로 구리 확산방지·식각정지막(SiCN/SiN)과 최외곽 습기·충격 보호막(Passivation SiN)을 코팅합니다.",
    },
    {
        "step_no": 9,
        "phase": "PKG",
        "code": "HBM · MR-MUF",
        "title": "HBM 적층 패키징 (TSV 수직 관통전극 · SK하이닉스 MR-MUF)",
        "color": "#0f766e",
        "analogy": "전공정(ISO~MLM)이 끝난 DRAM 칩 8~16장을 종이보다 얇게 갈아 아파트처럼 쌓고, 중앙에 수천 개 구리 엘리베이터(TSV)를 뚫은 뒤 고방열 액상 보호재(MR-MUF)로 한 번에 굳혀 출하하는 후공정입니다.",
        "sub_steps": [
            "실리콘 웨이퍼를 수직 관통하는 구리 기둥(TSV) 형성 및 뒷면 박막 연마(Back Grinding ~30μm)",
            "하단 두뇌 칩(Base Logic Die) 위에 DRAM 코어 다이 8단/12단/16단 초정밀 적층",
            "SK하이닉스 MR-MUF: 미세 범프를 일괄 리플로우 접합한 뒤 층간 틈새에 방열 액상 봉지재 무보이드 충진",
            "초고속 열·전기 특성 테스트를 거쳐 AI 가속기용 HBM 패키지 출하",
        ],
        "materials": "구리(TSV) · SnAg Micro-Bump · 고방열 액상 봉지재(Advanced MR-MUF)",
        "key_metrics": "대역폭 통로(1024/2048-bit) · 방열 저항 ↓ · 박막 다이 휨(Warpage) 제어 · 적층 수율",
        "defects": "미세 범프 접합 불량, 언더필 기포(Void), 다단 적층 열응력 휨(Warpage)",
        "why_it_matters": "엔비디아 등 AI GPU의 메모리 병목을 깨는 핵심 기술로, 방열과 양산 수율이 압도적인 MR-MUF가 SK하이닉스 1위 경쟁력의 원천입니다.",
        "furnace_roles": [],
        "furnace_note": "",
    },
]

DRAM_DEFECT_MATRIX: list[dict] = [
    {
        "defect": "Not Open vs Bridge (홀 마진 부족)",
        "stage": "Front·Middle·End 공통",
        "cause": "뉴스룸 대표 난제: 홀(Hole)을 너무 작게 뚫으면 바닥이 막히는 'Not Open'이 나고, 너무 크게 뚫으면 옆 홀과 간격이 모자라 서로 붙는 'Bridge' 발생",
        "fix": "APC(자동조절)·APC Offset 레시피 보정 + ADCC(RF 경시성 제어) + LSR(빛 반사 식각 깊이 실시간 계측)",
        "impact": "미개통 · 인접 셀 단락",
    },
    {
        "defect": "SN Leaning / Bridge (기둥 쓰러짐)",
        "stage": "End (SN)",
        "cause": "몰드 거푸집을 녹인 뒤 건조할 때 액체 표면장력이 60층 스토리지 노드 기둥을 옆으로 당겨 서로 휘어 붙음",
        "fix": "3단 질화막 지지망(Supporter) 응력 최적화 · 표면장력 제로 초임계 CO₂ 건조기 적용",
        "impact": "수율 직격 (셀 합선)",
    },
    {
        "defect": "SNC–BLC / GBL Short (SAC 불량)",
        "stage": "Front·Middle (BLC·SNC)",
        "cause": "좁은 골짜기 식각 중 GBL 상단 보호 헬멧(SiN Cap)이나 Fence/Spacer SiN이 손상돼 옆 배선·공기층과 통전",
        "fix": "고선택비 SAC 식각 + KE 퍼니스 치밀막(저 WER) SiN Cap · Fence · 측벽 Liner 두께 마진 확보",
        "impact": "치명적 배선 쇼트",
    },
    {
        "defect": "GIDL / tREF Tail (누설·보존시간 저하)",
        "stage": "Front (BG)",
        "cause": "대기 중 잠근 워드라인(BG) 모서리에 강한 전계가 걸려 전자가 억지로 새어나가며 저장 데이터가 빨리 소실됨",
        "fix": "하부 금속 + 상부 퍼니스 Low-GIDL Poly 이중 일함수(Dual-WF) 구조로 모서리 전계 완화",
        "impact": "데이터 증발 · 전력 증가",
    },
    {
        "defect": "Row Hammer (인접 워드라인 간섭)",
        "stage": "Front (BG)",
        "cause": "특정 워드라인을 초당 수만 번 반복 ON/OFF 하면 전자기 간섭으로 옆 줄 셀 액티브의 전하가 새어 데이터 반전",
        "fix": "인접 행 자동 리프레시 회로(TRR) + 매립 게이트 차폐 및 액티브 도핑 프로파일 개선",
        "impact": "신뢰성 · 보안 치명",
    },
    {
        "defect": "CMP Dishing / 산포 열화",
        "stage": "Front (ISO) / End (MLM)",
        "cause": "패턴 밀도 차이나 장비 진행시간 경시성으로 연마량·식각 프로파일(Profile) 산포가 흔들려 그릇처럼 패임",
        "fix": "더미 패턴 밀도 균일화 · T-index 다품종 통합 관리 및 SOP(표준업무절차) 기반 산포 제어",
        "impact": "저항 편차 · 배선 단락",
    },
]

DRAM_GLOSSARY: list[dict] = [
    {"term": "Front / Middle / End", "full": "SK하이닉스 DRAM 3대 공정 구간", "desc": "이천 DRAM Etch 현업 구분: Front(ISO·BG·BLC) → Middle(GBL·SNC·M0) → End(SN·MLM) 총 8단계 체계."},
    {"term": "ISO", "full": "Isolation 공정 (Front 1단계 · 타사 STI)", "desc": "웨이퍼의 실리콘(Si)을 식각해 절연막과 SiN Liner를 채우고 셀의 액티브 영역(Active)을 생성하는 단계."},
    {"term": "액티브 & S/D", "full": "Cell Active & Source/Drain", "desc": "뉴스룸 ISO SEM 사진 속 대각선 알약 모양 실리콘 섬. 전자를 내보내는 Source와 받아내는 Drain 전극 포함."},
    {"term": "6F²", "full": "셀 면적 규격 (2F × 3F)", "desc": "최소 선폭(F) 기준 타일 6장 넓이에 1셀을 넣는 대각선 배치 규격. 차세대는 수직 게이트 기반 4F² VG."},
    {"term": "BG & 워드라인(WL)", "full": "Buried Gate 공정 (Front 2단계)", "desc": "읽기·쓰기를 담당하는 워드라인(Word Line)과 전자 이동 채널(U자)을 실리콘 땅속에 매립 구현하는 단계."},
    {"term": "BLC", "full": "Bit Line Contact 공정 (Front 3단계)", "desc": "셀 액티브 중앙과 비트라인(Bit Line)의 수직 연결점을 만드는 Front 마지막 단계(타사 DC)."},
    {"term": "GBL", "full": "Peri Gate + Cell Bit Line 공정 (Middle 1단계)", "desc": "SK하이닉스 공식 명칭! 셀의 비트라인(Cell BL)과 주변회로 페리(Peri) 영역의 게이트를 동시에 형성하는 단계."},
    {"term": "페리 (Peri) & HKMG", "full": "Peripheral Circuit & High-k Metal Gate", "desc": "셀 작동을 관장하는 주변부 제어 회로(센스앰프·SWD·디코더). SK하이닉스는 페리 트랜지스터에 HKMG(고유전막+금속게이트)를 도입해 누설전류를 잠그고 초고속·초저전력을 달성."},
    {"term": "센스앰프 & ΔV_BL", "full": "Sense Amplifier & Bit Line 센스 마진", "desc": "페리 영역의 핵심 증폭 회로. 셀 커패시터(Cs) 전하가 비트라인으로 퍼질 때 생기는 수십 mV의 미세 전압 변화(ΔV_BL)를 감지해 0과 1로 증폭."},
    {"term": "SWD", "full": "Sub-Wordline Driver (서브 워드라인 드라이버)", "desc": "셀 어레이 옆 페리 영역에서 매립 워드라인(BG)에 읽기·쓰기 구동 전압(V_PP / V_BBW)을 밀어 넣어 주는 고출력 스위치 회로."},
    {"term": "Diffusion기술담당", "full": "산화 · 퍼니스 LP-CVD · 이온주입(IMP) · 어닐링", "desc": "뉴스룸 '웨이퍼의 전기적 소통을 실현하는 메신저'. Furnace팀(산화·NIT/POLY 증착·열처리)과 Implant팀(불순물 이온주입·격자 회복 어닐)으로 구성."},
    {"term": "Thinfilm기술담당", "full": "박막 증착 (CVD · ALD · PVD 메탈)", "desc": "뉴스룸 '웨이퍼에 균일한 도화지를 입히는 사람들'. 절연막·유전체(ZAZ)·하부전극(TiN) 및 스퍼터 금속 배선막의 Step Coverage·Gap Fill·균일도 담당."},
    {"term": "Photo기술담당", "full": "트랙(Coater/Developer) & 노광(EUV/ArF-i)", "desc": "뉴스룸 '초미세 영역의 회로 패턴을 구현하는 사람들'. PR 코팅·13.5nm EUV 노광·OPC 보정·현상을 통해 층간 정렬(Overlay)과 선폭(CD) 구현."},
    {"term": "C&C기술담당", "full": "Cleaning(초임계 세정) & CMP(평탄화 연마)", "desc": "뉴스룸 '무결점 웨이퍼를 만드는 사람들'. 표면장력 제로 초임계 CO₂ 건조로 SN 기둥 붕괴를 막고, 슬러리+패드 CMP(MICO 제어)로 단차와 스크래치(CMSC) 제어."},
    {"term": "SNC (SNC1 / SNC2)", "full": "Storage Node Contact 공정 (Middle 2단계)", "desc": "셀 액티브 양끝과 스토리지 노드(SN) 간의 연결점 구축. 1b/1cnm에선 하부 Poly(SNC1)+상부 금속(SNC2) 2단 분할."},
    {"term": "M0 (Metal 0) ★", "full": "최하단 금속배선 공정 (Middle 3단계 · SN 직전!)", "desc": "★뉴스룸 핵심: SN 커패시터 시공 직전에 페리 영역 S/D 연결점, 비트라인 연결점, 스토리지 노드 연결점(SNLP)을 형성하는 단계."},
    {"term": "SN (Storage Node)", "full": "스토리지 노드 공정 (End 1단계)", "desc": "데이터를 저장하는 공간(유전체의 하부 전극)과 유전체(ZAZ)·상부전극(PL)으로 셀 캐퍼시티(Capacity)를 완성하는 단계."},
    {"term": "Supporter", "full": "3단 SiN 수평 지지망", "desc": "뉴스룸 SN 단면 SEM 사진의 상·중단 가로 띠! 몰드 제거 후 60층 SN 기둥이 쓰러져 붙는(Bridge) 걸 막는 퍼니스 질화막."},
    {"term": "MLM", "full": "Multi Layer Metal 공정 (End 2단계 · 최종)", "desc": "커패시터 완성 후 외부 공급 전원과 내부 다층 금속배선(MC/MLC → M1 → M2+)을 형성해 전공정을 마무리하는 단계."},
    {"term": "Not Open vs Bridge", "full": "미개구(막힘) vs 인접 단락(붙음)", "desc": "홀을 너무 작게 뚫으면 아래가 막히는 Not Open, 너무 크게 뚫으면 옆 홀과 붙는 Bridge가 나는 초미세 식각 양대 불량."},
    {"term": "하드마스크 (Hard-mask)", "full": "고선택비 식각 보조 마스크", "desc": "감광액(PR)만으론 마진이 부족해 하부층을 깊게 깎기 어려울 때, 감광액 아래 까는 식각 선택비가 높은 막질(SiN·Poly·ACL 등)."},
    {"term": "프로파일 (Profile) & 산포", "full": "식각 최종 단면 형태 & 균일도 편차", "desc": "설계(Layout)대로 막질에 새겨진 수직 단면 모양(Profile)과 웨이퍼·장비 간 치수 편차(산포)."},
    {"term": "APC & APC Offset", "full": "Advanced Process Control (자동조절프로그램)", "desc": "공정 가변 변수를 계산식에 따라 자동 보정하고, 핵심 제품(Core) 실적치 기준으로 다품종 파생 제품을 자동 추종 제어하는 기법."},
    {"term": "ADCC", "full": "Active DC Control (경시성 제어)", "desc": "식각 장비 진행시간(RF Time)이 누적되며 부품 상태가 변하는 경시성을 DC 제어기 가변으로 실시간 보정하는 기술."},
    {"term": "LSR", "full": "Lam Spectral Reflectometer (반사 깊이 계측)", "desc": "웨이퍼에 빛을 쏴 반사되는 파장·각도로 식각된 깊이를 실시간 계산·추정해 식각량을 정밀 조절하는 방식."},
    {"term": "T-index & SOP", "full": "통합 제품 관리 시스템 & 표준업무절차", "desc": "다품종 양산 조건을 통합 관리하는 T-index System과 팹 이슈 재발을 막는 표준업무절차(Standard Operation Process)."},
    {"term": "NAN Air-Gap", "full": "Nitride-Air-Nitride 공기 단열 스페이서", "desc": "GBL 비트라인 측벽에 질화막–빈 공기층(k≈1.0)–질화막 및 상단 Sealing SiN을 씌워 기생용량을 극소화한 구조."},
    {"term": "SNC Fence SiN", "full": "콘택 분리 칸막이 질화막", "desc": "GBL 사이 긴 골짜기를 가로막아 앞뒤 셀의 SNC 콘택이 서로 붙지(Bridge) 않게 칸칸이 나누는 퍼니스/ALD SiN 격벽."},
    {"term": "M0C / MT0 / M1C", "full": "페리 콘택 · 첫 배선 · M1으로 올라가는 콘택", "desc": "SK하이닉스 공개 특허(US9318495)의 표기. 콘택은 M0C, 첫 배선은 MT0, 그 위 M1으로 가는 콘택은 M1C."},
    {"term": "Dual BG", "full": "폴리를 함께 쓰는 매립 게이트 구조", "desc": "뉴스룸(DRAM개발 Device팀)이 20나노 DRAM에 적용했다고 소개한 셀 트랜지스터 구조."},
    {"term": "Plug Isolation Layer", "full": "플러그 분리막 (Fence)", "desc": "SK하이닉스 공개 특허(US10923390) 표현. 앞뒤 SNC 플러그를 나누는 질화막."},
    {"term": "NFC", "full": "Nitride Floating Capacitor", "desc": "공개 특허(US8728898) 표현. 질화막 지지층으로 SN을 붙잡는 커패시터 구조."},
    {"term": "SN 분리 · Dip-out", "full": "전극 나누기 · 몰드 제거", "desc": "SN 분리는 이어진 전극 윗면을 정리해 하나씩 떼어 놓는 것, Dip-out은 몰드를 약액으로 녹여 내는 것."},
    {"term": "4F² VG", "full": "Vertical Gate (차세대 수직 게이트 · 타사 VCT)", "desc": "수평 액티브를 수직 기둥으로 세워 셀 면적을 6F²→4F²로 줄이는 SK하이닉스 차세대 DRAM 플랫폼."},
    {"term": "TSV & MR-MUF", "full": "수직 관통전극 & 일괄 방열 몰딩 접합", "desc": "HBM 적층 칩을 뚫는 구리 엘리베이터(TSV)와 칩 사이를 고방열 액상 봉지재로 한 번에 채워 굳히는 SK하이닉스 핵심 후공정."},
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
    """Render a zero-prerequisite guide explaining 1T1C, Cell vs Peri, F / 6F², and Not Open vs Bridge."""
    tile_img = render_6f2_tile_explainer_img_html()
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:10px 0 16px 0; border-left:5px solid #2563eb; background:linear-gradient(180deg, rgba(37,99,235,0.05), #faf9f6);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
        <div style="font-size:1.18rem; font-weight:800; color:#1c1917;">🐣 완전 비전공자용 0단계 기초 — 셀(Cell)·페리(Peri)·6F²·현업 필수 용어 1분 정리</div>
        <span style="font-size:0.84rem; font-weight:800; color:#1d4ed8; background:rgba(37,99,235,0.11); padding:3px 11px; border-radius:999px;">기계공학·비전공자 눈높이 + SK하이닉스 현업 용어</span>
      </div>

      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:13px; margin-bottom:14px; font-size:0.95rem; line-height:1.65;">
        <div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:11px; padding:14px 16px;">
          <b style="color:#1d4ed8; font-size:1.02rem;">1️⃣ 셀(Cell) 아파트 단지 vs 페리(Peri) 관리사무소</b><br/>
          DRAM 칩은 크게 두 구역입니다. <b>셀(Cell)</b>은 물탱크(<b>스토리지 노드 SN = 1C</b>)와 수도꼭지 밸브(<b>액티브 Active = 1T</b>) 수백억 개가 모인 데이터 저장 단지이고, <b>페리(Peri)</b>는 단지 옆에서 밸브를 열고 물 높이를 읽어주는 <b>주변부 제어 회로(관리사무소)</b>입니다.
        </div>
        <div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:11px; padding:14px 16px;">
          <b style="color:#b45309; font-size:1.02rem;">2️⃣ Fab에서 매일 반복하는 4대 작업 &amp; 하드마스크</b><br/>
          • <b>증착(바르기)</b>: 얇은 막질(Film) 쌓기 <i>(NIT/POLY 퍼니스가 바로 여기!)</i><br/>
          • <b>포토(밑그림)</b>: 빛(EUV 등)으로 설계(Layout) 도장 찍기<br/>
          • <b>식각(Etch·조각)</b>: 플라즈마로 깎아 최종 단면(<b>Profile</b>) 완성 — 깊게 팔 땐 튼튼한 <b>하드마스크(Hard-mask)</b>를 먼저 깔고 깎습니다.<br/>
          • <b>연마(CMP)</b>: 윗면을 사포처럼 갈아 거울처럼 수평 맞추기
        </div>
        <div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:11px; padding:14px 16px;">
          <b style="color:#7e22ce; font-size:1.02rem;">3️⃣ 현업 회의에 매일 나오는 외계어 3개 번역!</b><br/>
          • <b>Not Open vs Bridge</b>: 구멍을 너무 작게 파면 바닥이 막히고(<b>Not Open</b>), 너무 크게 파면 옆 구멍과 들러붙습니다(<b>Bridge</b>).<br/>
          • <b>선택비(Selectivity)</b>: “유리 거푸집만 녹이고 질화막(SiN)은 절대 안 깎는” 편식 능력입니다.<br/>
          • <b>산포 &amp; APC</b>: 웨이퍼 전체가 오차(<b>산포</b>) 없이 똑같이 깎이도록 자동 보정하는 프로그램이 <b>APC</b>입니다.
        </div>
      </div>

      {tile_img}
    </div>
    """)


LAYER_BY_LAYER_STORY: list[dict] = [
    {
        "floor": "01층 [기판]",
        "code": "P-Si 웨이퍼 (SUB)",
        "role_tag": "셀+페리 공통 암반",
        "furnace": [],
        "color": "#475569",
        "what": "데이터가 저장될 **셀(Cell) 영역**과 셀 작동을 관장하는 **페리(Peri, 주변부 회로) 영역**이 함께 지어질 300mm 단결정 실리콘 원판입니다.",
        "why_here": "수백 개 공정이 올라갈 초평탄 기준 바닥판이며, 바닥에 약한 음(-)전압(`V_BB`)을 걸어 위층 데이터가 땅속으로 새지 않게 잡아줍니다.",
        "how": "초고순도 실리콘 기둥을 얇게 썰어 거울처럼 매끈하게 연마하고 극미량의 붕소(`B`)를 섞어 준비합니다.",
    },
    {
        "floor": "02층 [Front · ISO]",
        "code": "ISO (Isolation · 실리콘 식각 & SiN Liner)",
        "role_tag": "옆 셀 차단 방수벽",
        "furnace": ["NIT"],
        "color": "#0284c7",
        "what": "**이천 DRAM Front Etch 1단계!** 웨이퍼의 실리콘(`Si`)을 식각해 옆 셀과 전기가 절대 안 섞이게 막는 지하 절연 방수벽(`SiO₂`)입니다.",
        "why_here": "식각은 한 번 잘못 깎으면 되돌릴 수 없으므로, 가장 먼저 정확한 단면 형태(**프로파일 `Profile`**)로 땅을 구획해 놓아야 옆집 누전을 막습니다.",
        "how": "감광액만으론 마진이 부족해 **💎 질화막 하드마스크(`Hard-mask`)**를 깔고 도랑을 판 뒤, 벽면에 **💎 퍼니스 `ISO SiN Liner`(열팽창 완충 시트)**를 바르고 절연막을 채워 평평하게 연마(CMP)합니다.",
    },
    {
        "floor": "03층 [Front · ISO]",
        "code": "셀 액티브 영역 (Cell Active · S/D 전극)",
        "role_tag": "대각선 알약 밸브 몸통 (1T)",
        "furnace": ["NIT"],
        "color": "#2563eb",
        "what": "02층 `ISO` 식각 결과 섬처럼 남은 실리콘 기둥입니다. 뉴스룸 `ISO` 실제 SEM 사진에 찍힌 **‘엇갈린 하얀 대각선 알약’**들이 바로 이 셀 액티브입니다!",
        "why_here": "타일 6장(`6F²`) 넓이에 셀을 꽉 채우기 위해 약 15~20° 대각선으로 배치합니다. 알약 1개의 중앙은 공동 비트라인 입구(`BLC`), 양끝은 두 셀의 스토리지 노드 입구(`SNC`)가 됩니다.",
        "how": "**💎 퍼니스 `SPT SiN` 스페이서 자**로 미세 선폭을 반씩 쪼개 깎은 뒤, 윗면에 인(`P`)을 도핑해 전자를 내보내고 받는 **`S/D(Source/Drain)` 전극**을 만듭니다.",
    },
    {
        "floor": "04층 [Front · BG]",
        "code": "BG (Buried Gate · 워드라인 Word Line)",
        "role_tag": "땅속 매립 스위치 레버",
        "furnace": ["NIT", "POLY"],
        "color": "#d97706",
        "what": "**Front Etch 2단계!** 읽기와 쓰기를 담당하는 **워드라인(`Word Line`)**과 전자의 이동 채널을 액티브 실리콘 땅속에 깊숙이 파묻어 구현한 매립 게이트입니다.",
        "why_here": "스위치 선이 땅 위로 튀어나오면 바로 위 비트라인(`GBL`)과 부딪치고 간섭이 커집니다. 땅속에 묻으면 지상 바닥이 평평해지고 **U자형 전자 이동 채널**이 생겨 대기 누설이 확 줄어듭니다!",
        "how": "`LSR`(빛 반사 깊이 계측) 등으로 균일한 홈을 파고 ① 게이트 절연막 → ② 하부 고속 금속(`W/Mo`) → ③ **🟣 퍼니스 `Low-GIDL Poly`(누설 완화)** → ④ **💎 퍼니스 `Flush SiN Cap`(맨홀 뚜껑)** 4층으로 매립합니다.",
    },
    {
        "floor": "05층 [Front · BLC]",
        "code": "BLC (Bit Line Contact · 액티브–BL 연결점)",
        "role_tag": "Front 마무리 중앙 연결관",
        "furnace": ["NIT", "POLY"],
        "color": "#e11d48",
        "what": "**Front Etch 3번째(마지막) 단계!** 셀 영역 액티브 중앙과 바로 위층에 깔릴 비트라인(`Bit Line`) 사이의 수직 연결점입니다.",
        "why_here": "땅속 액티브 밸브와 지상 비트라인 수도관을 이어줄 수직 파이프가 먼저 꽂혀야 하며, 홀이 작으면 바닥이 막히고(**`Not Open`**) 크면 옆 홀과 붙어(**`Bridge`**) 정밀 식각이 필수입니다.",
        "how": "액티브 중앙을 뚫고 옆벽에 **💎 초박막 `BLC SiN Liner`**를 둘러 옆 콘택과의 Bridge를 차단한 뒤, 저손상 **🟣 퍼니스 도핑 `Poly/SiP`**를 채워 넣습니다.",
    },
    {
        "floor": "06층 [Middle · GBL]",
        "code": "GBL (Peri Gate + Cell Bit Line 동시 형성)",
        "role_tag": "셀 수도관 + 페리 스위치 통합",
        "furnace": ["NIT", "POLY"],
        "color": "#dc2626",
        "what": "**Middle Etch 1단계!** SK하이닉스 공식 풀네임 그대로 **셀 영역의 비트라인(`Cell Bit Line`)과 페리(`Peri`, 주변부 회로) 영역의 게이트(`Peri Gate`)를 동시에 형성**하는 핵심 공정입니다.",
        "why_here": "셀은 게이트(`BG`)가 땅속에 있지만 페리 관리사무소 회로는 지상 게이트가 필요합니다. 둘을 같은 금속 스택으로 한 번에 만들면 공정 수가 줄고 셀-페리 단차가 깔끔해집니다!",
        "how": "금속(`W/Mo`) 위에 **💎 두꺼운 `SAC SiN Cap` 방탄헬멧**을 씌워 셀 비트라인과 페리 게이트를 동시 식각하고, 셀 비트라인 양옆엔 **💎 `NAN`(질화막-빈공기-질화막) 단열벽과 `Sealing SiN`**을 입힙니다.",
    },
    {
        "floor": "07층 [Middle · SNC]",
        "code": "SNC1 (하부 Storage Node Contact)",
        "role_tag": "액티브 보호 1단 완충관",
        "furnace": ["POLY"],
        "color": "#7c3aed",
        "what": "**Middle Etch 2단계(`SNC`) 하부!** 셀 액티브 양끝과 위쪽 스토리지 노드(`SN`) 간 연결점 중 아랫절반을 차지하는 폴리실리콘 완충 파이프입니다.",
        "why_here": "비트라인(`GBL`) 사이 좁은 바닥의 액티브 실리콘에 금속을 바로 꽂으면 격자 손상과 금속 침투로 데이터가 줄줄 샙니다(`tREF` 불량). 그래서 실리콘 계열 완충관을 먼저 끼웁니다!",
        "how": "비트라인 위 질화막 헬멧(`SiN Cap`)을 가이드 삼아 자가정렬 식각(`SAC`)으로 골짜기를 뚫고, **🟣 KE 퍼니스로 도핑 `Poly/SiP`를 무보이드 매립**한 뒤 절반 높이로 에치백합니다.",
    },
    {
        "floor": "08층 [Middle · SNC]",
        "code": "TiSi₂ / TiN 오믹(Ohmic) 계면층",
        "role_tag": "이종 파이프 전도성 용접 링",
        "furnace": [],
        "color": "#eab308",
        "what": "07층 폴리실리콘(`SNC1`)과 09층 금속(`SNC2`)이 만나는 허리에 얇게 형성하는 ‘전기 잘 통하는 금속-실리콘 합금 접착 링’입니다.",
        "why_here": "실리콘과 금속을 그냥 맞대면 경계면에서 전자가 튕겨 접촉 저항이 치솟습니다. 이 합금 용접 링이 있어야 전하가 저항 없이 고속으로 드나듭니다.",
        "how": "`SNC1` 윗면의 자연산화막(유리 녹)을 깨끗이 세정한 직후 `Ti/TiN`을 입히고 열반응시켜 저저항 `TiSi₂` 실리사이드 막을 형성합니다.",
    },
    {
        "floor": "09층 [Middle · SNC]",
        "code": "SNC2 & SNC Fence / Spacer SiN",
        "role_tag": "2단 고속 금속관 + 질화막 격벽",
        "furnace": ["NIT"],
        "color": "#9333ea",
        "what": "**Middle Etch 2단계(`SNC`) 상부 완공!** 오믹 링 위에 채우는 저저항 고속 금속관(`W/Mo`)과, 앞뒤·양옆 콘택끼리 절대 붙지(`Bridge`) 않게 막는 **질화막 칸막이(`Fence SiN`)·측벽 보호막(`Spacer SiN`)**입니다.",
        "why_here": "상부 절반을 전기가 잘 통하는 금속으로 바꿔 읽기·쓰기 속도를 높이고, 바로 옆 비트라인의 빈 공기층(`Air-Gap`)이 터지지 않게 질화막으로 사방을 밀봉해야 합니다.",
        "how": "비트라인 사이 긴 복도를 **💎 퍼니스 `SNC Fence SiN`**으로 칸칸이 쪼개고 측벽에 **💎 저온 `SNC2 Spacer SiN`**을 두른 뒤 금속(`W/Mo`)을 채워 연결점을 완성합니다.",
    },
    {
        "floor": "10층 [Middle · M0] ★",
        "code": "M0 (Metal 0 · 페리 S/D·BL 연결점 & 셀 SN 연결점)",
        "role_tag": "★SN 직전 선행 배선 & 착륙패드",
        "furnace": ["NIT"],
        "color": "#ca8a04",
        "what": "**★SK하이닉스 뉴스룸 공식 순서(`SNC → M0 → SN → MLM`)의 핵심!** 옥상이 아니라 **60층 커패시터(`SN`)를 올리기 직전(Middle 3단계 마무리)**에, 페리 영역 `S/D(Source/Drain)` 연결점·비트라인 연결점(`M0`)과 셀 스토리지 노드 연결점(`SNLP`)을 각각 형성하는 최하단 금속층입니다!",
        "why_here": "만약 60층 높이 커패시터(`SN`)를 먼저 쌓은 뒤 페리 `S/D` 바닥까지 구멍을 뚫으려면 깊이가 너무 깊어져 바닥이 막히는 **`Not Open`**이 납니다! 그래서 낮은 높이일 때 페리 `M0` 배선과 셀 벌집 받침판(`SNLP`)을 미리 깔아두는 것입니다.",
        "how": "뉴스룸 `M0` CAD 레이아웃 사진 그대로, 좌측 셀에는 벌집 모양 `SN` 연결 패드를, 우측 페리에는 `S/D`·비트라인 연결 `M0` 텅스텐 배선을 패터닝한 뒤 **💎 `LP Iso SiN`으로 사이를 메우고 맨 위를 💎 `SN ESL SiN` 방수판으로 덮습니다.**",
    },
    {
        "floor": "11층 [End · SN]",
        "code": "SN 몰드 & 3단 Supporter SiN (HARC 홀 식각)",
        "role_tag": "60층 거푸집 + 3단 버팀망 + 수직 타공",
        "furnace": ["NIT"],
        "color": "#0d9488",
        "what": "**이천 DRAM End Etch 1단계(`SN`) 식각!** 60층 높이 임시 유리 거푸집(`Mold`) 사이에 **3단 질화막 지지망(`Supporter SiN`)**을 끼워 쌓고, 고선택비 **하드마스크(`Hard-mask`)**로 지름 대비 깊이 60배 이상의 수직 바늘구멍을 뚫은 상태입니다.",
        "why_here": "구멍이 조금만 작아도 아래가 막히는 **`Not Open`**, 조금만 커도 옆 구멍과 붙는 **`Bridge`**가 발생하므로 식각 기술력이 수율을 좌우하는 최대 승부처입니다.",
        "how": "유리막과 **💎 KE 퍼니스 3단 `Supporter SiN`**을 교대로 쌓고, **`APC`(자동조절)·`ADCC`(경시성 제어)·`LSR`(빛 반사 깊이 계측)** 기술을 총동원해 10층 셀 연결점(`SNLP`)까지 반듯한 프로파일(`Profile`)로 뚫습니다.",
    },
    {
        "floor": "12층 [End · SN]",
        "code": "SN (Storage Node · 데이터 저장 하부전극 TiN)",
        "role_tag": "뉴스룸 단면 SEM 속 60층 물탱크",
        "furnace": [],
        "color": "#10b981",
        "what": "뉴스룸 공식 정의 그대로 **‘데이터를 저장하는 공간이자 유전체의 하부 전극(`Storage Node`)’**입니다. 전하가 차면 `1`, 비면 `0`을 기억합니다.",
        "why_here": "셀 바닥 면적이 작아져도 저장 용량(캐퍼시티)을 유지하려면 하늘로 60층 높이의 초고층 기둥을 세우고 거푸집을 녹여 기둥 외벽까지 전부 활용해야 합니다.",
        "how": "홀 내벽에 `ALD TiN` 전극을 입힌 뒤 불산(`HF`)으로 유리 거푸집만 선택 식각(Dip-out)합니다. **뉴스룸 `SN` 단면 SEM 사진처럼 상·중단 `Supporter SiN` 가로 띠가 기둥들을 꽉 잡아** 쓰러짐(`Leaning/Bridge`) 없이 직립합니다!",
    },
    {
        "floor": "13층 [End · SN]",
        "code": "SN 유전체 (Dielectric · ZAZ 고유전 전하저장막)",
        "role_tag": "초박막 3중 전하저장 방수막",
        "furnace": [],
        "color": "#06b6d4",
        "what": "직립한 12층 스토리지 노드(`SN`) 표면을 빈틈없이 감싸 실제로 전하를 축적하는 3중 나노 유전체(`ZrO₂ / Al₂O₃ / ZrO₂`)입니다.",
        "why_here": "하부전극(`SN`)과 상부전극(`PL`) 사이에 누설은 막고 유전율(전하를 끌어당기는 힘)은 극대화한 유전체가 있어야 원하는 셀 캐퍼시티가 만들어집니다.",
        "how": "`ALD` 장비로 60층 깊은 골짜기 바닥까지 핀홀이나 두께 산포 없이 원자 단위로 균일하게 3겹 코팅합니다.",
    },
    {
        "floor": "14층 [End · SN]",
        "code": "PL (Plate · 상부 공통전극 — 셀 캐퍼시티 완성!)",
        "role_tag": "물탱크 공통 지붕 전극",
        "furnace": ["POLY"],
        "color": "#ec4899",
        "what": "**End Etch 1단계(`SN` 공정) 최종 완공!** 유전체 바깥의 60층 기둥 사이 좁은 틈새를 전부 채우고 셀 블록 위를 한 장으로 덮어 **셀 영역의 캐퍼시티(Capacity)를 완성**하는 공통 상부전극입니다.",
        "why_here": "모든 셀의 바깥 전극을 하나로 묶어 절반 전압(`VDD/2`)을 걸어주면 유전체가 받는 전압 부담이 딱 절반으로 줄어 10년 이상 수명이 보장됩니다.",
        "how": "얇은 `TiN` 위에 **🟣 KE 퍼니스(`LP-CVD`)로 저온 보론 도핑 `SiGe / Poly`를 기포(Void) 없이 100% 매립**한 뒤, 페리 영역 위는 걷어내고 셀 영역에만 지붕을 남깁니다.",
    },
    {
        "floor": "15층 [End · MLM]",
        "code": "MLM 하부 수직 콘택 (MC / MLC · PL 및 10층 페리 M0 인출)",
        "role_tag": "셀 지붕 + 10층 페리 M0 동시 인출",
        "furnace": [],
        "color": "#64748b",
        "what": "**End Etch 2단계(`MLM`) 시작!** 높은 14층 셀 커패시터 지붕(`PL`)과, 저 아래 **10층에서 미리 깔아두었던 페리 `M0` 배선**에서 옥상으로 동시에 뽑아 올리는 수직 텅스텐 기둥입니다.",
        "why_here": "셀에는 60층 커패시터가 솟아 있고 페리에는 커패시터가 없어 높이차가 큽니다. 10층에서 페리 `M0`가 미리 넓은 착륙 패드를 만들어 둔 덕분에 이 깊은 페리 콘택(`MC`)도 `Not Open` 없이 안전하게 착륙합니다!",
        "how": "두꺼운 층간 절연막을 덮고 CMP로 셀-페리 단차를 평평하게 맞춘 뒤, 수직 홀을 뚫어 텅스텐(`W`)으로 채웁니다.",
    },
    {
        "floor": "16층 [End · MLM]",
        "code": "MLM 내부 배선 (M1 · Multi Layer Metal 구리 배선)",
        "role_tag": "셀↔페리 연결 구리 간선도로",
        "furnace": ["NIT"],
        "color": "#ea580c",
        "what": "뉴스룸 `MLM` 정의 중 **‘내부 배선’**을 담당하는 첫 번째 저저항 구리(`Cu`) 다층 금속배선입니다.",
        "why_here": "15층 수직 콘택(`MC/MLC`)을 통해 올라온 셀 영역과 페리(`10층 M0`) 제어 회로를 전기 저항이 가장 낮은 구리 도로로 묶어야 초고속 동작 시 신호 지연(`RC Delay`)이 없습니다.",
        "how": "Dual Damascene 식각 후 구리 전해도금(`ECP`)·연마(CMP)로 배선을 깔고, 구리 원자가 번지지 않게 **💎 저온 `PE-SiCN / SiN` 확산방지막**으로 덮습니다.",
    },
    {
        "floor": "17층 [End · MLM & PKG]",
        "code": "MLM 외부 공급 전원(M2+) 마무리 & HBM 적층(TSV · MR-MUF)",
        "role_tag": "외부 전원 본선 + HBM 아파트 완공",
        "furnace": ["NIT"],
        "color": "#f97316",
        "what": "뉴스룸 정의 그대로 **‘외부 공급 전원과 내부 배선을 형성하는 것을 끝으로 전체 전공정이 마무리’**되는 최상부 구리 전원 버스(`M2+`)와 방수 보호막(`Passivation SiN`), 그리고 칩 8~16장을 수직 적층한 **HBM(`TSV · MR-MUF`)** 최종 완성 단계입니다!",
        "why_here": "외부 전원(`VDD/VSS`)을 전압 강하 없이 칩 전역에 공급해 단층 DRAM을 완성하고, AI 메모리인 HBM은 이 완성된 웨이퍼들을 얇게 갈아 수직 엘리베이터(`TSV`)로 직결해야 합니다.",
        "how": "굵은 구리 전원선 위에 **💎 `Passivation SiN` 보호막**을 입혀 8단계(`ISO~MLM`) 전공정을 끝낸 뒤, HBM은 다이를 적층하고 SK하이닉스 고유 기술인 **고방열 액상 봉지재(`MR-MUF`)**로 빈틈없이 굳혀 완성합니다.",
    },
]


def render_layer_by_layer_story_html(only_furnace: bool = False, keyword: str = "") -> str:
    """Render all 17 DRAM layers (01층 -> 17층) aligned to SK Hynix Front/Middle/End flow with arrow blueprints."""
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
            f'<div style="background:#ffffff; border:1px solid rgba(28,25,23,0.11); border-left:5px solid {it["color"]}; border-radius:14px; padding:18px 20px; margin-bottom:18px; box-shadow:0 3px 12px rgba(28,25,23,0.04);">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">'
            f'<div>'
            f'<span style="font-size:0.88rem; font-weight:800; color:#ffffff; background:{it["color"]}; padding:4px 12px; border-radius:7px; margin-right:10px;">{it["floor"]}</span>'
            f'<span style="font-size:1.18rem; font-weight:800; color:#1c1917;">{it["code"]}</span>'
            f'{badges}'
            f'</div>'
            f'<span style="font-size:0.88rem; font-weight:700; color:#44403c; background:rgba(28,25,23,0.06); padding:4px 12px; border-radius:7px;">역할: {it["role_tag"]}</span>'
            f'</div>'
            f'<div style="margin-bottom:12px;">'
            f'{floor_img}'
            f'</div>'
            f'<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:11px; font-size:0.94rem; line-height:1.62;">'
            f'<div style="background:rgba(245,158,11,0.08); border:1px solid rgba(245,158,11,0.26); border-radius:9px; padding:11px 14px;">'
            f'<b style="color:#92400e; font-size:0.97rem;">🧱 이 층은 뭔가요? (SK하이닉스 기준)</b><br/><span style="color:#1c1917;">{_clean_html_md(it["what"])}</span></div>'
            f'<div style="background:rgba(37,99,235,0.05); border:1px solid rgba(37,99,235,0.18); border-radius:9px; padding:11px 14px;">'
            f'<b style="color:#1e40af; font-size:0.97rem;">❓ 왜 바로 이 순서에 쌓나요?</b><br/><span style="color:#1c1917;">{_clean_html_md(it["why_here"])}</span></div>'
            f'<div style="background:rgba(14,116,144,0.06); border:1px solid rgba(14,116,144,0.20); border-radius:9px; padding:11px 14px;">'
            f'<b style="color:#0e7490; font-size:0.97rem;">🛠️ 어떻게 만드나요? (현장 핵심)</b><br/><span style="color:#1c1917;">{_clean_html_md(it["how"])}</span></div>'
            f'</div>'
            f'{render_floor_note_html(idx)}'
            f'</div>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:14px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">
        <div style="font-size:1.18rem; font-weight:800; color:#1c1917;">🪜 지하 01층(기판)부터 지상 17층(MLM·HBM)까지 — SK하이닉스 실제 공정 순서로 쌓는 화살표 건축 일지</div>
        <span style="font-size:0.86rem; font-weight:700; color:#0369a1;">Front(02~05층) → Middle(06~10층 M0) → End(11~17층 SN·MLM)</span>
      </div>
      <div style="font-size:0.94rem; color:#44403c; margin-bottom:14px;">
        SK하이닉스 뉴스룸 공식 순서(<b>ISO – BG – BLC – GBL – SNC – M0 – SN – MLM</b>)와 실제 SEM·CAD 사진 구조를 그대로 반영해, <b>10층 M0(페리 S/D·BL·SN 연결점) 완성 후 11~14층 SN 커패시터가 올라가는 현업 적층 순서</b>를 화살표로 상세히 풀었습니다.
      </div>
      {"".join(rows)}
    </div>
    """)


def render_process_pipeline_strip_html() -> str:
    pills = []
    for i, s in enumerate(DRAM_PROCESS_STEPS):
        arrow = '<span style="color:#a8a29e; font-size:1.05rem; font-weight:800;">→</span>' if i < len(DRAM_PROCESS_STEPS) - 1 else ""
        pills.append(
            f'<div style="flex:1 1 112px; background:#ffffff; border:1px solid {s["color"]}38; border-top:3.5px solid {s["color"]}; border-radius:10px; padding:9px 8px; min-width:105px; text-align:center;">'
            f'<div style="font-size:0.75rem; font-weight:800; color:{s["color"]}; letter-spacing:0.03em;">STEP {s["step_no"]} · {s["phase"]}</div>'
            f'<div style="font-size:0.96rem; font-weight:800; color:#1c1917; margin-top:2px;">{s["code"]}</div>'
            f'</div>{arrow}'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:16px 20px; margin:10px 0 16px 0; overflow-x:auto;">
      <div style="font-size:0.93rem; font-weight:800; color:#1c1917; margin-bottom:10px;">🔄 SK하이닉스 DRAM 공식 8대 전공정 + HBM 흐름 (Front: ISO·BG·BLC → Middle: GBL·SNC·M0 → End: SN·MLM)</div>
      <div style="display:flex; align-items:center; justify-content:space-between; gap:6px; flex-wrap:nowrap; width:100%;">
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
            f'<span style="font-size:0.82rem; font-weight:800; color:{s["color"]}; background:{s["color"]}14; padding:3px 10px; border-radius:999px; margin-right:8px;">STEP {s["step_no"]} · {s["phase"]} 구간</span>'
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
            f'<div style="font-size:0.83rem; color:#57534e; margin-top:6px; text-align:center;">📐 STEP {s["step_no"]} ({s["phase"]} · {s["code"]}) 구조 단면도 · 우클릭 확대/저장 가능</div>'
            f'</div>'
            f'<div style="display:flex; flex-direction:column; gap:10px;">'
            f'<div>'
            f'<div style="font-size:0.88rem; font-weight:800; color:#44403c; margin-bottom:6px;">세부 작업 순서 (현업 풀이)</div>'
            f'<ol style="margin:0 0 0 20px; padding:0; font-size:0.95rem; color:#1c1917; line-height:1.65;">{li_html}</ol>'
            f'</div>'
            f'<div style="background:rgba(29,78,216,0.05); border:1px solid rgba(29,78,216,0.16); border-radius:9px; padding:10px 13px; font-size:0.93rem; line-height:1.58;">'
            f'<b style="color:#1e40af;">📏 핵심 관리 목표 (KPI · 산포)</b><br/><span style="color:#1c1917;">{s["key_metrics"]}</span>'
            f'</div>'
            f'<div style="background:rgba(185,28,28,0.05); border:1px solid rgba(185,28,28,0.16); border-radius:9px; padding:10px 13px; font-size:0.93rem; line-height:1.58;">'
            f'<b style="color:#b91c1c;">⚠️ 주요 불량 (Not Open · Bridge 등)</b><br/><span style="color:#1c1917;">{s["defects"]}</span>'
            f'</div>'
            f'</div>'
            f'</div>'
            f'{render_step_note_html(s["step_no"])}'
            f'</div>'
        )
    return _compact("".join(cards))


def render_nit_deep_dive_html() -> str:
    """Render an 8-stage deep-dive master table of SK Hynix DRAM NIT (SiN / SiCN / SiBN) processes."""
    nit_stages = [
        (
            "1. [Front] ISO",
            "Hard-mask/Pad SiN · SPT Spacer SiN · ISO Wall Liner SiN",
            "LP-CVD / Batch ALD SiN",
            "실리콘 식각 하드마스크 & 연마 스토퍼(Pad) + 알약 액티브 분할 자(SPT) + 열팽창 완충 시트(Liner)",
            "두께 산포(U%) · 액티브 응력 제어(tREF 열화 방지) · CMP 선택비",
        ),
        (
            "2. [Front] BG",
            "BG Flush Capping SiN",
            "LP-CVD / Batch ALD SiN",
            "땅속 워드라인(BG) 맨 위를 액티브 표면과 같은 높이로 밀봉하는 맨홀 강철 뚜껑",
            "좁은 트렌치 Seam/Void-Free 매립 · 후속 BLC/SNC 식각 시 게이트 단락(Bridge) 방어",
        ),
        (
            "3. [Front] BLC",
            "BLC Sidewall Liner / Spacer SiN",
            "초박막 Batch ALD / LP-CVD SiN",
            "액티브 중앙 연결점(BLC) 외벽 절연 테이프 — 바로 옆 SNC1과의 Bridge·누전 차단",
            "Step Coverage(>95%) · 핀홀 제로 · Not Open 방지를 위한 유효 홀 CD 확보",
        ),
        (
            "4. [Middle] GBL",
            "GBL SAC Cap SiN + NAN(내·외벽) & Air-Gap Sealing SiN",
            "LP-CVD SiN + Low-k SiBN/SiCN",
            "셀 비트라인·페리 게이트 위 방탄헬멧(SAC Cap) + 비트라인 옆 이중 공기 단열벽(NAN)과 상단 밀봉막",
            "SAC 고선택비 · Air-Gap 상단 Pinch-off 밀봉 · 기생용량(C_BL) 최소화",
        ),
        (
            "5. [Middle] SNC (Fence)",
            "SNC Fence SiN (콘택 분리 칸막이)",
            "LP-CVD / ALD Gap-fill SiN",
            "GBL 사이 긴 골짜기 복도를 칸칸이 막아 앞뒤 셀 SNC 연결점끼리 붙는(Bridge) 걸 막는 내력벽",
            "고종횡비 골짜기 Void-Free 충진 · 세정 시 Seam 벌어짐(WER 폭증→Bridge) 억제",
        ),
        (
            "6. [Middle] SNC2",
            "SNC2 Sidewall Spacer & Air-Gap Reinforce SiN",
            "저온 Batch ALD SiN / SiBCN",
            "상부 금속 연결점(SNC2) 옆벽 보호관 — 금속 가스(WF₆)가 옆 비트라인 공기층으로 새는 걸 봉쇄",
            "저온 증착(하부 도핑 확산 억제) · 단차피복성 · 기생용량(C_BL-SNC) 제어",
        ),
        (
            "7. [Middle] M0 (SNLP)",
            "M0 / SNLP Isolation Gap-fill SiN & SN HARC ESL SiN",
            "LP-CVD / ALD SiN (고치밀막)",
            "M0 배선·셀 SN 연결점(SNLP) 사이 절연 줄눈 + 바로 위 60층 SN 식각·불산 약품을 막는 방수 바닥판(ESL)",
            "미세 홈 Seam-Free 매립 · 60:1 HARC 식각 스토퍼 내성 · 불산(HF) Dip-out 침투 제로",
        ),
        (
            "8. [End] SN · MLM",
            "3-Tier Supporter SiN (하/중/상) + MLM SiCN/Passivation",
            "LP-CVD Stress-Tuned SiN / PE-SiCN",
            "뉴스룸 SN 단면 사진 속 기둥 쓰러짐(Bridge) 방지 3단 수평 지지망 + MLM 구리 배선 방청·방수 코팅",
            "극저 WER(거푸집 녹일 때 절대 안 녹음) · Film Stress 정밀 튜닝(Leaning·휨 방지)",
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
        <div style="font-weight:800; font-size:1.14rem; color:#1c1917;">💎 SK하이닉스 Front · Middle · End 전 공정 NIT (SiN · SiCN · SiBN) 8단계 심층 해부표</div>
        <span style="font-size:0.82rem; font-weight:800; color:#0e7490; background:rgba(6,182,212,0.14); border:1px solid rgba(6,182,212,0.4); padding:3px 10px; border-radius:999px;">NIT Furnace / Batch ALD 엔지니어 실무 요약</span>
      </div>
      <div style="font-size:0.93rem; color:#44403c; margin-bottom:12px;">
        단순 절연막이 아니라 <b>하드마스크(Hard-mask) · 식각 방패(SAC/ESL) · 콘택 Bridge 차단벽(Fence) · 공기층 밀봉(NAN) · 60층 SN 수평 지지망(Supporter)</b>까지 수율을 좌우합니다.
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.15); color:#44403c; font-size:0.84rem;">
            <th style="padding:9px 11px; text-align:left;">구간 · 모듈</th>
            <th style="padding:9px 11px; text-align:left;">투입 NIT 막질 · 증착 방식</th>
            <th style="padding:9px 11px; text-align:left;">왜 들어가나요? (기계·구조 비유)</th>
            <th style="padding:9px 11px; text-align:left;">NIT 엔지니어 핵심 관리 스펙 (산포 &amp; 불량 방어)</th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
    """)


def render_skhynix_term_compare_html() -> str:
    """Render SK Hynix Fab (Newsroom verified) vs Competitor/Textbook DRAM terminology comparison table."""
    pairs = [
        ("Front / Middle / End (8단계)", "FEOL / MOL / CAP / BEOL", "SK하이닉스 현업 3구간 구분: Front(ISO·BG·BLC) → Middle(GBL·SNC·M0) → End(SN·MLM)"),
        ("ISO (Isolation)", "STI (Shallow Trench Isolation)", "실리콘(Si)을 식각해 대각선 알약 모양의 셀 액티브 영역을 생성하는 공정"),
        ("셀 액티브 (Cell Active) & S/D", "Active Fin & Source/Drain", "트랜지스터 몸통 및 전자를 내보내고(Source) 받아내는(Drain) 전극"),
        ("BG (Buried Gate)", "BCAT / RCAT", "워드라인(Word Line)과 전자 이동 채널을 실리콘 땅속에 구현하는 매립 게이트"),
        ("BLC (Bit Line Contact)", "DC (Direct Contact)", "Front 마지막 단계 · 셀 액티브 중앙과 비트라인의 연결점 형성"),
        ("GBL (Peri Gate + Cell Bit Line)", "BL + Peri Gate 분리 표기", "Middle 1단계 · 셀의 비트라인과 페리(주변부 회로) 게이트를 동시에 형성!"),
        ("페리 (Peri)", "Periphery / Core-Peri", "셀(Cell) 작동을 관장하는 주변부 제어 회로"),
        ("SNC (SNC1 / SNC2)", "BC (Buried Contact)", "Middle 2단계 · 셀 액티브와 스토리지 노드 간의 2단 분할 연결점"),
        ("M0 (Metal 0) ★SN 이전!", "BEOL M0 (커패시터 상부 오해)", "Middle 3단계 · SN 시공 직전에 페리 S/D 연결점·BL 연결점·SN 연결점(SNLP) 형성!"),
        ("M0C · MT0 · M1C", "Contact · Metal 0 · Metal Contact", "공개 특허 표기 · 페리 콘택(M0C), 첫 배선(MT0), M1으로 올라가는 콘택(M1C)"),
        ("플러그 분리막 (Plug Isolation Layer)", "Fence", "공개 특허 표기 · 비트라인 사이에서 앞뒤 SNC를 나누는 질화막"),
        ("SN (Storage Node) & 유전체 / PL", "Capacitor (CIL / ZAZ / Plate)", "End 1단계 · 데이터 저장 유전체의 하부전극(SN)·3단 Supporter·ZAZ·상부전극으로 캐퍼시티 완성"),
        ("MLM (Multi Layer Metal)", "BEOL Cu Interconnect", "End 2단계(마무리) · 외부 공급 전원과 내부 다층 금속배선(MC/MLC·M1·M2+) 형성"),
        ("Not Open / Bridge", "Contact Open / Short", "홀이 작아 아래가 막히는 현상(Not Open) vs 홀이 커서 옆 홀과 붙는 현상(Bridge)"),
        ("APC (APC Offset) · ADCC · LSR", "Run-to-Run FDC / OES", "자동조절프로그램·파생제품 추종(APC Offset), RF 경시성 제어(ADCC), 반사 깊이 계측(LSR)"),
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
      <div style="font-weight:800; font-size:1.12rem; color:#1c1917; margin-bottom:5px;">🏢 SK하이닉스 뉴스룸·이천 Fab 공식 용어 ↔ 타사/교과서 용어 대조표</div>
      <div style="font-size:0.91rem; color:#57534e; margin-bottom:11px;">SK하이닉스 뉴스룸(Etch기술담당 직무인터뷰) 공식 명칭 및 공정 순서 100% 반영</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.14); color:#57534e; font-size:0.84rem;">
            <th style="padding:8px 11px; text-align:left;">SK하이닉스 공식 현업 용어</th>
            <th style="padding:8px 11px; text-align:left;">타사 / 일반 교과서 표기</th>
            <th style="padding:8px 11px; text-align:left;">현업 의미 및 핵심 차이점</th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
    """)


def render_skhynix_5dept_master_html() -> str:
    """Render SK Hynix Newsroom's 5 Fab Technology Divisions (Diffusion, Thinfilm, Photo, Etch, C&C) collaboration guide."""
    loop_steps = [
        ("1. 세정 (Pre-Clean)", "#0284c7", "C&C", "자연산화막·파티클 제거"),
        ("2. 도화지 증착·산화", "#0891b2", "Diffusion · Thinfilm", "LP-CVD · ALD · 산화막"),
        ("3. PR 코팅·EUV 노광", "#7c3aed", "Photo (트랙·노광)", "Overlay 정렬 · CD 구현"),
        ("4. 플라즈마 식각", "#dc2626", "Etch (Front~End)", "Profile 조각 · APC/LSR"),
        ("5. 이온주입·어닐링", "#d97706", "Diffusion (IMP)", "불순물 도핑 · 격자 회복"),
        ("6. 갭필·배선 금속화", "#db2777", "Diffusion · Thinfilm", "Poly/SiN 매립 · PVD/ECP"),
        ("7. CMP 평탄화·초임계", "#059669", "C&C (CMP·Clean)", "슬러리 연마 · CO₂ 건조"),
    ]
    loop_html = []
    for i, (st_name, col, dept, sub) in enumerate(loop_steps):
        arr = '<span style="color:#a8a29e; font-weight:900; font-size:1.05rem;">→</span>' if i < len(loop_steps) - 1 else ""
        loop_html.append(
            f'<div style="flex:1 1 138px; background:#ffffff; border:1px solid {col}38; border-top:3.5px solid {col}; border-radius:9px; padding:9px 10px; min-width:130px;">'
            f'<div style="font-size:0.76rem; font-weight:800; color:{col};">{dept}</div>'
            f'<div style="font-size:0.93rem; font-weight:800; color:#1c1917; margin:2px 0;">{st_name}</div>'
            f'<div style="font-size:0.80rem; color:#57534e;">{sub}</div>'
            f'</div>{arr}'
        )

    depts = [
        (
            "🔥 Diffusion기술담당",
            "“웨이퍼의 전기적 소통을 실현하는 메신저”",
            "#0e7490",
            "Furnace공정기술팀 (NIT/POLY · 산화 · 어닐) · Implant공정기술팀 (이온주입)",
            "• <b>산화(Oxidation)</b>: 고온에서 실리콘 표면에 치밀한 절연 산화막(Gate Oxide, Liner Ox)을 성장시켜 누설전류를 차단합니다.<br/>"
            "• <b>퍼니스 LP-CVD / Batch ALD (★사용자님 주력!)</b>: 100~150매 웨이퍼를 보트(Boat)에 꽂아 저압·고온에서 기체 평균자유행로를 넓혀 깊은 3D 구조까지 <b>💎 NIT(SiN) · 🟣 POLY(SiP/SiGe)</b>를 빈틈없이 증착합니다.<br/>"
            "• <b>이온주입(IMP) &amp; 어닐링(Annealing)</b>: 실온 고에너지로 인(P)·붕소(B) 이온을 쏴 N/P형 S/D·Well을 만들고, 고온 열처리(어닐링)로 깨진 실리콘 결정 격자를 회복(Crystallization)·활성화합니다.",
            "두께·도핑 균일도(U%), 막 응력(Film Stress → 휨/Leaning 제어), 무보이드(Seam-Free) Gap-fill, 열예산(Thermal Budget) 최소화",
        ),
        (
            "🎨 Thinfilm기술담당",
            "“웨이퍼에 균일한 ‘도화지’를 입히는 사람들”",
            "#2563eb",
            "CVD기술팀 · PVD기술팀 · 기술혁신/산포개선팀",
            "• <b>CVD (PE-CVD / HDP-CVD)</b>: 기상 화학반응으로 층간절연막(ILD)과 식각용 하드마스크(ACL·SiON·SiCN) ‘도화지’를 적층합니다.<br/>"
            "• <b>ALD (원자층 증착)</b>: 소스와 반응 가스를 한 겹씩 교대 주입해 60:1 초고종횡비 <b>SN 하부전극(TiN), 고유전체(ZAZ), 페리 HKMG(HfO₂)</b>를 원자 단위로 코팅합니다.<br/>"
            "• <b>PVD (Sputter) &amp; 다마신 메탈</b>: 고진공 스퍼터링으로 배리어 메탈(Ti/TiN, Ta/TaN)·금속막(W/Mo)·구리 시드(Cu Seed)를 입히고 전해도금(ECP)으로 MLM 배선을 채웁니다.",
            "스텝 커버리지(Step Coverage · 수직/수평 두께비), 갭필(Gap Fill · 공극 제로), 박막 두께·굴절률 균일도(Uniformity)",
        ),
        (
            "🔦 Photo기술담당",
            "“초미세 영역의 회로 패턴을 구현하는 사람들”",
            "#7c3aed",
            "이천DRAM트랙Photo기술팀 (Coater/Developer) · 이천DRAM노광Photo기술팀 (EUV/ArF-i)",
            "• <b>트랙(Track — 코터 &amp; 디벨로퍼)</b>: 웨이퍼 위에 반사방지막(BARC/SOC)과 감광액(PR)을 회전 도포·베이크하고, 노광이 끝난 웨이퍼를 현상(Develop)해 밑그림을 드러냅니다.<br/>"
            "• <b>노광(Exposure — 13.5nm EUV)</b>: 1a/1b/1cnm 초미세 한계를 돌파하기 위해 짧은 파장의 <b>극자외선(EUV)</b>으로 복잡한 멀티패터닝을 단순화해 원가와 생산성을 동시에 잡습니다.<br/>"
            "• <b>OPC (광학 근접 보정)</b>: 빛이 미세 틈을 지나며 퍼지는 회절·간섭 왜곡을 미리 계산해 마스크 패턴 모양을 사전 보정합니다.",
            "오버레이(Overlay · 상하 층간 수직 정렬 오차 < 1.5nm), CD(Critical Dimension · 임계 선폭 및 간격 산포)",
        ),
        (
            "🔪 Etch기술담당",
            "“초미세 반도체 구조를 조각하는 사람들”",
            "#dc2626",
            "이천DRAM Front Etch(ISO·BG·BLC) · Middle Etch(GBL·SNC·M0) · End Etch(SN·MLM)",
            "• <b>이방성 플라즈마 식각 &amp; ALE</b>: 플라즈마 양이온을 수직으로 가속해 밑그림대로 깎아 최종 단면(Profile)을 조각하며, 원자층 식각(ALE)으로 초미세 손상을 억제합니다.<br/>"
            "• <b>비가역 수율 결정 공정</b>: 포토·증착과 달리 한 번 잘못 깎아내면 다시 채울 수 없어, <b>하드마스크(Hard-mask)</b> 선택비와 식각 깊이 제어가 생명입니다.<br/>"
            "• <b>지능형 장비·다품종 제어</b>: <b>APC / APC Offset</b>(자동조절·파생제품 추종), <b>ADCC</b>(RF 시간 경시성 보정), <b>LSR</b>(빛 반사 깊이 계측), <b>T-index</b>로 다품종 산포를 잡습니다.",
            "Not Open(홀 막힘) ↔ Bridge(옆 홀 붙음) 허용 마진 확보, 수직 프로파일(Profile), 고종횡비(A/R > 60:1) 식각 선택비",
        ),
        (
            "✨ C&amp;C기술담당 (Cleaning &amp; CMP)",
            "“무결점 웨이퍼를 만드는 사람들”",
            "#059669",
            "Cleaning기술 파트 (습식·건식·초임계) · CMP기술 파트 (평탄화 연마)",
            "• <b>세정(Cleaning) &amp; ★초임계 건조</b>: 매 공정 전후로 오염물과 자연산화막을 제거합니다. 특히 60층 SN 몰드를 녹인 뒤 물방울 표면장력으로 기둥이 쓰러지는(Leaning/Bridge) 현상과 워터마크를 막기 위해 <b>표면장력이 없는 ‘초임계 유체(Supercritical CO₂) 세정·건조’</b>와 매엽식 세정을 적용합니다!<br/>"
            "• <b>CMP (화학·기계적 평탄화)</b>: 화학 반응 용액인 <b>슬러리(Slurry)</b>와 기계적 마찰 <b>패드(Pad)</b>로 울퉁불퉁한 단차를 거울처럼 갈아 다음 층 EUV 노광 초점이 정확히 맺히게 합니다.",
            "MICO(CMP APC 알고리즘) 기반 두께 산포, 스크래치(CMSC)·디싱(Dishing)·이로전(Erosion) 제로, 친환경 패드 재사용",
        ),
    ]
    dept_cards = [
        f'<div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-left:5px solid {col}; border-radius:12px; padding:15px 17px;">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:6px;">'
        f'<div><span style="font-size:1.06rem; font-weight:800; color:#1c1917; margin-right:8px;">{name}</span>'
        f'<span style="font-size:0.86rem; font-weight:700; color:{col};">{slogan}</span></div>'
        f'<span style="font-size:0.80rem; font-weight:700; color:#44403c; background:rgba(28,25,23,0.06); padding:3px 10px; border-radius:999px;">{teams}</span>'
        f'</div>'
        f'<div style="font-size:0.93rem; color:#1c1917; line-height:1.64; margin-bottom:8px;">{body}</div>'
        f'<div style="font-size:0.87rem; color:#1e40af; background:rgba(37,99,235,0.06); border-radius:7px; padding:7px 11px; font-weight:600;">🎯 <b>현업 핵심 관리 지표:</b> {kpi}</div>'
        f'</div>'
        for name, slogan, col, teams, body, kpi in depts
    ]

    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:16px 0; border-left:5px solid #0e7490; background:linear-gradient(180deg, rgba(14,116,144,0.05), #faf9f6);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">
        <div style="font-weight:800; font-size:1.15rem; color:#1c1917;">🏭 SK하이닉스 뉴스룸 공식 5대 제조/기술담당 협업 마스터북 (1개 층을 완성하는 7단계 루프)</div>
        <span style="font-size:0.82rem; font-weight:800; color:#0e7490; background:rgba(6,182,212,0.14); padding:3px 11px; border-radius:999px;">news.skhynix.co.kr 직무탐구 시리즈 통합</span>
      </div>
      <div style="font-size:0.93rem; color:#44403c; margin-bottom:12px; line-height:1.6;">
        01층부터 17층까지 각 층은 어느 한 부서만으로 만들어지지 않습니다. 아래 <b>7단계 단위공정 사이클</b>이 수백 번 반복되며 5개 기술담당이 바통을 이어받아 웨이퍼를 완성합니다.
      </div>
      <div style="display:flex; align-items:stretch; justify-content:space-between; gap:6px; overflow-x:auto; margin-bottom:14px; padding-bottom:4px;">
        {"".join(loop_html)}
      </div>
      <div style="display:flex; flex-direction:column; gap:11px;">
        {"".join(dept_cards)}
      </div>
    </div>
    """)


def render_cell_vs_peri_guide_html() -> str:
    """Render a plain-Korean comparison between Cell Array and Peri (HKMG / Sense Amp / SWD) matching the 3D CAD viewer."""
    rows_data = [
        ("핵심 역할 (비유)", "수백억 개의 0·1 전하를 담아두는 <b>초고밀도 물탱크 아파트 단지</b> (1T1C 반복)", "단지 옆에서 밸브를 열고(SWD) 미세 수위 변화(ΔV_BL)를 증폭해 읽는 <b>고출력 관리사무소·두뇌</b> (센스앰프·디코더·I/O)"),
        ("액티브(Active) 모양", "타일 6장(<b>6F²</b>)에 구겨 넣은 <b>대각선 하얀 알약 모양</b> 초미세 실리콘 섬", "큰 구동 전류를 흘리기 위해 <b>직사각형으로 넓게 만든 NMOS(P-Well) · PMOS(N-Well)</b> CMOS 영역"),
        ("게이트(스위치) 구조", "<b>BG (땅속 매립 게이트)</b> — 누설전류(tREF) 방어와 비트라인 간섭 차단이 최우선", "<b>Peri HKMG 지상 평면 게이트</b> — Step 4 <b>GBL(Peri Gate+Cell BL)</b> 때 동시 형성! 고유전막(HfO₂)+금속게이트로 <b>초고속·초저전력</b> 달성"),
        ("Step 6: M0 (Metal 0)", "<b>SNLP 벌집 받침판</b>을 깔아 위층 60층 물탱크가 올라탈 착륙장 마련", "<b>★페리 S/D·게이트·비트라인 입력단을 M0 배선으로 먼저 완성!</b> (60층 커패시터 짓기 전 낮은 높이에서 선행 배선)"),
        ("Step 7: 60층 커패시터", "<b>SN + 3단 Supporter + ZAZ + PL</b> 60층 물탱크 타워가 하늘 높이 우뚝 솟음", "<b>커패시터 없음!</b> (두꺼운 평탄화 절연막 아래 M0와 HKMG 회로가 안전하게 묻혀 있음)"),
        ("Step 8: MLM 다층배선", "높은 PL 지붕 위라 <b>짧은 수직 콘택(MLC)</b>으로 M1/M2 연결", "저 아래 Step 6 M0 패드까지 <b>긴 수직 엘리베이터 기둥(깊은 MC)</b>을 뚫어 옥상 M1/M2 구리 배선과 합류!"),
    ]
    tr_html = "".join(
        f'<tr style="border-bottom:1px solid rgba(28,25,23,0.08); vertical-align:top;">'
        f'<td style="padding:10px 11px; font-weight:800; color:#1c1917; white-space:nowrap; background:rgba(28,25,23,0.03);">{topic}</td>'
        f'<td style="padding:10px 12px; color:#1e3a8a; line-height:1.58;">{cell_v}</td>'
        f'<td style="padding:10px 12px; color:#881337; line-height:1.58; background:rgba(250,204,21,0.05);">{peri_v}</td>'
        f'</tr>'
        for topic, cell_v, peri_v in rows_data
    )
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:16px 0; overflow-x:auto; border-left:5px solid #eab308;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">
        <div style="font-weight:800; font-size:1.14rem; color:#1c1917;">⚖️ 셀(Cell) 영역 vs 페리(Peri) 영역 한눈에 비교 (3D 카티아 뷰어 좌·우 구조 완벽 해설)</div>
        <span style="font-size:0.82rem; font-weight:800; color:#854d0e; background:rgba(250,204,21,0.22); border:1px solid rgba(234,179,8,0.5); padding:3px 11px; border-radius:999px;">3D 뷰어 ‘🏢 페리(Peri) 확대’와 1:1 매칭</span>
      </div>
      <div style="font-size:0.93rem; color:#44403c; margin-bottom:11px; line-height:1.6;">
        SK하이닉스가 선단 DRAM(1a/1b/1c · LPDDR5X · DDR5 · HBM3E/4)에서 세계 최고 전력 효율을 달성한 비결 중 하나가 바로 <b>페리(Peri) 영역에 도입한 HKMG(High-k Metal Gate)</b>와 <b>GBL · M0 통합 아키텍처</b>입니다.
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:2px solid rgba(28,25,23,0.14); font-size:0.86rem;">
            <th style="padding:9px 11px; text-align:left; color:#44403c;">비교 항목</th>
            <th style="padding:9px 12px; text-align:left; color:#1d4ed8;">◀ 좌측: 셀(Cell) 영역 (데이터 저장 어레이)</th>
            <th style="padding:9px 12px; text-align:left; color:#be123c; background:rgba(250,204,21,0.10);">▶ 우측: 페리(Peri) 영역 (센스앰프 · SWD · HKMG 제어회로)</th>
          </tr>
        </thead>
        <tbody>{tr_html}</tbody>
      </table>
    </div>
    """)


def render_nextgen_roadmap_html() -> str:
    """Render 4-column next-generation DRAM & HBM technology roadmap cards in plain Korean."""
    cards_data = [
        ("1anm → 1bnm / 1cnm (현재 주력)", "#1d4ed8", "6F² · BG · GBL · SNC1/2 · M0", "Front(ISO·BG·BLC) → Middle(GBL·SNC·M0) → End(SN·MLM) 8단계 정밀화. APC·ADCC·LSR 및 EUV로 Not Open/Bridge 한계 돌파."),
        ("1dnm 이후 (SK하이닉스 차세대)", "#7e22ce", "4F² VG (Vertical Gate)", "대각선으로 누워있던 셀 액티브를 수직으로 세워 면적을 6F² → 4F²로 축소하는 SK하이닉스 차세대 플랫폼(타사명: 4F² VCT)."),
        ("장기 (3D 적층)", "#15803d", "3D DRAM (셀 수직 적층)", "평면 미세화의 물리적 한계를 넘어 3D NAND처럼 DRAM 셀 자체를 아파트처럼 여러 층으로 쌓아 올리는 차세대 구조."),
        ("HBM3E → HBM4 · 16H+", "#b45309", "2048-bit · Advanced MR-MUF · Hybrid Bonding", "TSV 데이터 통로를 2048차선으로 2배 확장하고 Advanced MR-MUF 및 구리 직접 접합(Hybrid Bonding)으로 방열·속도 극대화."),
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
      <div style="font-weight:800; font-size:1.12rem; color:#1c1917; margin-bottom:11px;">⚠️ SK하이닉스 DRAM 현업 주요 불량(Not Open · Bridge · Leaning 등) &amp; 제어 대책</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.14); color:#57534e; font-size:0.84rem;">
            <th style="padding:9px 11px; text-align:left;">현업 불량명</th>
            <th style="padding:9px 9px; text-align:center;">발생 구간</th>
            <th style="padding:9px 11px; text-align:left;">왜 생기나요? (물리적 원인)</th>
            <th style="padding:9px 11px; text-align:left;">어떻게 잡나요? (APC · 퍼니스 · 공정 대책)</th>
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
