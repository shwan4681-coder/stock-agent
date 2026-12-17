// =====================================================================
// US Market Stock Agent — Real-Time iPhone iOS Widget (Scriptable)
// =====================================================================
// 특징:
// - 아이폰이 위젯 새로고침 시마다 Yahoo Finance + CNN 공탐지수를 직접 0.8초 만에
//   실시간 계산하여 웹 대시보드와 100% 동일한 M1 지수를 표시합니다! (GitHub 지연 영향 X)
// - 독점주 30 강력매수 TOP 종목은 GitHub widget_signal.json에서 자동 연동됩니다.
//
// 설치 방법:
// 1. iPhone App Store에서 무료 앱 "Scriptable" 설치
// 2. "+" 눌러 아래 코드 전체 붙여넣기 -> 저장 (예: StockAgent)
// 3. 홈 화면 길게 누르기 -> "+" -> Scriptable 위젯(소형/중형/대형/잠금화면) 추가
//    -> 위젯 길게 누르기 -> 위젯 편집 -> Script에서 방금 만든 스크립트 선택
// =====================================================================

const FEED_URL =
  "https://raw.githubusercontent.com/shwan4681-coder/stock-agent/main/widget_signal.json";
const DASHBOARD_FALLBACK_URL = "https://stock-agent-seokhwan.streamlit.app/";
const UA =
  "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1";

function lerpScore(val, bestVal, worstVal, maxPts) {
  if (val == null || Number.isNaN(val)) return Math.floor(maxPts / 2);
  if (worstVal === bestVal) return 0;
  let ratio;
  if (bestVal < worstVal) {
    if (val <= bestVal) return maxPts;
    if (val >= worstVal) return 0;
    ratio = (worstVal - val) / (worstVal - bestVal);
  } else {
    if (val >= bestVal) return maxPts;
    if (val <= worstVal) return 0;
    ratio = (val - worstVal) / (bestVal - worstVal);
  }
  return Math.max(0, Math.min(maxPts - 1, Math.floor(ratio * maxPts)));
}

function bankersRound(x) {
  const f = Math.floor(x);
  const diff = x - f;
  if (Math.abs(diff - 0.5) < 1e-9) return f % 2 === 0 ? f : f + 1;
  return Math.round(x);
}

function parseYahooBars(json) {
  const res = json && json.chart && json.chart.result && json.chart.result[0];
  if (!res || !res.timestamp || !res.indicators || !res.indicators.quote) return [];
  const ts = res.timestamp;
  const q = res.indicators.quote[0];
  const gmtoffset = (res.meta && typeof res.meta.gmtoffset === "number") ? res.meta.gmtoffset : -18000;
  const bars = [];
  for (let i = 0; i < ts.length; i++) {
    const c = q.close && q.close[i];
    if (c == null || Number.isNaN(c)) continue;
    const h = (q.high && q.high[i] != null) ? q.high[i] : c;
    const l = (q.low && q.low[i] != null) ? q.low[i] : c;
    const v = (q.volume && q.volume[i] != null) ? q.volume[i] : 0;
    const dStr = new Date((ts[i] + gmtoffset) * 1000).toISOString().slice(0, 10);
    bars.push({ date: dStr, high: h, low: l, close: c, volume: v });
  }
  return bars;
}

function computeRsiSeries(closes, period = 14) {
  const n = closes.length;
  const out = new Array(n).fill(null);
  if (n <= period) return out;
  const alpha = 1.0 / period;
  let avgG = 0.0;
  let avgL = 0.0;
  for (let i = 1; i < n; i++) {
    const d = closes[i] - closes[i - 1];
    const g = d > 0 ? d : 0.0;
    const l = d < 0 ? -d : 0.0;
    if (i === 1) {
      avgG = g;
      avgL = l;
    } else {
      avgG = alpha * g + (1.0 - alpha) * avgG;
      avgL = alpha * l + (1.0 - alpha) * avgL;
    }
    if (i >= period) {
      if (avgL === 0.0) out[i] = avgG > 0.0 ? 100.0 : 50.0;
      else out[i] = 100.0 - 100.0 / (1.0 + avgG / avgL);
    }
  }
  return out;
}

function computeMfiSeries(bars, period = 14) {
  const n = bars.length;
  const out = new Array(n).fill(null);
  if (n <= period) return out;
  const tp = bars.map((b) => (b.high + b.low + b.close) / 3.0);
  const pos = new Array(n).fill(0.0);
  const neg = new Array(n).fill(0.0);
  for (let i = 1; i < n; i++) {
    const rmf = tp[i] * (bars[i].volume || 0.0);
    if (tp[i] > tp[i - 1]) pos[i] = rmf;
    else if (tp[i] < tp[i - 1]) neg[i] = rmf;
  }
  for (let i = period; i < n; i++) {
    let pSum = 0.0;
    let nSum = 0.0;
    for (let j = i - period + 1; j <= i; j++) {
      pSum += pos[j];
      nSum += neg[j];
    }
    if (nSum === 0.0) out[i] = pSum > 0.0 ? 100.0 : 50.0;
    else out[i] = 100.0 - 100.0 / (1.0 + pSum / nSum);
  }
  return out;
}

function computeFtdActive(bars, minDd = -8.0, minGain = 1.5, win = 12) {
  const n = bars.length;
  if (n < 60) return false;
  const ftd = new Array(n).fill(false);
  let daysSinceLow = 999;
  let lowRef = NaN;
  for (let i = 60; i < n; i++) {
    let h1y = -Infinity;
    for (let j = Math.max(0, i - 251); j <= i; j++) h1y = Math.max(h1y, bars[j].high);
    let minLow20 = Infinity;
    for (let j = Math.max(0, i - 19); j <= i; j++) minLow20 = Math.min(minLow20, bars[j].low);
    const dd1y = h1y > 0 ? (bars[i].low / h1y - 1.0) * 100.0 : 0.0;
    const isNew20 = bars[i].low <= minLow20;

    if (isNew20 && dd1y <= minDd) {
      daysSinceLow = 0;
      lowRef = bars[i].low;
    } else {
      daysSinceLow += 1;
      if (!Number.isNaN(lowRef) && bars[i].close < lowRef) {
        daysSinceLow = 0;
        lowRef = bars[i].low;
      }
    }

    let minDd20 = Infinity;
    for (let j = Math.max(0, i - 19); j <= i; j++) {
      let hj = -Infinity;
      for (let k = Math.max(0, j - 251); k <= j; k++) hj = Math.max(hj, bars[k].high);
      const dj = hj > 0 ? (bars[j].low / hj - 1.0) * 100.0 : 0.0;
      minDd20 = Math.min(minDd20, dj);
    }
    const pct1 = bars[i - 1].close > 0 ? (bars[i].close / bars[i - 1].close - 1.0) * 100.0 : 0.0;
    const volUp = bars[i].volume > bars[i - 1].volume;
    if (daysSinceLow >= 4 && daysSinceLow <= 10 && minDd20 <= minDd && pct1 >= minGain && volUp) {
      ftd[i] = true;
      daysSinceLow = 999;
    }
  }
  for (let i = Math.max(0, n - win); i < n; i++) if (ftd[i]) return true;
  return false;
}

function computeRsiTurnActive(rsiArr, minRsi = 30.0, bounce = 4.0, maxRsi = 48.0, turnWin = 5) {
  const n = rsiArr.length;
  for (let i = Math.max(12, n - turnWin); i < n; i++) {
    const rNow = rsiArr[i];
    if (rNow == null) continue;
    let rMin12 = Infinity;
    for (let j = i - 11; j <= i; j++) if (rsiArr[j] != null) rMin12 = Math.min(rMin12, rsiArr[j]);
    if (rMin12 <= minRsi && rNow >= rMin12 + bounce && rNow <= maxRsi) return true;
  }
  return false;
}

function alignRatio(numBars, denBars) {
  if (!numBars.length || !denBars.length) return [];
  const denMap = {};
  for (const b of denBars) denMap[b.date] = b.close;
  let lastDen = null;
  const out = [];
  for (const b of numBars) {
    if (denMap[b.date] != null) lastDen = denMap[b.date];
    if (lastDen && lastDen > 0) out.push(b.close / lastDen);
  }
  return out;
}

function krFearLabel(score, rating) {
  const r = String(rating || "").toLowerCase();
  if (r.includes("extreme fear") || score < 25) return "극단적 공포";
  if (r.includes("fear") || score < 45) return "공포";
  if (r.includes("extreme greed") || score > 75) return "극단적 탐욕";
  if (r.includes("greed") || score > 55) return "탐욕";
  return "중립";
}

function nowKstLabel() {
  const kst = new Date(Date.now() + 9 * 3600 * 1000);
  const mm = String(kst.getUTCMonth() + 1).padStart(2, "0");
  const dd = String(kst.getUTCDate()).padStart(2, "0");
  const hh = String(kst.getUTCHours()).padStart(2, "0");
  const mi = String(kst.getUTCMinutes()).padStart(2, "0");
  return `${mm}/${dd} ${hh}:${mi} KST`;
}

function computeLiveFromFeeds(nqJson, spJson, vixJson, vix3mJson, hygJson, iefJson, cnnJson, fallbackJson) {
  const base = fallbackJson ? JSON.parse(JSON.stringify(fallbackJson)) : null;
  const nqBars = parseYahooBars(nqJson);
  if (nqBars.length < 200) return base ? { data: base, isLive: false } : null;

  const spBars = parseYahooBars(spJson);
  const vixBars = parseYahooBars(vixJson);
  const vix3mBars = parseYahooBars(vix3mJson);
  const hygBars = parseYahooBars(hygJson);
  const iefBars = parseYahooBars(iefJson);

  const closes = nqBars.map((b) => b.close);
  const n = nqBars.length;
  const lastClose = closes[n - 1];
  const prevClose = n >= 2 ? closes[n - 2] : lastClose;
  const chgPct = prevClose > 0 ? ((lastClose - prevClose) / prevClose) * 100.0 : 0.0;
  let athHigh = -Infinity;
  for (const b of nqBars) athHigh = Math.max(athHigh, b.high);
  const ddPct = athHigh > 0 ? (lastClose / athHigh - 1.0) * 100.0 : 0.0;
  let ma200Sum = 0.0;
  for (let i = n - 200; i < n; i++) ma200Sum += closes[i];
  const ma200 = ma200Sum / 200.0;
  const disp200 = ma200 > 0 ? (lastClose / ma200 - 1.0) * 100.0 : 0.0;

  const rsiArr = computeRsiSeries(closes, 14);
  const mfiArr = computeMfiSeries(nqBars, 14);
  const rsiNow = rsiArr[n - 1];
  const mfiNow = mfiArr[n - 1];

  // CNN Fear & Greed (or VIX fallback)
  let fgVal = null;
  let fgRating = "";
  if (cnnJson && cnnJson.fear_and_greed && cnnJson.fear_and_greed.score != null) {
    fgVal = Number(cnnJson.fear_and_greed.score);
    fgRating = String(cnnJson.fear_and_greed.rating || "");
  } else if (vixBars.length > 0) {
    const vixNow = vixBars[vixBars.length - 1].close;
    fgVal = Math.max(5.0, Math.min(90.0, 95.0 - vixNow * 2.4));
  } else if (base && base.market) {
    fgVal = Number(base.market.fear_greed);
    fgRating = base.market.fear_greed_label;
  }

  // Reversal pillars
  const ftdActive = computeFtdActive(nqBars, -8.0, 1.5, 12);
  const rsiTurnActive = computeRsiTurnActive(rsiArr, 30.0, 4.0, 48.0, 5);
  const vr = alignRatio(vixBars, vix3mBars);
  let vixUnwind105 = false;
  let vixUnwind103 = false;
  let vixPanic = false;
  if (vr.length > 0) {
    const vrNow = vr[vr.length - 1];
    const vr12Max = Math.max(...vr.slice(-12));
    vixUnwind105 = vr12Max >= 1.05 && vrNow < 1.0;
    vixUnwind103 = vr12Max >= 1.03 && vrNow < 1.0;
    vixPanic = vrNow >= 1.03;
  }
  const hi = alignRatio(hygBars, iefBars);
  let hygOk = false;
  if (hi.length >= 20) {
    const hiNow = hi[hi.length - 1];
    const ma20Hi = hi.slice(-20).reduce((a, b) => a + b, 0) / 20.0;
    const hi5d = hi.length >= 6 ? (hiNow / hi[hi.length - 6] - 1.0) * 100.0 : 0.0;
    hygOk = hiNow >= ma20Hi || hi5d >= 0.25;
  }

  let revPts = 0;
  let revLbl = "반전 대기";
  if (vixUnwind105) { revPts = 20; revLbl = "VIX 1.05 해소"; }
  else if (vixUnwind103) { revPts = 18; revLbl = "VIX 1.03 해소"; }
  else if (ftdActive) { revPts = 17; revLbl = "오닐 FTD 확인"; }
  else if (rsiTurnActive) { revPts = 13; revLbl = "RSI 반등확인"; }
  else if (vixPanic) { revPts = 8; revLbl = "VIX 패닉진입"; }
  else if (hygOk) { revPts = 5; revLbl = "신용안정(HYG)"; }

  const fgPts = lerpScore(fgVal, 15.0, 80.0, 20);
  const rsiPts = lerpScore(rsiNow, 30.0, 72.0, 20);
  const mfiPts = mfiNow != null ? lerpScore(mfiNow, 22.0, 80.0, 20) : rsiPts;
  const rmPts = bankersRound((rsiPts + mfiPts) / 2.0);
  const vixNow = vixBars.length > 0 ? vixBars[vixBars.length - 1].close : null;
  const vrNow = vr.length > 0 ? vr[vr.length - 1] : null;
  const volPts = vixNow != null ? lerpScore(vixNow, 32.0, 14.0, 10) : 5;
  const vrPts = vrNow != null ? lerpScore(vrNow, 1.05, 0.85, 10) : 5;
  const vixPts = volPts + vrPts;
  const dd20 = lerpScore(ddPct, -20.0, -1.0, 20);
  const disp20 = lerpScore(disp200, -12.0, 8.0, 20);
  const valPts = bankersRound((dd20 + disp20) / 2.0);
  const total = Math.max(0, Math.min(100, fgPts + rmPts + vixPts + valPts + revPts));

  let grade = "🔴 매수 금지", enGrade = "DO NOT BUY", color = "#b91c1c";
  if (total >= 85) { grade = "🟢 강력 매수"; enGrade = "STRONG BUY"; color = "#15803d"; }
  else if (total >= 68) { grade = "🔵 매수 추천"; enGrade = "BUY"; color = "#1d4ed8"; }
  else if (total >= 45) { grade = "🟡 중립 · 관망"; enGrade = "NEUTRAL"; color = "#b45309"; }
  else if (total >= 25) { grade = "🟠 매수 주의"; enGrade = "CAUTION"; color = "#c2410c"; }

  const rmVal = (rsiNow != null && mfiNow != null) ? `${rsiNow.toFixed(1)}/${mfiNow.toFixed(1)}` : (rsiNow != null ? rsiNow.toFixed(1) : "N/A");
  const vixValTxt = (vixNow != null && vrNow != null) ? `${vixNow.toFixed(1)}/${vrNow.toFixed(2)}` : (vixNow != null ? vixNow.toFixed(1) : "N/A");
  const items = [
    { label: "공탐", val: fgVal.toFixed(1), pts: fgPts, max: 20, met: fgVal <= 15.0 },
    { label: "RSI·MFI", val: rmVal, pts: rmPts, max: 20, met: rsiNow != null && rsiNow <= 30.0 && mfiNow != null && mfiNow <= 22.0 },
    { label: "VIX·3M", val: vixValTxt, pts: vixPts, max: 20, met: vixNow != null && vixNow >= 32.0 && vrNow != null && vrNow >= 1.05 },
    { label: "낙폭·200", val: `${ddPct.toFixed(1)}% / ${disp200 >= 0 ? "+" : ""}${disp200.toFixed(1)}%`, pts: valPts, max: 20, met: ddPct <= -20.0 && disp200 <= -12.0 },
    { label: "반전확인", val: revLbl, pts: revPts, max: 20, met: revPts >= 13 },
  ];
  const metCount = items.filter((x) => x.met).length;

  let spPrice = base && base.market ? base.market.sp500_price : null;
  let spDd = base && base.market ? base.market.sp500_dd_pct : null;
  if (spBars.length > 0) {
    spPrice = Math.round(spBars[spBars.length - 1].close * 100) / 100;
    let spAth = -Infinity;
    for (const b of spBars) spAth = Math.max(spAth, b.high);
    spDd = Math.round((spPrice / spAth - 1.0) * 1000) / 10;
  }

  return {
    isLive: true,
    data: {
      updated_kst: nowKstLabel(),
      m1: {
        score: total,
        grade,
        en_grade: enGrade,
        color,
        met_count: metCount,
        total_pillars: 5,
        market_strong: total >= 85,
        reversal_label: revLbl,
        reversal_pts: revPts,
        items,
      },
      market: {
        fear_greed: Math.round(fgVal * 10) / 10,
        fear_greed_label: krFearLabel(fgVal, fgRating),
        extreme_fear: fgVal <= 25.0 || fgRating.toLowerCase().includes("extreme fear"),
        nasdaq_price: Math.round(lastClose * 100) / 100,
        nasdaq_chg_pct: Math.round(chgPct * 100) / 100,
        nasdaq_dd_pct: Math.round(ddPct * 10) / 10,
        nasdaq_rsi: rsiNow != null ? Math.round(rsiNow * 10) / 10 : null,
        nasdaq_mfi: mfiNow != null ? Math.round(mfiNow * 10) / 10 : null,
        nasdaq_disp200_pct: Math.round(disp200 * 10) / 10,
        sp500_price: spPrice,
        sp500_dd_pct: spDd,
      },
      strong_buy_count: base ? base.strong_buy_count : 0,
      strong_buy_top: base ? base.strong_buy_top : [],
      dashboard_url: (base && base.dashboard_url) || DASHBOARD_FALLBACK_URL,
    },
  };
}

async function fetchJsonSafe(url, headers = null, timeoutSec = 7) {
  try {
    const req = new Request(url);
    req.timeoutInterval = timeoutSec;
    req.headers = headers || { "User-Agent": UA };
    return await req.loadJSON();
  } catch (e) {
    return null;
  }
}

async function loadSignal() {
  const fm = FileManager.local();
  const cachePath = fm.joinPath(fm.documentsDirectory(), "stock_agent_widget_cache.json");

  const [nqJ, spJ, vixJ, vix3mJ, hygJ, iefJ, cnnJ, ghJ] = await Promise.all([
    fetchJsonSafe("https://query1.finance.yahoo.com/v8/finance/chart/%5EIXIC?range=5y&interval=1d"),
    fetchJsonSafe("https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?range=5y&interval=1d"),
    fetchJsonSafe("https://query1.finance.yahoo.com/v8/finance/chart/%5EVIX?range=2mo&interval=1d"),
    fetchJsonSafe("https://query1.finance.yahoo.com/v8/finance/chart/%5EVIX3M?range=2mo&interval=1d"),
    fetchJsonSafe("https://query1.finance.yahoo.com/v8/finance/chart/HYG?range=2mo&interval=1d"),
    fetchJsonSafe("https://query1.finance.yahoo.com/v8/finance/chart/IEF?range=2mo&interval=1d"),
    fetchJsonSafe("https://production.dataviz.cnn.io/index/fearandgreed/graphdata", {
      "User-Agent": UA,
      Accept: "application/json, text/plain, */*",
      Referer: "https://edition.cnn.com/markets/fear-and-greed",
    }),
    fetchJsonSafe(`${FEED_URL}?t=${Date.now()}`),
  ]);

  let fallback = ghJ && ghJ.m1 ? ghJ : null;
  if (!fallback && fm.fileExists(cachePath)) {
    try { fallback = JSON.parse(fm.readString(cachePath)); } catch (e) {}
  }

  const computed = computeLiveFromFeeds(nqJ, spJ, vixJ, vix3mJ, hygJ, iefJ, cnnJ, fallback);
  if (computed && computed.data) {
    try { fm.writeString(cachePath, JSON.stringify(computed.data)); } catch (e) {}
    return { data: computed.data, statusTag: computed.isLive ? "실시간" : "백업" };
  }
  return { data: null, statusTag: "오프라인" };
}

function buyMultiplierShort(score) {
  if (score >= 85) return "3.0x";
  if (score >= 68) return "2.0x";
  if (score >= 45) return "1.0x";
  if (score >= 25) return "0.5x";
  return "0.5x↓";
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

function resolveTapUrl(data) {
  const fromData = data && typeof data.dashboard_url === "string" ? data.dashboard_url.trim() : "";
  return fromData || DASHBOARD_FALLBACK_URL;
}

function createErrorWidget(msg) {
  const w = new ListWidget();
  w.url = DASHBOARD_FALLBACK_URL;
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
  const tapUrl = resolveTapUrl(data);
  if (tapUrl) w.url = tapUrl;
  const score = data.m1.score;
  const pal = gradePalette(score);
  if (family === "accessoryCircular") {
    w.addAccessoryWidgetBackground = true;
    const s = w.addText(`${score}`);
    s.font = Font.boldRoundedSystemFont(20);
    s.centerAlignText();
    const g = w.addText("M2");
    g.font = Font.mediumSystemFont(10);
    g.centerAlignText();
    return w;
  }
  const t1 = w.addText(`M2 ${score}점 · ${pal.tag}`);
  t1.font = Font.boldSystemFont(13);
  const m = data.market;
  const t2 = w.addText(`공탐 ${m.fear_greed} · 나스닥 ${m.nasdaq_dd_pct}%`);
  t2.font = Font.systemFont(11);
  const t3 = w.addText(`반전 ${data.m1.reversal_pts}/20 · 독점 ${data.strong_buy_count}종목`);
  t3.font = Font.systemFont(11);
  return w;
}

function buildWidget(data, statusTag) {
  const family = config.widgetFamily || "medium";
  if (family === "accessoryCircular" || family === "accessoryRectangular" || family === "accessoryInline") {
    return buildLockScreenWidget(data, family);
  }

  const w = new ListWidget();
  const tapUrl = resolveTapUrl(data);
  if (tapUrl) w.url = tapUrl;

  w.backgroundColor = new Color("#faf9f6");
  w.setPadding(14, 15, 13, 15);
  w.refreshAfterDate = new Date(Date.now() + 15 * 60 * 1000);

  const score = data.m1.score;
  const pal = gradePalette(score);
  const m = data.market;
  const fgColor = m.fear_greed <= 25 ? "#dc2626" : m.fear_greed <= 45 ? "#ea580c" : "#15803d";

  if (family === "small") {
    const hdr = w.addStack();
    hdr.layoutHorizontally();
    hdr.centerAlignContent();
    const k = hdr.addText("M2 매수지수");
    k.font = Font.semiboldSystemFont(11);
    k.textColor = new Color("#78716c");
    hdr.addSpacer();
    const tm = hdr.addText(statusTag);
    tm.font = Font.mediumSystemFont(9);
    tm.textColor = new Color(statusTag === "실시간" ? "#15803d" : "#a8a29e");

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
  const bTxt = badge.addText(`${data.m1.grade} · ${buyMultiplierShort(score)}`);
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

  const left = main.addStack();
  left.layoutVertically();
  left.size = new Size(146, 0);

  const lHdr = left.addText("US M2 매수지수");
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
  const gTxt = gBadge.addText(`${data.m1.grade} · ${buyMultiplierShort(score)}`);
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

  const div = main.addStack();
  div.size = new Size(1, family === "large" ? 280 : 122);
  div.backgroundColor = new Color("#e7e5e4");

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

  if (family === "large" && data.m1.items) {
    right.addSpacer(8);
    const pTitle = right.addText("📊 M2 직교 5대 지표 점수");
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
  const stamp = timeRow.addText(`${statusTag} ${data.updated_kst}`);
  stamp.font = Font.systemFont(9);
  stamp.textColor = new Color("#a8a29e");

  return w;
}

if (typeof Script !== "undefined") {
  (async () => {
    const { data, statusTag } = await loadSignal();
    const widget = data ? buildWidget(data, statusTag) : createErrorWidget("신호 데이터를 불러오지 못했습니다.");
    if (config.runsInWidget) {
      Script.setWidget(widget);
    } else {
      await widget.presentMedium();
    }
    Script.complete();
  })();
}
