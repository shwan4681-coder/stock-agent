"""사이트 전체를 DAILY 화면과 같은 모습으로 맞추는 공통 테마.

각 탭의 내용·숫자·배치는 건드리지 않고 이미 그려진 화면 위에 겉모습만 덧입힌다.
되돌리려면 app.py에서 THEME_CSS를 넣는 한 줄만 지우면 된다.
"""

from __future__ import annotations

THEME_REV = "th1_daily_everywhere"

THEME_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Jua&display=swap');
:root { --dy-ink:#231f1b; --dy-card:#fff3d1; --dy-hot:#ffe7a8; --dy-sub:#57503f; --dy-font:'Jua','Pretendard','Noto Sans KR',sans-serif; --dy-r1:16px 12px 18px 11px; --dy-r2:11px 14px 10px 13px; --dy-sh:4px 4px 0 rgba(35,31,27,0.13); }

/* 1. 글자: 제목·버튼·큰 숫자만 둥근 글씨. 긴 설명과 작은 글씨는 읽기 쉬운 기존 글씨 그대로 */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
.stApp .section-title, .stApp .section-title *, .stApp .hero-title, .stApp .card-kicker > span:first-child, .stApp .card-price,
.stApp .osc-title, .stApp .osc-val, .stApp .dd-val, .stApp .agent-stance,
.stApp [data-testid="stButtonGroup"] button p, .stApp [data-testid="stButton"] button p, .stApp [data-testid="stDownloadButton"] button p,
.stApp .stTabs [role="tab"] p, .stApp [data-testid="stExpander"] summary p, .stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricLabel"] p,
.stApp .glass-card [style*="font-weight: 7"]:not([style*="font-size: 0.6"]):not([style*="font-size: 0.7"]),
.stApp .glass-card [style*="font-weight: 8"]:not([style*="font-size: 0.6"]):not([style*="font-size: 0.7"]) {
  font-family:var(--dy-font) !important; font-weight:400 !important; letter-spacing:0 !important;
}
.stApp .section-title { display:table; font-size:22px !important; color:var(--dy-ink) !important; padding:0 8px 2px 4px; margin:26px 0 14px !important; background:linear-gradient(#ffd966,#ffd966) 0 100% / 100% 10px no-repeat; }
.stApp [style*="color: rgb(120, 113, 108)"], .stApp .meta-sub, .stApp .osc-scale { color:#5f5748 !important; }

/* 2. 바깥 카드: 노란 종이 + 굵은 테두리 */
.stApp .glass-card, .stApp .osc-card, .stApp .agent-panel, .stApp .hero-wrap, .stApp div[data-testid="stPlotlyChart"] {
  background:var(--dy-card) !important; border:3px solid var(--dy-ink) !important; border-radius:var(--dy-r1) !important; box-shadow:var(--dy-sh) !important;
}
.stApp .card-kicker { font-size:16.5px !important; color:var(--dy-ink) !important; border-bottom:3px solid var(--dy-ink); padding-bottom:7px; margin-bottom:10px; gap:8px; word-break:keep-all; }
.stApp .ticker-badge { background:rgba(35,31,27,0.08) !important; color:var(--dy-sub) !important; white-space:nowrap; flex-shrink:0; }

/* 3. 안쪽 칸: 흰 종이 */
.stApp .dd-box, .stApp .signal-item,
.stApp .glass-card div[style*="background: rgb(242, 239, 233)"], .stApp .glass-card div[style*="background: rgb(245, 242, 235)"],
.stApp .glass-card div[style*="background: rgb(245, 242, 236)"], .stApp .glass-card div[style*="background: rgb(250, 249, 246)"]:not([style*="50%"]) { background:#fff !important; }
.stApp .dd-box, .stApp .signal-item,
.stApp .glass-card div[style*="border-radius: 9px"][style*="background"], .stApp .glass-card div[style*="border-radius: 10px"][style*="background"],
.stApp .glass-card div[style*="border-radius: 11px"][style*="background"], .stApp .glass-card div[style*="border-radius: 12px"][style*="background"],
.stApp .glass-card div[style*="border-radius: 13px"][style*="background"], .stApp .glass-card div[style*="border-radius: 14px"][style*="background"],
.stApp .glass-card div[style*="border-radius: 15px"][style*="background"], .stApp .glass-card div[style*="border-radius: 16px"][style*="background"] {
  border:2px solid var(--dy-ink) !important; border-radius:var(--dy-r2) !important; word-break:keep-all;
}
/* 카드 묶음 밖에 홀로 놓인 흰 글상자 (시황 브리핑 등) */
.stApp [data-testid="stMarkdownContainer"] > div[style*="background: rgb(250, 249, 246)"],
.stApp [data-testid="stMarkdownContainer"] > div[style*="background: rgb(255, 255, 255)"],
.stApp [data-testid="stMarkdownContainer"] > div[style*="background: rgb(245, 242, 236)"] {
  background:#fff !important; border:3px solid var(--dy-ink) !important; border-radius:var(--dy-r1) !important; box-shadow:var(--dy-sh) !important;
}

/* 4. 맨 위 머리글: 검은 판 → 노란 판 */
.stApp .hero-wrap { padding:16px 20px !important; }
.stApp .hero-wrap * { color:var(--dy-ink) !important; }
.stApp .hero-title { font-size:26px !important; }
.stApp .hero-sub, .stApp .hero-sub * { color:var(--dy-sub) !important; }
.stApp .hero-wrap [style*="uppercase"] { color:#96560f !important; letter-spacing:0.05em !important; }
.stApp .live-pill, .stApp .hero-wrap div[style*="background"][style*="border-radius"], .stApp .hero-wrap span[style*="background"][style*="border-radius"] { background:#fff !important; border:2px solid var(--dy-ink) !important; }
.stApp .pulse-dot { background:#1fa463 !important; border:0 !important; }

/* 5. 표 */
.stApp [data-testid="stMarkdownContainer"] table:not(.yr-tbl) { background:#fff !important; border:2px solid var(--dy-ink); }
.stApp [data-testid="stMarkdownContainer"] table:not(.yr-tbl) th { background:#26231f !important; color:#fff !important; font-family:var(--dy-font) !important; font-weight:400 !important; }
.stApp [data-testid="stMarkdownContainer"] table:not(.yr-tbl) th * { color:#fff !important; }
.stApp [data-testid="stMarkdownContainer"] table:not(.yr-tbl) td { border:1px solid #cfc5b0 !important; }
.stApp [data-testid="stDataFrame"] { border:2px solid var(--dy-ink); border-radius:var(--dy-r2); overflow:hidden; background:#fff; }

/* 6. 차트: 노란 액자 안에 흰 종이 */
.stApp div[data-testid="stPlotlyChart"] { padding:12px !important; }
.stApp [data-testid="stPlotlyChart"] .js-plotly-plot { background:#fff; border-radius:10px; overflow:hidden; }
.stApp [data-testid="stPlotlyChart"] .main-svg:first-of-type { background:#fff !important; }
.stApp [data-testid="stPlotlyChart"] .bglayer .bg { fill:#fff !important; }

/* 7. 메뉴와 탭 */
.stApp div[data-testid="stButtonGroup"], .stApp .stTabs [role="tablist"] { background:#fff !important; border:3px solid var(--dy-ink) !important; border-radius:16px 13px 17px 12px !important; box-shadow:var(--dy-sh); }
.stApp div[data-testid="stButtonGroup"] button { flex:1 1 auto !important; padding:0 6px !important; border-radius:10px 12px 9px 11px !important; color:var(--dy-sub) !important; }
.stApp div[data-testid="stButtonGroup"] button p { font-size:15.5px !important; }
.stApp div[data-testid="stButtonGroup"] button div, .stApp div[data-testid="stButtonGroup"] button p { overflow:visible !important; text-overflow:clip !important; }
.stApp .stTabs [role="tablist"] { display:flex; gap:5px; padding:5px; margin-bottom:12px; overflow-x:auto; }
.stApp .stTabs [role="tab"] { flex:1 0 auto; justify-content:center; height:38px; padding:0 12px !important; border:0 !important; border-radius:10px 12px 9px 11px !important; color:var(--dy-sub) !important; }
.stApp .stTabs .react-aria-SelectionIndicator { display:none !important; }
.stApp div[data-testid="stButtonGroup"] button:hover, .stApp .stTabs [role="tab"]:hover { background:var(--dy-hot) !important; color:var(--dy-ink) !important; }
.stApp div[data-testid="stButtonGroup"] button[aria-checked="true"], .stApp div[data-testid="stButtonGroup"] button[aria-pressed="true"],
.stApp .stTabs [role="tab"][aria-selected="true"] { background:var(--dy-ink) !important; color:#fff !important; box-shadow:none !important; }

/* 8. 버튼·입력칸·펼침 상자·알림 */
.stApp [data-testid="stButton"] button, .stApp [data-testid="stDownloadButton"] button, .stApp [data-testid="stLinkButton"] a { background:#fff; color:var(--dy-ink); border:2px solid var(--dy-ink); border-radius:var(--dy-r2); box-shadow:2px 2px 0 rgba(35,31,27,0.16); }
.stApp [data-testid="stButton"] button:hover, .stApp [data-testid="stDownloadButton"] button:hover, .stApp [data-testid="stLinkButton"] a:hover { background:var(--dy-hot); color:var(--dy-ink); border-color:var(--dy-ink); }
.stApp [data-testid="stButton"] button[kind="primary"] { background:var(--dy-ink); color:#fff; }
.stApp [data-testid="stButton"] button:focus-visible, .stApp div[data-testid="stButtonGroup"] button:focus-visible { outline:3px solid #3467eb !important; }
.stApp [data-testid="stSelectbox"] .react-aria-ComboBox > [role="group"], .stApp [data-testid="stMultiSelect"] .react-aria-ComboBox > [role="group"],
.stApp [data-testid="stTextInput"] [data-baseweb="input"], .stApp [data-testid="stTextInputRootElement"], .stApp [data-testid="stNumberInputContainer"] { background:#fff !important; border:2px solid var(--dy-ink) !important; border-radius:var(--dy-r2) !important; }
.stApp [data-testid="stExpander"] details { background:#fff !important; border:2px solid var(--dy-ink) !important; border-radius:var(--dy-r2) !important; overflow:hidden; }
.stApp [data-testid="stExpander"] summary:hover { background:var(--dy-hot) !important; color:var(--dy-ink) !important; }
.stApp [data-testid="stAlertContainer"] { border:2px solid var(--dy-ink) !important; border-radius:var(--dy-r2) !important; }

@media (max-width:768px) {
  .stApp div[data-testid="stButtonGroup"] button { flex:1 1 calc(25% - 6px) !important; min-width:max-content !important; padding:0 3px !important; }
  .stApp div[data-testid="stButtonGroup"] button p { font-size:13px !important; }
  .stApp .section-title { font-size:19px !important; }
  .stApp .hero-title { font-size:21px !important; }
  .stApp .glass-card, .stApp .agent-panel, .stApp .osc-card { padding:14px 13px !important; }
}
</style>
"""
