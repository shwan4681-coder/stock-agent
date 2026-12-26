"""Structured DRAM Process Flow Guide (ISO · BG · BL/BLC · SNC/LP · SN · MLC · HBM), Defect Matrix & Glossary."""

from __future__ import annotations

FLOW_REV = "s2_dram_snc12_roadmap"

DRAM_PROCESS_STEPS: list[dict] = [
    {
        "step_no": 1,
        "phase": "FEOL",
        "code": "ISO & ACT",
        "title": "소자 분리막 (STI) · 6F² 대각선 Active Fin",
        "color": "#1d4ed8",
        "sub_steps": [
            "Pad Oxide / SiN Hardmask 증착",
            "SADP / SAQP 패터닝으로 대각선(~20°) 6F² Active 정의",
            "Shallow Trench Etch (ISO 식각) → Wall Oxidation",
            "SiN Liner + SOD / HDP-CVD SiO₂ Gap-fill",
            "Chemical Mechanical Polishing (CMP) 평탄화",
        ],
        "materials": "Single-Crystal Si · SiN · SOD/HDP SiO₂",
        "key_metrics": "Active CD (~10nm급) · Pitch · Trench Depth · ISO Void-Free",
        "defects": "Gap-fill Void/Seam → Leakage, Active Pinch/Bridge, CMP Dishing",
        "why_it_matters": "1개의 Active 섬이 가운데 BL Contact(DC) 1개를 공유하고 양끝에 SN 2개를 올리는 6F² 셀 면적의 출발점입니다.",
    },
    {
        "step_no": 2,
        "phase": "FEOL",
        "code": "BG (BCAT)",
        "title": "매립형 게이트 · 워드라인 (Buried Gate / WL)",
        "color": "#b45309",
        "sub_steps": [
            "Active & ISO 동시 Recess Etch (깊은 트렌치 형성)",
            "Gate Oxide 성장 (얇고 균일한 절연막)",
            "TiN Barrier + Low-R W (텅스텐) Core Fill",
            "Recess Etch-back (Si 상단보다 낮게 매립)",
            "SiN Capping Gap-fill & CMP (상부 BL과 절연)",
        ],
        "materials": "Thermal SiO₂ · ALD TiN · CVD W · SiN Cap",
        "key_metrics": "WL Resistance (R_WL) · Channel Length · Work Function · GIDL",
        "defects": "GIDL 누설 → tREF Tail 불량, Row Hammer (RHH), WL Seam/Open",
        "why_it_matters": "게이트를 실리콘 내부에 매립해 단채널 효과(SCE)를 줄이고, BL과의 기생 정전용량(C_WL-BL)을 크게 낮춥니다.",
    },
    {
        "step_no": 3,
        "phase": "MOL",
        "code": "BLC & BL",
        "title": "비트라인 & 다이렉트 콘택 (BLC1/2 · W→Mo/Ru · Air-Gap)",
        "color": "#b91c1c",
        "sub_steps": [
            "Active 중앙부 BLC (DC) Open Etch (1b/1c nm BLC1/BLC2 분할)",
            "하부 저손상 Poly-Si/SiP + TiSi₂/TiN 오믹 계면 + 상부 W Plug",
            "BL Barrier(TiN) + W(차세대 Mo/Ru) 저저항 금속 스택 + SiN Cap",
            "WL과 수직(90°) 교차 패터닝(SAQP/EUV) & 식각",
            "Low-k / Air-Gap Spacer 형성 (C_BL 최소화)",
        ],
        "materials": "Doped Poly-Si(SiP) · TiSi₂/TiN · W (차세대 Mo/Ru) · Air-Gap Spacer",
        "key_metrics": "R_c (DC 저항) · R_BL · C_BL (Sensing Margin 직결)",
        "defects": "DC Misalign · WL-BLC Short · BLC-SNC1 Bridge · High C_BL",
        "why_it_matters": "커패시터의 미세 전하를 Sense Amp로 읽는 신호 고속도로입니다. BLC 분할·오믹 개선과 Air-Gap·Mo/Ru로 R·C 지연을 동시에 줄입니다.",
    },
    {
        "step_no": 4,
        "phase": "MOL",
        "code": "SNC1 · SNC2 & LP",
        "title": "2단 분할 스토리지 콘택 (SNC1→SNC2) & 랜딩 패드 (LP)",
        "color": "#7e22ce",
        "sub_steps": [
            "하부 SNC1 Open (BL 사이 1차 SAC 식각) → Soft Clean",
            "SNC1: In-situ Doped Poly-Si / SiP 채움 → Recess Etch-back (저손상 접합·tREF 보호)",
            "SNC1 상단 표면 산화막 제거 → Ti/TiN 오믹 계면 (TiSi₂ Silicide) 형성",
            "상부 SNC2: Low-R W (차세대 Mo) Plug 채움 & CMP (BL-SNC2 단락 방지)",
            "EUV 리소그래피로 육각 벌집(Honeycomb) LP 패터닝 & IMD 평탄화",
        ],
        "materials": "SNC1(Poly-Si/SiP) · TiSi₂/TiN · SNC2/LP(W · 차세대 Mo) · Low-k SiO₂/SiN",
        "key_metrics": "SAC Selectivity · R_SNC (SNC1-2 계면) · Overlay (<1.5nm) · tREF",
        "defects": "SNC1-SNC2 계면 저항 상승 · SNC-BL Short (SAC Fail) · LP Bridge",
        "why_it_matters": "1b/1c nm부터 단일 콘택으로는 누설과 저항을 동시에 잡기 어려워져, 접합 보호(SNC1)와 저저항 배선(SNC2)을 나누는 2단 분할 구조가 표준이 됐습니다.",
    },
    {
        "step_no": 5,
        "phase": "CAP",
        "code": "SN (CAP)",
        "title": "스토리지 노드 커패시터 (HARC · ZAZ · Plate)",
        "color": "#15803d",
        "sub_steps": [
            "다층 Mold Oxide + 중간/상단 SiN Supporter 적층",
            "초고종횡비 HARC Etch (AR 60:1+ · 극저온/고선택비 식각)",
            "하부 전극 ALD TiN 초박막 증착 (내·외벽)",
            "Supporter Open → Wet Dip-out (Mold 산화막 제거)",
            "ALD High-k ZAZ (ZrO₂/Al₂O₃/ZrO₂) 증착 + 열처리",
            "상부 공통 전극 Plate (ALD TiN / SiGe) Fill",
        ],
        "materials": "TEOS/BPSG Mold · SiN Supporter · ALD TiN · ZAZ · SiGe",
        "key_metrics": "Cs (>10 fF/cell) · EOT (<0.5nm) · AR · I_leak · TDDB",
        "defects": "SN Leaning (쓰러짐) · Bridge · HARC Twisting/Not-Open · I_leak",
        "why_it_matters": "DRAM 미세화 최대 난관! 면적이 줄어도 전하량(Cs)을 유지해야 하므로 HARC 식각과 ZAZ 고유전막이 SK하이닉스·삼성 경쟁력의 핵심입니다.",
    },
    {
        "step_no": 6,
        "phase": "BEOL",
        "code": "MLC & BEOL",
        "title": "금속 콘택 (MLC) · M0/M1/M2 다층 배선",
        "color": "#c2410c",
        "sub_steps": [
            "Plate 및 주변 회로(Peri) 연결 MLC Open Etch + W Plug",
            "M0 (W) 로컬 라우팅 및 CMP",
            "IMD (층간 절연막) 증착 → V0 Via / M1 Dual Damascene",
            "TaN Barrier + Cu Seed → ECP 도금 → Cu CMP",
            "M2/M3 글로벌 Power Bus + Passivation(SiN/PI) 보호막",
        ],
        "materials": "W (MLC/M0) · Cu (M1/M2) · TaN Barrier · Low-k IMD",
        "key_metrics": "RC Delay · EM/SM 신뢰성 · Contact Resistance · Planarity",
        "defects": "Cu Void/Dishing/Erosion · Via Open · Electromigration(EM)",
        "why_it_matters": "수십억 개 셀과 주변 제어회로(Sense Amp, Row/Col Decoder), 외부 I/O 패드를 낮은 저항과 지연으로 연결합니다.",
    },
    {
        "step_no": 7,
        "phase": "PKG",
        "code": "HBM / TSV",
        "title": "HBM 적층 패키징 (TSV · Micro-Bump · MR-MUF)",
        "color": "#0f766e",
        "sub_steps": [
            "웨이퍼 내부 Cu 관통전극 TSV 식각 · Barrier · 도금",
            "웨이퍼 후면 Grinding (초박형화 ~30μm) & Back Bump",
            "Base Logic Die + DRAM Core Die 8H/12H/16H 정밀 적층",
            "SK하이닉스 MR-MUF (Mass Reflow Molded Underfill) 일괄 봉지",
            "KGSD (Known Good Stacked Die) 번인 · 고속 테스트",
        ],
        "materials": "Cu TSV · SnAg Micro-Bump · EMC Liquid Underfill",
        "key_metrics": "I/O Bandwidth · Thermal Resistance (방열) · Warpage · Yield",
        "defects": "Micro-Bump Cold Joint/Bridge · Void · Warpage(휨) · 열폭주",
        "why_it_matters": "AI 가속기(GPU)의 대역폭 병목을 깨는 핵심 후공정! MR-MUF는 방열·수율 면에서 HBM3/HBM3E 주도권의 결정적 차별화 포인트입니다.",
    },
]

DRAM_DEFECT_MATRIX: list[dict] = [
    {
        "defect": "SN Leaning / Bridge",
        "stage": "CAP (SN)",
        "cause": "Wet Dip-out 건조 시 표면장력(Capillary Force) 및 Supporter 강성 부족",
        "fix": "다층(2~3단) Supporter 강화 · Supercritical CO₂ 건조 · SiN Stress 튜닝",
        "impact": "수율 직격 (Short/Open)",
    },
    {
        "defect": "SNC–BLC Short (SAC Fail)",
        "stage": "MOL (SNC)",
        "cause": "Overlay 틀어짐 또는 SAC 식각 시 BL SiN Cap 손실(Shoulder Loss)",
        "fix": "고선택비 C₄F₈/C₄F₆ 식각 레시피 · BL Cap 두께 마진 · EUV Overlay 보정",
        "impact": "치명적 비트라인 불량",
    },
    {
        "defect": "GIDL / tREF Tail",
        "stage": "FEOL (BG)",
        "cause": "Gate-Drain 중첩 전계 상승으로 누설전류 증가(Refresh 유지시간 저하)",
        "fix": "BG Work-Function 엔지니어링(Dual Poly/TiN) · Junction Profile 완화",
        "impact": "리프레시 불량 · 전력 증가",
    },
    {
        "defect": "Row Hammer (RHH)",
        "stage": "FEOL (BG)",
        "cause": "인접 WL 반복 스위칭 시 전자/전하 간섭으로 옆 행 데이터 반전",
        "fix": "TRR(Target Row Refresh) 회로 · Shielding 구조 · High-k/Body 도핑 최적화",
        "impact": "보안/신뢰성 치명 이슈",
    },
    {
        "defect": "HARC Not-Open / Twisting",
        "stage": "CAP (SN)",
        "cause": "종횡비 60:1+ 식각 시 이온 직진성 저하 및 바닥부 에천트 공급 부족",
        "fix": "Cryogenic Etch(-70°C 이하) · Pulsed RF Plasma · Bowing 억제 폴리머 제어",
        "impact": "Cs 미달 · 셀 Open",
    },
    {
        "defect": "CMP Dishing / Erosion",
        "stage": "ISO / BEOL",
        "cause": "패턴 밀도 불균형에 따른 산화막·Cu 과연마",
        "fix": "Dummy Pattern 삽입 · Endpoint Detection 정밀 제어 · Slurry 선택비 개선",
        "impact": "배선 저항 편차 · 단락",
    },
]

DRAM_GLOSSARY: list[dict] = [
    {"term": "ISO / STI", "full": "Isolation / Shallow Trench Isolation", "desc": "Active 셀 사이를 산화막 트렌치로 파서 전기적으로 격리하는 소자 분리막."},
    {"term": "ACT", "full": "Active Region", "desc": "트랜지스터 채널과 소스/드레인이 만들어지는 대각선(~20°) 실리콘 섬 영역."},
    {"term": "6F²", "full": "6 Square Feature Size", "desc": "DRAM 1셀이 차지하는 표준 면적(폭 2F × 길이 3F). 4F²(VCT)가 차세대 목표."},
    {"term": "BG / BCAT", "full": "Buried Gate / Buried Channel Array Transistor", "desc": "게이트(워드라인)를 실리콘 기판 속에 매립해 단채널 효과와 기생용량을 줄인 구조."},
    {"term": "WL", "full": "Word Line", "desc": "셀 트랜지스터 게이트를 가로로 묶어 어떤 행(Row)을 열지 선택하는 제어선."},
    {"term": "BL / BLC (DC)", "full": "Bit Line / Direct Contact", "desc": "WL과 직교하며 셀 전하를 Sense Amp로 전달하는 배선(BL) 및 하부 Active 접속 플러그(BLC)."},
    {"term": "Air-Gap Spacer", "full": "Low-k Air-Gap Bit Line Spacer", "desc": "BL 양옆 절연막 대신 공기층(유전율 k≈1.0)을 넣어 BL 간 기생용량(C_BL)을 줄이는 기술."},
    {"term": "SNC", "full": "Storage Node Contact", "desc": "Active 양끝과 상부 커패시터를 연결하는 수직 콘택 플러그."},
    {"term": "SAC", "full": "Self-Aligned Contact", "desc": "BL 위 SiN Cap 식각 선택비를 이용해 오정렬(Misalign)에도 안전하게 SNC를 여는 기술."},
    {"term": "LP", "full": "Landing Pad", "desc": "대각선 Active의 SNC를 상부 벌집형 SN 커패시터 위치로 옮겨 주는 중간 금속 패드."},
    {"term": "SN", "full": "Storage Node (Bottom Electrode)", "desc": "전하(0/1)를 저장하는 초고종횡비(AR 60:1+) ALD TiN 하부 전극 기둥/실린더."},
    {"term": "HARC", "full": "High Aspect Ratio Contact Etch", "desc": "깊이÷폭 비율이 60:1 이상인 극한 수직 홀을 뚫는 플라즈마 식각 공정(LRCX 강점)."},
    {"term": "Supporter", "full": "SiN Mechanical Supporter Mesh", "desc": "Mold 제거 후 높은 SN 기둥이 쓰러지지(Leaning) 않도록 잡아주는 다층 SiN 버팀망."},
    {"term": "ZAZ (High-k)", "full": "ZrO₂ / Al₂O₃ / ZrO₂", "desc": "DRAM 커패시터 표준 고유전율 적층 유전막. 얇은 두께로 높은 정전용량(Cs)과 저누설 달성."},
    {"term": "Plate", "full": "Top Common Plate Electrode", "desc": "모든 SN 커패시터 위를 한 장으로 덮는 공통 상부 전극(TiN / SiGe)."},
    {"term": "MLC", "full": "Metal Line Contact", "desc": "커패시터 Plate 및 주변 회로를 상부 금속 배선(M0)에 연결하는 콘택 플러그."},
    {"term": "GIDL", "full": "Gate-Induced Drain Leakage", "desc": "게이트-드레인 고전계로 발생하는 누설전류. DRAM 리프레시 시간(tREF)을 깎아먹는 주범."},
    {"term": "Row Hammer", "full": "Disturbance Failure (RHH)", "desc": "특정 워드라인을 반복 호출할 때 인접 행 셀의 전하가 누설되어 비트가 뒤집히는 현상."},
    {"term": "TSV", "full": "Through-Silicon Via", "desc": "HBM처럼 여러 DRAM 다이를 수직 관통해 신호를 최단거리로 연결하는 구리 기둥."},
    {"term": "MR-MUF", "full": "Mass Reflow Molded Underfill", "desc": "SK하이닉스 HBM 핵심 패키징. 칩을 일괄 리플로우 접합 후 액상 봉지재로 빈틈없이 채워 방열·수율 우수."},
    {"term": "SNC1", "full": "Lower Storage Node Contact (Poly-Si / SiP)", "desc": "1b/1c nm DRAM에서 2단 분할한 하부 콘택. Active Si와 직접 닿아 저손상 접합·tREF 보호·금속 확산 차단 담당."},
    {"term": "SNC2", "full": "Upper Storage Node Contact (TiSi₂/TiN + W/Mo)", "desc": "SNC1 위에 오믹 실리사이드 계면 후 저저항 금속(W/Mo)을 채워 LP까지 연결하는 상부 SAC 콘택."},
    {"term": "BLC (BLC1/BLC2)", "full": "Bit Line Direct Contact (Split)", "desc": "Active 중앙과 BL을 연결하는 직결 콘택. 미세화 따라 하부 접합(BLC1)과 상부 저저항 접속(BLC2)으로 세분화."},
    {"term": "Mo / Ru 배선", "full": "Molybdenum / Ruthenium Interconnect", "desc": "텅스텐(W)의 선폭 축소 저항 급증(Barrier 두께 한계)을 대체하는 차세대 저저항 배선 금속."},
    {"term": "4F² VCT", "full": "Vertical Channel Transistor", "desc": "트랜지스터 채널을 수직으로 세워 6F² 대비 셀 면적을 ~33% 줄이는 차세대(1d nm 이후) DRAM 구조."},
    {"term": "3D DRAM", "full": "Stackable / Monolithic 3D DRAM", "desc": "3D NAND처럼 셀을 수직으로 쌓아 평면 미세화 한계를 돌파하려는 장기 차세대 메모리 아키텍처."},
    {"term": "Hybrid Bonding", "full": "Cu-to-Cu Direct Hybrid Bonding", "desc": "Micro-Bump 없이 구리와 절연막을 직접 접합해 HBM4/16H+의 적층 두께·발열·I/O 밀도를 획기적으로 개선하는 기술."},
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
      <div style="font-size:0.74rem; font-weight:700; color:#57534e; margin-bottom:8px;">🔄 DRAM 웨이퍼 제조 전체 흐름 (FEOL → MOL → CAP → BEOL → HBM)</div>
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
            f'<li style="margin-bottom:3px;">{sub}</li>' for sub in s["sub_steps"]
        )
        cards.append(
            f'<div class="glass-card" style="padding:16px 18px; border-left:4px solid {s["color"]}; margin-bottom:12px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:8px;">'
            f'<div>'
            f'<span style="font-size:0.68rem; font-weight:800; color:{s["color"]}; background:{s["color"]}14; padding:2px 8px; border-radius:999px; margin-right:6px;">STEP {s["step_no"]} · {s["phase"]}</span>'
            f'<span style="font-size:1.02rem; font-weight:800; color:#1c1917;">{s["code"]} — {s["title"]}</span>'
            f'</div>'
            f'<span style="font-size:0.72rem; font-weight:600; color:#57534e; background:rgba(28,25,23,0.05); padding:2px 9px; border-radius:6px;">{s["materials"]}</span>'
            f'</div>'
            f'<div style="font-size:0.80rem; color:#292524; margin-bottom:9px; padding:7px 11px; background:rgba(28,25,23,0.03); border-radius:8px;">💡 <b>핵심 의미:</b> {s["why_it_matters"]}</div>'
            f'<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:12px;">'
            f'<div>'
            f'<div style="font-size:0.72rem; font-weight:800; color:#57534e; margin-bottom:4px;">세부 단위공정 (Unit Flow)</div>'
            f'<ol style="margin:0 0 0 16px; padding:0; font-size:0.79rem; color:#292524; line-height:1.5;">{li_html}</ol>'
            f'</div>'
            f'<div style="display:flex; flex-direction:column; gap:7px;">'
            f'<div style="background:rgba(29,78,216,0.05); border:1px solid rgba(29,78,216,0.14); border-radius:8px; padding:8px 10px; font-size:0.78rem;">'
            f'<b style="color:#1e40af;">📏 핵심 관리 지표 (KPI)</b><br/><span style="color:#292524;">{s["key_metrics"]}</span>'
            f'</div>'
            f'<div style="background:rgba(185,28,28,0.05); border:1px solid rgba(185,28,28,0.14); border-radius:8px; padding:8px 10px; font-size:0.78rem;">'
            f'<b style="color:#b91c1c;">⚠️ 주요 불량 모드</b><br/><span style="color:#292524;">{s["defects"]}</span>'
            f'</div>'
            f'</div>'
            f'</div>'
            f'</div>'
        )
    return _compact("".join(cards))


def render_nextgen_roadmap_html() -> str:
    """Render 4-column next-generation DRAM & HBM technology roadmap cards."""
    cards_data = [
        ("1b / 1c nm (현재 주력)", "#1d4ed8", "6F² EUV · SNC1/SNC2", "EUV 레이어 확대 + 2단 분할 콘택(SNC1 Poly/SiP · SNC2 W/Mo) + Air-Gap 스페이서로 기생용량·누설 억제."),
        ("1d nm 이후 (차세대 평면)", "#7e22ce", "4F² VCT (수직 채널)", "평면 대각선 Active 대신 수직 채널 트랜지스터(VCT)로 전환해 셀 면적을 6F² → 4F²로 약 33% 축소."),
        ("장기 (3D 적층)", "#15803d", "3D DRAM (Monolithic)", "수직 수평 게이트/커패시터를 다층 적층(3D NAND 방식)해 노광·HARC 한계를 구조적으로 돌파."),
        ("HBM4 · 16H+ (패키징)", "#b45309", "2048-bit · Hybrid Bonding", "I/O 폭 2배 확장(1024→2048-bit), TSMC 로직 Base Die 협업, Advanced MR-MUF vs Cu Hybrid Bonding 경합."),
    ]
    cards = [
        f'<div style="background:#ffffff; border:1px solid {col}2e; border-top:3px solid {col}; border-radius:12px; padding:12px 13px;">'
        f'<div style="font-size:0.68rem; font-weight:800; color:{col}; letter-spacing:0.04em;">{era}</div>'
        f'<div style="font-size:0.90rem; font-weight:800; color:#1c1917; margin:3px 0 5px 0;">{title}</div>'
        f'<div style="font-size:0.76rem; color:#57534e; line-height:1.48;">{desc}</div>'
        f'</div>'
        for era, col, title, desc in cards_data
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:16px 18px; margin:14px 0;">
      <div style="font-weight:800; font-size:0.95rem; color:#1c1917; margin-bottom:10px;">🚀 차세대 DRAM · HBM 공정 로드맵 한눈에 보기</div>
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
            f'<td style="padding:9px 10px; color:#292524;">{d["cause"]}</td>'
            f'<td style="padding:9px 10px; color:#15803d; font-weight:600;">{d["fix"]}</td>'
            f'<td style="padding:9px 8px; color:#b91c1c; font-weight:700; white-space:nowrap;">{d["impact"]}</td>'
            f'</tr>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:18px 20px; margin:14px 0; overflow-x:auto;">
      <div style="font-weight:800; font-size:0.96rem; color:#1c1917; margin-bottom:10px;">⚠️ DRAM 수율 킬러 불량 · 대책 요약표</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.80rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.14); color:#78716c; font-size:0.73rem;">
            <th style="padding:8px 10px; text-align:left;">불량명</th>
            <th style="padding:8px 8px; text-align:center;">발생 단계</th>
            <th style="padding:8px 10px; text-align:left;">근본 원인</th>
            <th style="padding:8px 10px; text-align:left;">공정 대책</th>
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
        f'<div style="font-size:0.76rem; color:#57534e; line-height:1.45;">{g["desc"]}</div>'
        f'</div>'
        for g in items
    ]
    return _compact(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:9px; margin-top:8px;">
      {"".join(cards)}
    </div>
    """)
