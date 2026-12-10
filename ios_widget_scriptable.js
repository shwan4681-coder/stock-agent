// =====================================================================
// US Market Stock Agent — iPhone iOS Home & Lock Screen Widget (Scriptable)
// =====================================================================
// 사용법:
// 1. iPhone App Store에서 무료 앱 "Scriptable" 설치
// 2. 앱 우측 상단 "+" 누르고 아래 코드 전체 붙여넣기 (이름 예: StockAgent)
// 3. 필요하면 아래 DASHBOARD_FALLBACK_URL에 본인 Streamlit 대시보드 주소 입력
// 4. 아이폰 홈 화면 길게 누르기 -> "+" -> Scriptable -> 소형/중형/대형/잠금화면 위젯 선택
//    -> 위젯 길게 누르기 -> 위젯 편집 -> Script에서 방금 만든 스크립트 선택!
// =====================================================================

const FEED_URL =
  "https://raw.githubusercontent.com/shwan4681-coder/stock-agent/main/widget_signal.json";
const DASHBOARD_FALLBACK_URL = ""; // 예: "https://your-app.streamlit.app"

const fm = FileManager.local();
const cachePath = fm.joinPath(fm.documentsDirectory(), "stock_agent_widget_cache.json");

async function loadSignal() {
  try {
    const req = new Request(`${FEED_URL}?t=${Date.now()}`);
    req.timeoutInterval = 8;
    const data = await req.loadJSON();
    if (data && data.m1) {
      fm.writeString(cachePath, JSON.stringify(data));
      return { data, fromCache: false };
    }
  } catch (e) {
    // Fallback to cached snapshot on offline/timeout
  }
  if (fm.fileExists(cachePath)) {
    try {
      return { data: JSON.parse(fm.readString(cachePath)), fromCache: true };
    } catch (e) {}
  }
  return { data: null, fromCache: true };
}

function gradePalette(score) {
  if (score >= 85) return { accent: "#16a34a", bgTint: "#dcfce7", pillText: "#14532d", tag: "강력 매수" };
  if (score >= 68) return { accent: "#2563eb", bgTint: "#dbeafe", pillText: "#1e3a8a", tag: "매수 추천" };
  if (score >= 45) return { accent: "#d97706", bgTint: "#fef3c7", pillText: "#78350f", tag: "중립 관망" };
  if (score >= 25) return { accent: "#ea580c", bgTint: "#ffedd5", pillText: "#7c2d12", tag: "매수 주의" };
  return { accent: "#dc2626", bgTint: "#fee2e2", pillText: "#7f1d1d", tag: "매수 금지" };
}

function addSegmentedBar(parent, score, widthPx) {
  const segs = [
    { min: 0, max: 24, w: 25, c: "#dc2626" },
    { min: 25, max: 44, w: 20, c: "#ea580c" },
    { min: 45, max: 67, w: 23, c: "#d97706" },
    { min: 68, max: 84, w: 17, c: "#2563eb" },
    { min: 85, max: 100, w: 15, c: "#16a34a" },
  ];
  const bar = parent.addStack();
  bar.layoutHorizontally();
  bar.spacing = 2;
  bar.size = new Size(widthPx, 7);
  for (const s of segs) {
    const cell = bar.addStack();
    const w = Math.max(4, Math.round((widthPx - 8) * (s.w / 100)));
    const active = score >= s.min && score <= s.max;
    cell.size = new Size(w, 7);
    cell.backgroundColor = new Color(s.c, active ? 1.0 : 0.28);
    cell.cornerRadius = 3;
  }
}

function createErrorWidget(msg) {
  const w = new ListWidget();
  w.backgroundColor = new Color("#faf9f6");
  const t = w.addText("US Market Agent");
  t.font = Font.boldSystemFont(13);
  t.textColor = new Color("#1c1917");
  w.addSpacer(4);
  const sub = w.addText(msg);
  sub.font = Font.systemFont(11);
  sub.textColor = new Color("#78716c");
  return w;
}

function buildLockScreenWidget(data, family) {
  const w = new ListWidget();
  const score = data.m1.score;
  const pal = gradePalette(score);
  if (family === "accessoryCircular") {
    w.addAccessoryWidgetBackground = true;
    const s = w.addText(`${score}`);
    s.font = Font.boldRoundedSystemFont(20);
    s.centerAlignText();
    const g = w.addText("M1");
    g.font = Font.mediumSystemFont(10);
    g.centerAlignText();
    return w;
  }
  const t1 = w.addText(`M1 ${score}점 · ${pal.tag}`);
  t1.font = Font.boldSystemFont(13);
  const m = data.market;
  const t2 = w.addText(`공탐 ${m.fear_greed} · 나스닥 ${m.nasdaq_dd_pct}%`);
  t2.font = Font.systemFont(11);
  const t3 = w.addText(`반전 ${data.m1.reversal_pts}/20 · 독점 ${data.strong_buy_count}종목`);
  t3.font = Font.systemFont(11);
  return w;
}

function buildWidget(data, fromCache) {
  const family = config.widgetFamily || "medium";
  if (family === "accessoryCircular" || family === "accessoryRectangular" || family === "accessoryInline") {
    return buildLockScreenWidget(data, family);
  }

  const w = new ListWidget();
  const tapUrl = (data.dashboard_url && data.dashboard_url.trim()) || DASHBOARD_FALLBACK_URL;
  if (tapUrl) w.url = tapUrl;

  w.backgroundColor = new Color("#faf9f6");
  w.setPadding(14, 15, 13, 15);
  w.refreshAfterDate = new Date(Date.now() + 30 * 60 * 1000);

  const score = data.m1.score;
  const pal = gradePalette(score);
  const m = data.market;
  const fgColor = m.fear_greed <= 25 ? "#dc2626" : m.fear_greed <= 45 ? "#ea580c" : "#15803d";

  if (family === "small") {
    const hdr = w.addStack();
    hdr.layoutHorizontally();
    hdr.centerAlignContent();
    const k = hdr.addText("M1 매수지수");
    k.font = Font.semiboldSystemFont(11);
    k.textColor = new Color("#78716c");
    hdr.addSpacer();
    const dot = hdr.addText("●");
    dot.font = Font.boldSystemFont(10);
    dot.textColor = new Color(pal.accent);

    w.addSpacer(4);
    const scRow = w.addStack();
    scRow.layoutHorizontally();
    scRow.bottomAlignContent();
    const scTxt = scRow.addText(`${score}`);
    scTxt.font = Font.boldRoundedSystemFont(34);
    scTxt.textColor = new Color(pal.accent);
    const unit = scRow.addText("/100");
    unit.font = Font.mediumSystemFont(13);
    unit.textColor = new Color("#78716c");

    const badge = w.addStack();
    badge.backgroundColor = new Color(pal.bgTint);
    badge.cornerRadius = 6;
    badge.setPadding(2, 7, 2, 7);
    const bTxt = badge.addText(`${data.m1.grade}`);
    bTxt.font = Font.boldSystemFont(11);
    bTxt.textColor = new Color(pal.pillText);

    w.addSpacer(6);
    addSegmentedBar(w, score, 126);
    w.addSpacer(6);

    const r1 = w.addText(`공탐 ${m.fear_greed} · 낙폭 ${m.nasdaq_dd_pct}%`);
    r1.font = Font.mediumSystemFont(10.5);
    r1.textColor = new Color("#44403c");
    const r2 = w.addText(`반전 ${data.m1.reversal_label} (${data.m1.reversal_pts}점)`);
    r2.font = Font.mediumSystemFont(10);
    r2.textColor = new Color("#15803d");
    r2.lineLimit = 1;
    const r3 = w.addText(`👑 독점 강력매수 ${data.strong_buy_count}종목`);
    r3.font = Font.semiboldSystemFont(10);
    r3.textColor = new Color("#1c1917");
    return w;
  }

  // Medium & Large layout
  const main = w.addStack();
  main.layoutHorizontally();
  main.spacing = 12;

  // Left Column: M1 Score + Core Market Stats
  const left = main.addStack();
  left.layoutVertically();
  left.size = new Size(146, 0);

  const lHdr = left.addText("US M1 매수지수");
  lHdr.font = Font.boldSystemFont(10.5);
  lHdr.textColor = new Color("#78716c");

  const scRow = left.addStack();
  scRow.layoutHorizontally();
  scRow.bottomAlignContent();
  const scTxt = scRow.addText(`${score}`);
  scTxt.font = Font.boldRoundedSystemFont(34);
  scTxt.textColor = new Color(pal.accent);
  const unitTxt = scRow.addText("/100");
  unitTxt.font = Font.mediumSystemFont(12);
  unitTxt.textColor = new Color("#78716c");

  const gBadge = left.addStack();
  gBadge.backgroundColor = new Color(pal.bgTint);
  gBadge.cornerRadius = 6;
  gBadge.setPadding(2, 7, 2, 7);
  const gTxt = gBadge.addText(data.m1.grade);
  gTxt.font = Font.boldSystemFont(11);
  gTxt.textColor = new Color(pal.pillText);

  left.addSpacer(6);
  addSegmentedBar(left, score, 138);
  left.addSpacer(6);

  const stat1 = left.addText(`공탐 ${m.fear_greed} (${m.fear_greed_label})`);
  stat1.font = Font.semiboldSystemFont(10.5);
  stat1.textColor = new Color(fgColor);

  const stat2 = left.addText(`NQ ${m.nasdaq_dd_pct}% · RSI ${m.nasdaq_rsi ?? "-"}`);
  stat2.font = Font.mediumSystemFont(10);
  stat2.textColor = new Color("#44403c");

  const stat3 = left.addText(`반전 ${data.m1.reversal_label} (${data.m1.reversal_pts}/20)`);
  stat3.font = Font.semiboldSystemFont(10);
  stat3.textColor = new Color(data.m1.reversal_pts >= 13 ? "#15803d" : "#78716c");
  stat3.lineLimit = 1;

  // Vertical Divider
  const div = main.addStack();
  div.size = new Size(1, family === "large" ? 280 : 122);
  div.backgroundColor = new Color("#e7e5e4");

  // Right Column: Top Strong-Buy Monopoly Picks
  const right = main.addStack();
  right.layoutVertically();

  const rHdr = right.addStack();
  rHdr.layoutHorizontally();
  rHdr.centerAlignContent();
  const rTitle = rHdr.addText(`👑 강력매수 독점주 (${data.strong_buy_count})`);
  rTitle.font = Font.boldSystemFont(11);
  rTitle.textColor = new Color("#1c1917");
  rHdr.addSpacer();

  right.addSpacer(5);
  const maxShow = family === "large" ? 7 : 4;
  const picks = (data.strong_buy_top || []).slice(0, maxShow);
  if (picks.length === 0) {
    const empty = right.addText("현재 강력 매수 기준 충족 종목 없음");
    empty.font = Font.systemFont(10.5);
    empty.textColor = new Color("#78716c");
  } else {
    for (const p of picks) {
      const row = right.addStack();
      row.layoutHorizontally();
      row.centerAlignContent();
      const sym = row.addText(p.sym);
      sym.font = Font.boldSystemFont(11.5);
      sym.textColor = new Color("#1c1917");
      row.addSpacer(4);
      const px = row.addText(`$${p.price}`);
      px.font = Font.mediumSystemFont(10.5);
      px.textColor = new Color("#57534e");
      row.addSpacer();
      const dd = row.addText(`${p.dd_pct}%`);
      dd.font = Font.boldSystemFont(10.5);
      dd.textColor = new Color("#15803d");
      right.addSpacer(4);
    }
  }

  // In Large widget, also show all 5 M1 pillar scores
  if (family === "large" && data.m1.items) {
    right.addSpacer(8);
    const pTitle = right.addText("📊 M1 5대 지표 세부 점수");
    pTitle.font = Font.boldSystemFont(11);
    pTitle.textColor = new Color("#1c1917");
    right.addSpacer(4);
    for (const it of data.m1.items) {
      const pr = right.addStack();
      pr.layoutHorizontally();
      const lb = pr.addText(`${it.met ? "✅" : "•"} ${it.label} (${it.val})`);
      lb.font = Font.systemFont(10.5);
      lb.textColor = new Color("#44403c");
      lb.lineLimit = 1;
      pr.addSpacer();
      const sc = pr.addText(`${it.pts}/${it.max}`);
      sc.font = Font.boldSystemFont(10.5);
      sc.textColor = new Color(it.met ? "#15803d" : "#57534e");
      right.addSpacer(2);
    }
  }

  right.addSpacer();
  const timeRow = right.addStack();
  timeRow.layoutHorizontally();
  timeRow.addSpacer();
  const stamp = timeRow.addText(`${data.updated_kst}${fromCache ? " (캐시)" : ""}`);
  stamp.font = Font.systemFont(9);
  stamp.textColor = new Color("#a8a29e");

  return w;
}

const { data, fromCache } = await loadSignal();
const widget = data ? buildWidget(data, fromCache) : createErrorWidget("신호 데이터를 불러오지 못했습니다.");

if (config.runsInWidget) {
  Script.setWidget(widget);
} else {
  await widget.presentMedium();
}
Script.complete();
