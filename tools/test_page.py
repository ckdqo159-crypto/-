#!/usr/bin/env python3
"""index.html 무결성 테스트 — JS 문법, 탭 전환, 각 계산기 결과를 headless로 확인합니다.

사용법: python3 tools/test_page.py
필요: pip install quickjs esprima
"""
import json
import re
import sys
import pathlib

import esprima
import quickjs

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"
API = ROOT / "api" / "nexon.js"

PRELUDE = r"""
/* ---------------- 테스트용 최소 DOM ------------- */
var __els = {};
var __defaults = __DEF_DEFAULTS__;
function __mk(id) {
  var el = {
    id: id, tagName: "DIV", value: __defaults[id] != null ? __defaults[id] : "",
    textContent: "", innerHTML: "", hidden: false, disabled: false, checked: true,
    title: "", className: "", style: {}, files: null,
    classList: {
      add: function () {}, remove: function () {}, toggle: function () {},
      contains: function () { return false; }
    },
    setAttribute: function (k, v) { this["attr_" + k] = v; },
    getAttribute: function (k) { return this["attr_" + k] != null ? this["attr_" + k] : null; },
    addEventListener: function () {}, removeEventListener: function () {},
    appendChild: function (c) { return c; }, removeChild: function () {}, remove: function () {},
    focus: function () {}, blur: function () {}, click: function () {},
    querySelector: function () { return null; }, querySelectorAll: function () { return []; },
    closest: function () { return null; },
    getBoundingClientRect: function () { return { left: 0, top: 0, width: 640, height: 360 }; },
    setPointerCapture: function () {}, releasePointerCapture: function () {},
    getContext: function () { return { drawImage: function () {}, getImageData: function () { return { data: [] }; }, putImageData: function () {}, imageSmoothingEnabled: true }; },
    play: function () { return { then: function (f) { f && f(); } }; }
  };
  if (id === "btSound" || id === "btVoice" || id === "hlBeep" || id === "sfStarCatch" || id === "gqFever") el.checked = true;
  else el.checked = false;
  return el;
}
var document = {
  documentElement: __mk("html"),
  head: __mk("head"),
  body: __mk("body"),
  activeElement: null,
  readyState: "complete",
  getElementById: function (id) { if (!__els[id]) __els[id] = __mk(id); return __els[id]; },
  createElement: function (t) { var e = __mk("new_" + t); e.tagName = String(t).toUpperCase(); return e; },
  querySelector: function () { return null; },
  querySelectorAll: function (sel) {
    if (sel === ".tab" || sel === "[data-tab-link]" || sel === ".sheet-backdrop") return [];
    return [];
  },
  addEventListener: function () {}, removeEventListener: function () {}
};
var __store = {};
var localStorage = {
  getItem: function (k) { return __store[k] != null ? __store[k] : null; },
  setItem: function (k, v) { __store[k] = String(v); },
  removeItem: function (k) { delete __store[k]; },
  key: function (i) { return Object.keys(__store)[i] || null; },
  get length() { return Object.keys(__store).length; }
};
var sessionStorage = localStorage;
var location = { hash: "", href: "http://x/" };
var history = { replaceState: function () {}, pushState: function () {} };
var navigator = { mediaDevices: {} };
var performance = { now: function () { return Date.now(); } };
var window = {
  localStorage: localStorage, sessionStorage: sessionStorage, location: location,
  history: history, navigator: navigator, performance: performance,
  document: document, scrollY: 0, innerWidth: 1200,
  matchMedia: function () { return { matches: false, addEventListener: function () {} }; },
  addEventListener: function () {}, removeEventListener: function () {},
  scrollTo: function () {}, open: function () { return null; },
  setTimeout: function (f) { return 0; }, clearTimeout: function () {},
  setInterval: function () { return 0; }, clearInterval: function () {},
  getComputedStyle: function () { return {}; },
  AudioContext: function () {
    return {
      state: "running", currentTime: 0, destination: {},
      resume: function () {},
      createOscillator: function () {
        return { type: "", frequency: { value: 0 }, connect: function () {}, start: function () {}, stop: function () {} };
      },
      createGain: function () {
        return { gain: { value: 0, setValueAtTime: function () {}, exponentialRampToValueAtTime: function () {} }, connect: function () {} };
      }
    };
  },
  speechSynthesis: { speak: function () {}, cancel: function () {} },
  SpeechSynthesisUtterance: function (t) { this.text = t; }
};
var setTimeout = window.setTimeout, clearTimeout = window.clearTimeout;
var setInterval = window.setInterval, clearInterval = window.clearInterval;
var SpeechSynthesisUtterance = window.SpeechSynthesisUtterance;
var URL = { createObjectURL: function () { return "blob:x"; }, revokeObjectURL: function () {} };
var Blob = function () {};
var FileReader = function () {};
var requestAnimationFrame = function (f) { return 0; };
"""

TESTS = r"""
/* ---------------- 결과 기록 ---------------- */
var __ok = 0, __fail = 0, __lines = [];
function ok(cond, name, extra) {
  if (cond) { __ok++; __lines.push("PASS  " + name + (extra ? "  · " + extra : "")); }
  else { __fail++; __lines.push("FAIL  " + name + (extra ? "  · " + extra : "")); }
}
function near(a, b, tol) {
  var d = Math.abs(Number(a) - Number(b));
  return d <= tol;
}
function eok(meso) { return meso / 1e8; }

/* ---- 1. 탭 ---- */
var TABS_EXPECT = ["calc", "price", "weekly", "hunt", "mvp", "dist", "starforce", "cube", "craft",
  "exp", "field", "expopt", "mp", "epic", "berry", "coupon", "elixir", "afk",
  "huntlive", "bosstimer", "picker", "fortune", "guide"];
ok(TABS.length === TABS_EXPECT.length && TABS_EXPECT.every(function (t, i) { return TABS[i] === t; }), "TABS " + TABS_EXPECT.length + "개 순서", TABS.join(","));
ok(TAB_GROUPS.length === 5, "카테고리 5개", TAB_GROUPS.map(function (g) { return g.label; }).join(">"));
TABS.forEach(function (t) {
  setTab(t, { scroll: false });
  var on = !document.getElementById("panel-" + t).hidden;
  var others = TABS.filter(function (x) { return x !== t; });
  var othersHidden = others.every(function (x) { return document.getElementById("panel-" + x).hidden; });
  ok(on && othersHidden, "탭 전환: " + t);
});
setTab("없는탭", { scroll: false });
ok(!document.getElementById("panel-calc").hidden, "알 수 없는 탭은 calc로 복귀");

/* ---- 2. 재획 수익 ---- */
var h1 = huntCompute({ hours: 2, rate: 2000, mobs: 12000, mobMeso: 2000, mesoAcq: 100, dropAcq: 0, solCount: 8, solPrice: 25000000, other: 0, target: 100, targetUnit: "eok" });
var pure1 = 12000 * 2000 * 2;
var sol1 = 8 * 25000000;
ok(near(h1.purePerHour, pure1, 1), "재획: 순수 메소/시간", h1.purePerHour);
ok(near(h1.solPerHour, sol1, 1), "재획: 조각 수익/시간", h1.solPerHour);
ok(near(h1.totalPerHour, pure1 + sol1, 1), "재획: 시간당 합계", h1.totalPerHour);
ok(near(h1.total, (pure1 + sol1) * 2, 1), "재획: 2시간 합계", h1.total);
ok(near(h1.perJaek, (pure1 + sol1) * 2, 1), "재획: 1재획(2시간) = 2시간 합계");
ok(h1.jaekCount === Math.ceil(100e8 / ((pure1 + sol1) * 2)), "재획: 목표 100억 재획 수", h1.jaekCount);
var h2 = huntCompute({ hours: 1, rate: 2000, mobs: 12000, mobMeso: 2000, mesoAcq: 100, dropAcq: 100, solCount: 8, solPrice: 25000000, other: 0, target: 0, targetUnit: "eok" });
ok(near(h2.solPerHour, sol1 * 2, 1), "재획: 아획 100%면 조각 2배", h2.solPerHour);
var h3 = huntCompute({ hours: 0.5, rate: 2000, mobs: 0, mobMeso: 0, mesoAcq: 0, dropAcq: 0, solCount: 0, solPrice: 0, other: 0, target: 100, targetUnit: "man" });
ok(h3.jaekCount === 0, "재획: 수익 0이면 재획 수 0");
ok(near(eok(h3.targetMeso), 100 * 1e4 / 2000, 0.0001), "재획: 만원 목표 → 억 환산", eok(h3.targetMeso));

/* ---- 3. 주보캐 ---- */
ok(weeklyState.sel.length === 12 && weeklyState.sel[0].n === "최초의 대적자", "주보캐: 기본 프리셋(이적자돌이) 로드", weeklyState.sel.length);
var sel = [
  { n: "벨룸", d: "카오스" }, { n: "자쿰", d: "카오스" }, { n: "피에르", d: "카오스" },
  { n: "반반", d: "카오스" }, { n: "블러디퀸", d: "카오스" }, { n: "매그너스", d: "하드" },
  { n: "파풀라투스", d: "카오스" }, { n: "스우", d: "하드" }, { n: "데미안", d: "하드" },
  { n: "루시드", d: "하드" }, { n: "윌", d: "하드" }, { n: "더스크", d: "카오스" },
  { n: "듄켈", d: "하드" }, { n: "진 힐라", d: "하드" }
];
var w1 = weeklyCompute(sel, 1, 30);
ok(w1.rows.length === 14, "주보캐: 고른 보스 14개 인식", w1.rows.length);
ok(w1.counted.length === 12, "주보캐: 12마리만 합산", w1.counted.length);
ok(w1.overflow === 2, "주보캐: 초과 2개 표시", w1.overflow);
ok(w1.counted[0].mine >= w1.counted[11].mine, "주보캐: 수익 내림차순");
var expectWeekly = w1.rows.slice(0, 12).reduce(function (a, r) { return a + r.mine; }, 0);
ok(near(w1.weekly, expectWeekly, 1e-9), "주보캐: 주간 합계 일치", w1.weekly);
ok(near(w1.month, w1.weekly * 52 / 12, 1e-9), "주보캐: 월간 = 주간×52/12");
ok(near(w1.year, w1.weekly * 52, 1e-9), "주보캐: 연간 = 주간×52");
ok(w1.weeks === Math.ceil(30 / w1.weekly), "주보캐: 본전 주수", w1.weeks);
var w2 = weeklyCompute([{ n: "카링", d: "익스트림" }], 6, 0);
ok(near(w2.weekly, 48.45 / 6, 1e-9), "주보캐: 파티 6인 분배", w2.weekly);
var w3 = weeklyCompute([{ n: "유피테르", d: "하드" }], 6, 0);
ok(near(w3.weekly, 53.87 / 3, 1e-9), "주보캐: 최대 3인 보스는 3으로 나눔", w3.weekly);
var w4 = weeklyCompute([{ n: "없는보스", d: "하드" }], 1, 0);
ok(w4.rows.length === 0 && w4.weekly === 0, "주보캐: 없는 보스는 무시");
var w5 = weeklyCompute([{ n: "벨룸", d: "카오스" }, { n: "검은 마법사", d: "하드" }], 1, 0);
ok(w5.counted.length === 1 && w5.monthlyCount === 1, "주보캐: 월간 보스는 12마리에서 제외", w5.counted.length + "/" + w5.monthlyCount);
ok(near(w5.weekly, 0.0464 + 4.65 * 12 / 52, 1e-9), "주보캐: 월간 보스는 주 단위로 환산해 가산", w5.weekly.toFixed(4));

/* ---- 3-1. 주보캐 프리셋 (체급별 12마리 고정 라인업) ---- */
var PRESET_KEYS = ["jeokja", "nojeokja", "norim", "hajeok", "geommit"];
ok(Object.keys(WEEKLY_PRESETS).length === 6, "프리셋: 5종 + 전체 해제", Object.keys(WEEKLY_PRESETS).join(","));
function pFind(list, n) { return list.find(function (x) { return x.n === n; }); }
function pBoss(n) { return BOSS_CRYSTALS.find(function (b) { return b.name === n; }); }
function pSig(list) { return list.map(function (x) { return x.n + "/" + x.d + "/" + x.p; }).join(">"); }
var P_EXPECT = {
  jeokja: [["최초의 대적자", "이지", 1], ["스우", "익스트림", 2], ["찬란한 흉성", "노멀", 2],
    ["카링", "이지", 1], ["감시자 칼로스", "이지", 1], ["선택받은 세렌", "하드", 1],
    ["진 힐라", "하드", 1], ["듄켈", "하드", 1], ["더스크", "카오스", 1],
    ["루시드", "하드", 1], ["윌", "하드", 1], ["가엔슬", "카오스", 1]],
  nojeokja: [["최초의 대적자", "노멀", 1], ["스우", "익스트림", 2], ["찬란한 흉성", "노멀", 2],
    ["벨로나", "이지", 1], ["카링", "이지", 1], ["감시자 칼로스", "노멀", 1],
    ["선택받은 세렌", "하드", 1], ["진 힐라", "하드", 1], ["듄켈", "하드", 1],
    ["더스크", "카오스", 1], ["루시드", "하드", 1], ["윌", "하드", 1]],
  norim: [["림보", "노멀", 1], ["스우", "익스트림", 1], ["찬란한 흉성", "노멀", 1],
    ["벨로나", "노멀", 1], ["카링", "노멀", 1], ["최초의 대적자", "노멀", 1],
    ["감시자 칼로스", "카오스", 1], ["선택받은 세렌", "하드", 1], ["진 힐라", "하드", 1],
    ["듄켈", "하드", 1], ["더스크", "카오스", 1], ["루시드", "하드", 1]],
  hajeok: [["최초의 대적자", "하드", 3], ["선택받은 세렌", "익스트림", 3], ["유피테르", "노멀", 3],
    ["발드릭스", "노멀", 3], ["림보", "하드", 3], ["찬란한 흉성", "노멀", 3],
    ["벨로나", "노멀", 3], ["카링", "하드", 3], ["감시자 칼로스", "카오스", 3],
    ["진 힐라", "하드", 3], ["듄켈", "하드", 3], ["더스크", "카오스", 3]],
  geommit: [["진 힐라", "하드", 1], ["듄켈", "하드", 1], ["더스크", "카오스", 1],
    ["루시드", "하드", 1], ["윌", "하드", 1], ["가엔슬", "카오스", 1],
    ["스우", "하드", 1], ["데미안", "하드", 1], ["파풀라투스", "카오스", 1],
    ["벨룸", "카오스", 1], ["자쿰", "카오스", 1], ["매그너스", "하드", 1]]
};
function pExpSig(key) {
  return P_EXPECT[key].map(function (m) { return m[0] + "/" + m[1] + "/" + m[2]; }).join(">");
}
PRESET_KEYS.forEach(function (k) {
  var list = weeklyPresetList(k);
  var seen = {}, dup = false;
  list.forEach(function (x) { if (seen[x.n]) dup = true; seen[x.n] = 1; });
  var weekly = list.filter(function (x) { var b = pBoss(x.n); return b && !b.monthly; });
  ok(!dup, "프리셋 " + k + ": 같은 보스 중복 없음");
  ok(weekly.length === 12, "프리셋 " + k + ": 주간 보스 12마리", weekly.length);
  ok(pSig(list) === pExpSig(k), "프리셋 " + k + ": 브리프 라인업 12마리와 정확히 일치", pSig(list));
  var w = weeklyCompute(list, 1, 0);
  ok(w.counted.length === 12 && w.overflow === 0, "프리셋 " + k + ": 12/12 깔끔히 합산", w.counted.length + "/" + w.overflow);
  ok(list.every(function (x) { var b = pBoss(x.n); return b && b.diffs.some(function (d) { return d.d === x.d; }); }),
    "프리셋 " + k + ": 보스·난이도가 가격표에 존재");
});
/* 체급에 맞지 않는 상위 보스가 섮이지 않는지 — 예전 자동 채우기의 버그 */
var pj = weeklyPresetList("jeokja");
ok(["유피테르", "발드릭스", "림보", "벨로나"].every(function (n) { return !pFind(pj, n); }) &&
  pFind(pj, "감시자 칼로스").d === "이지",
  "이적자돌이: 유피·발드·림보·벨로나·카칼 제외");
ok(pFind(pj, "최초의 대적자").d === "이지" && pFind(pj, "최초의 대적자").p === 1, "이적자돌이: 이지 대적자 1인");
ok(pFind(pj, "스우").d === "익스트림" && pFind(pj, "스우").p === 2, "이적자돌이: 익스우 2인");
ok(pFind(pj, "찬란한 흉성").d === "노멀" && pFind(pj, "찬란한 흉성").p === 2, "이적자돌이: 노멀 흉성 2인");
ok(pFind(pj, "감시자 칼로스").d === "이지" && pFind(pj, "카링").d === "이지", "이적자돌이: 이지 칼로스·이지 카링");
ok(pFind(pj, "가엔슬") != null && pFind(pj, "가엔슬").d === "카오스", "이적자돌이: 카오스 가엔슬 포함");
var pn = weeklyPresetList("nojeokja");
ok(["유피테르", "발드릭스", "림보"].every(function (n) { return !pFind(pn, n); }), "노적자돌이: 유피·발드·림보 제외");
ok(pFind(pn, "최초의 대적자").d === "노멀" && pFind(pn, "최초의 대적자").p === 1, "노적자돌이: 노멀 대적자 1인");
ok(pFind(pn, "벨로나").d === "이지" && pFind(pn, "카링").d === "이지", "노적자돌이: 이지 벨로나·이지 카링");
ok(pFind(pn, "감시자 칼로스").d === "노멀", "노적자돌이: 노멀 칼로스");
ok(pFind(pn, "선택받은 세렌").d === "하드" && pFind(pn, "스우").p === 2 && pFind(pn, "찬란한 흉성").p === 2,
  "노적자돌이: 하드 세렌·익스우 2인·노흉 2인");
var pr = weeklyPresetList("norim");
ok(["유피테르", "발드릭스"].every(function (n) { return !pFind(pr, n); }), "노림돌이: 유피·발드 제외");
ok(pFind(pr, "림보").d === "노멀" && pFind(pr, "림보").p === 1, "노림돌이: 노멀 림보 1인");
ok(pFind(pr, "스우").p === 1 && pFind(pr, "찬란한 흉성").p === 1, "노림돌이: 익스우·노흉 1인");
ok(pFind(pr, "감시자 칼로스").d === "카오스", "노림돌이: 카오스 칼로스");
var ph = weeklyPresetList("hajeok");
ok(pFind(ph, "최초의 대적자").d === "하드" && pFind(ph, "최초의 대적자").p === 3, "하적자·익세: 하드 대적자 3인");
ok(pFind(ph, "선택받은 세렌").d === "익스트림" && pFind(ph, "선택받은 세렌").p === 3, "하적자·익세: 익스트림 세렌 3인");
ok(ph.every(function (x) { return x.p === 3; }), "하적자·익세: 12마리 전부 3인");
var pg = weeklyPresetList("geommit");
ok(!pFind(pg, "검은 마법사"), "검밑솔: 검은 마법사 본체는 제외(‘밑’)");
ok(["유피테르", "발드릭스", "림보", "찬란한 흉성", "벨로나", "카링", "최초의 대적자", "감시자 칼로스", "선택받은 세렌"]
  .every(function (n) { return !pFind(pg, n); }), "검밑솔: 그란디스 보스 제외");
ok(pFind(pg, "스우").d === "하드" && pFind(pg, "가엔슬").d === "카오스" && pFind(pg, "매그너스").d === "하드",
  "검밑솔: 검마 이전 보스 하드·카오스 솔플");
ok(weeklyCompute(pg, 1, 0).monthlyCount === 0 && weeklyCompute(pg, 1, 0).counted.length === 12, "검밑솔: 월간 없이 12마리");
ok(weeklyPresetList("clear").length === 0, "프리셋: 전체 해제는 빈 목록");
ok(weeklyPresetList("없는프리셋").length === 0, "프리셋: 알 수 없는 키는 빈 목록");

/* ---- 3-2. 보스별 파티 인원 ---- */
var wp1 = weeklyCompute([{ n: "스우", d: "익스트림", p: 2 }], 6, 0);
ok(near(wp1.weekly, 5.45 / 2, 1e-9), "파티: 보스별 2인이 전역 6인보다 우선", wp1.weekly);
var wp2 = weeklyCompute([{ n: "스우", d: "익스트림", p: 6 }], 1, 0);
ok(near(wp2.weekly, 5.45 / 2, 1e-9), "파티: 최대 인원(2인)을 넘기면 2인으로 계산", wp2.weekly);
var wp3 = weeklyCompute([{ n: "유피테르", d: "하드" }], 3, 0);
ok(near(wp3.weekly, 53.87 / 3, 1e-9), "파티: 값이 없으면 전역 인원 사용", wp3.weekly);
var wp4 = weeklyCompute([{ n: "유피테르", d: "하드", p: 2 }], 3, 0);
ok(near(wp4.weekly, 53.87 / 2, 1e-9) && wp4.counted[0].ask === 2, "파티: 표에서 고친 인원이 그대로 반영");
ok(near(weeklyCompute(pj, 1, 0).weekly, weeklyCompute(pj, 4, 0).weekly, 1e-9), "프리셋: 보스별 인원이 있어 전역 인원을 바꿔도 합계 유지");

/* ---- 4. 스타포스 (메수라이브 규칙) ---- */
function sfRun(level, start, target, ev, mvp, spare, guard) {
  return sfCompute({ level: level, start: start, target: target, spare: spare || 0, starCatch: true,
    guard: guard || {}, mvp: mvp || 0, pc: false, event: ev || "none", autoRestore: true, rate: 2000 });
}
var p15 = sfProbAt(15, sfFlags("none"), true, null);
var p15b = sfProbAt(15, sfFlags("none"), false, null);
ok(near(p15.p * 100, 31.5, 1e-9) && near(p15.d * 100, 2.055, 1e-6), "확률: 15성 31.5% / 2.055% (스타캐치 상시)", (p15.p * 100) + "/" + (p15.d * 100));
ok(near(p15b.p * 100, 30, 1e-9) && near(p15b.d * 100, 2.1, 1e-9), "확률: 15성 30% / 2.1% (스타캐치 미적용)");
ok(near(sfProbAt(0, sfFlags("none"), true, null).p * 100, 99.75, 1e-9), "확률: 0성 99.75%");
var p22 = sfProbAt(22, sfFlags("none"), true, null);
ok(near(p22.p * 100, 15.75, 1e-9) && near(p22.d * 100, 16.85, 1e-9), "확률: 22성 15.75% / 16.85%");
ok(sfProbAt(9, sfFlags("none"), true, null).d === 0 && sfProbAt(14, sfFlags("none"), true, null).d === 0, "확률: 14성 이하 파괴 없음");
ok(near(p15.p + p15.m + p15.d, 1, 1e-9), "확률: 합 100%");
var pD = sfProbAt(15, sfFlags("destroy30"), true, null);
ok(near(pD.d, p15.d * 0.7, 1e-9), "확률: 21성 이하 파괴 30% 감소");
ok(sfProbAt(15, sfFlags("none"), true, { 15: true }).d === 0, "확률: 15성 파괴방지 시 파괴 0");
ok(sfProbAt(5, sfFlags("guaranteed"), true, null).p === 1, "확률: 5성 100% 이벤트");

var c200 = sfBaseCosts(200);
ok(c200[0] === 223200, "비용식: 200제 0→1성 223,200", c200[0]);
ok(sfBaseCosts(160)[0] === 114800, "비용식: 160제 0→1성 114,800", sfBaseCosts(160)[0]);
ok(c200[15] === 71316500, "비용식: 200제 15→16성 71,316,500", c200[15]);
ok(c200[29] > c200[28], "비용식: 성수 증가 시 비용 증가");

/* 메수라이브 검증값: 160제 17→22성 + 샤이닝(+흔적복구 20%) + MVP 골드 */
var bench = sfRun(160, 17, 22, "shining20", 5);
ok(bench.baseCost / 1e8 > 77.4 && bench.baseCost / 1e8 < 77.7, "기대값: 160제 17→22 기본 77.5억(메수 77.52억)", (bench.baseCost / 1e8).toFixed(2));
ok(bench.costMeso <= bench.baseCost, "기대값: 흔적 복구 최적화는 기본보다 비싸지 않음", (bench.costMeso / 1e8).toFixed(2));
ok(bench.optimized === true, "기대값: 최적화 구간 자동 선택");
ok(bench.booms > 3 && bench.booms < 4.5, "기대값: 17→22 평균 파괴 3.7회", bench.booms.toFixed(2));
var b2 = sfRun(160, 12, 17, "shining20", 5);
ok(b2.baseCost / 1e8 > 3.9 && b2.baseCost / 1e8 < 4.1, "기대값: 160제 12→17 4.0억(메수 4.02억)", (b2.baseCost / 1e8).toFixed(2));
ok(b2.booms > 0.05 && b2.booms < 0.15, "기대값: 12→17 평균 파괴 0.09회", b2.booms.toFixed(3));

var g1 = sfRun(200, 15, 17, "none", 0);
var g2 = sfRun(200, 15, 17, "none", 0, 0, { 15: true, 16: true });
ok(g2.baseCost > g1.baseCost, "기대값: 파괴방지 켜면 비용 증가");
ok(g2.booms === 0, "기대값: 15·16성 파괴방지 시 파괴 0", g2.booms);
var d1 = sfRun(200, 15, 17, "none", 0);
var d2 = sfRun(200, 15, 17, "disc30", 0);
ok(near(d2.baseCost, d1.baseCost * 0.7, d1.baseCost * 0.06), "기대값: 비용 30% 할인 ≈ 0.7배", (d2.baseCost / 1e8).toFixed(2));
ok(sfRun(200, 15, 17, "shining", 0).baseCost < d2.baseCost, "기대값: 샤타포스가 30% 할인보다 저렴(파괴 -30%)");
var m1 = sfRun(200, 15, 17, "none", 0);
var m2 = sfRun(200, 15, 17, "none", 10);
ok(m2.baseCost < m1.baseCost, "기대값: MVP 할인 시 비용 감소");
ok(sfRun(250, 17, 22, "none", 0).baseCost > sfRun(200, 17, 22, "none", 0).baseCost, "기대값: 250제가 200제보다 비쌈");
var big = sfRun(160, 0, 30, "none", 0);
ok(isFinite(big.baseCost) && big.baseCost > 0 && big.rows.length === 30, "기대값: 0→30성 계산", (big.baseCost / 1e8).toFixed(0));
var sp1 = sfRun(200, 20, 25, "none", 0, 10);
var sp0 = sfRun(200, 20, 25, "none", 0, 0);
ok(sp1.baseCost > sp0.baseCost, "기대값: 스페어 시세가 비싸면 기대 비용 증가");
ok(sfRun(200, 17, 17, "none", 0).target === 18, "기대값: 목표 ≤ 현재면 +1성 보정");
ok(bench.noBoom > 0 && bench.noBoom <= 1, "기대값: 파괴 없이 도달 확률 0~1", (bench.noBoom * 100).toFixed(1) + "%");
var rc = sfRestoreCost(160, 15, 0, sfFlags("shining20"));
ok(near(rc, Math.round(2.22e8 * 0.8), 1), "흔적 복구: 160제 15성 비용(20% 할인)", rc);
ok(sfRestoreCost(160, 14, 0, sfFlags("none")) === null, "흔적 복구: 14성은 복구 불가");

/* ---- 4b. 메이플 도구 (콘텐츠 경험치) ---- */
ok(MP_REGIONS.length === 18, "몬스터파크: 지역 18곳", MP_REGIONS.length);
var mpYeoro = MP_REGIONS.filter(function (r) { return r.key === "yeoro"; })[0];
ok(mpYeoro.normal === 359915080 && mpYeoro.sunday === 539872620 && mpYeoro.special === 1439660320,
  "몬스터파크: 여로 1회 3억5991만/5억3987만/14억3966만", mpYeoro.normal);
ok(mpExpFor("geardrak", "normal") > mpYeoro.normal, "몬스터파크: 높은 지역이 더 많은 경험치");
ok(MP_REGIONS.every(function (r) { return r.normal > 0 && r.sunday > r.normal && r.special > r.sunday; }), "몬스터파크: 일요일·스페셜 배율 순서");

ok(EXP_EPIC_DUNGEONS.length === 4, "에픽던전: 던전 4곳");
ok(near(epicExpFor("high_mountain", 260).exp, expNeed(260) * 15.064 / 100, 1), "에픽던전: 하이마운틴 260렙 2609억", Math.round(epicExpFor("high_mountain", 260).exp / 1e8) + "억");
ok(near(epicExpFor("high_mountain", 290).exp, expNeed(290) * 0.246 / 100, 1), "에픽던전: 하이마운틴 290렙 7240억", Math.round(epicExpFor("high_mountain", 290).exp / 1e8) + "억");
ok(epicExpFor("high_mountain", 255).exp === 0, "에픽던전: 260렙 미만 입장 불가");
ok(epicExpFor("aurum_regis", 289).exp === 0 && epicExpFor("aurum_regis", 290).exp > 0, "에픽던전: 아우룸레기스 290렙부터");

ok(BERRY_FARMS.length === 4, "딸기농장: 농장 4종");
ok(berryExpFor("blue", 260) > 0 && berryExpFor("blue", 259) === 0, "딸기농장: 블루베리 260렙부터");
ok(berryExpFor("golden", 259) > 0 && berryExpFor("golden", 260) === 0, "딸기농장: 황금딸기 259렙까지");
ok(berryExpFor("crimson", 280) > berryExpFor("crimson", 279), "딸기농장: 크림슨 280렙부터");

ok(couponExpFor("exp", 200) === 7404000, "EXP 쿠폰: 200렙 1개 740만", couponExpFor("exp", 200));
ok(couponExpFor("upper_exp", 259) === 0 && couponExpFor("upper_exp", 260) > 0, "EXP 쿠폰: 상급은 260렙부터");
ok(couponExpFor("upper_exp", 299) > 0, "EXP 쿠폰: 상급 299렙 값 존재");

ok(elixirExpFor("e249", 200) === expNeed(200), "성장의 비약: 200렙은 1레벨분", elixirExpFor("e249", 200));
ok(elixirExpFor("e249", 260) === expNeed(249), "성장의 비약: 상한 249렙 경험치", elixirExpFor("e249", 260));
ok(elixirExpFor("lvl200", 290) === 11462335230, "성장의 비약: 200레벨 달성의 비약 고정값");

ok(AFK_MAPS.length === 2 && AFK_MAPS[0].exp[60] > 0, "잠수맵: VIP 사우나 260렙 시간당 값");
ok(AFK_MAPS[1].exp[60] > AFK_MAPS[0].exp[60], "잠수맵: MVP 리조트가 더 많은 경험치");

var ap = expApply(200, 0, expNeed(200));
ok(ap.level === 201 && near(ap.pct, 0, 1e-9), "경험치 적용: 1레벨분 → 201렙", ap.level);
var ap2 = expApply(200, 50, expNeed(200) * 0.25);
ok(ap2.level === 200 && near(ap2.pct, 75, 1e-6), "경험치 적용: 50% + 25% = 75%", ap2.pct);
var ap3 = expApply(299, 0, expNeed(299) * 3);
ok(ap3.level === 299, "경험치 적용: 299렙 상한 유지");

/* ---- 4c. 잠재능력·직작·분배금 ---- */
var cm = CUBE_METHODS[0];
ok(near(cubeExpected(15, 10), (1 - Math.pow(0.85, 10)) / 0.15, 1e-9), "큐브: 천장 반영 기대 횟수(레어→에픽)", cubeExpected(15, 10).toFixed(3));
ok(near(cubeExpected(15, 10), 5.3537, 1e-3), "큐브: 레어→에픽 5.35회", cubeExpected(15, 10).toFixed(4));
ok(near(cubeExpected(1.4, 107), 55.63, 0.5), "큐브: 유니크→레전드리 약 55.6회", cubeExpected(1.4, 107).toFixed(2));
var cr = cubeRange(cm, 0, 3, 0);
ok(cr.tries > 80 && cr.tries < 90, "큐브: 레어→레전드리 기대 83회", cr.tries.toFixed(1));
ok(cr.max === 159, "큐브: 천장 합 159회", cr.max);
ok(near(cr.meso / 1e8, 24.09, 0.05), "큐브: 160~199제 레어→레전드리 약 24.09억", (cr.meso / 1e8).toFixed(2));
var crU = cubeRange(cm, 2, 3, 0);
ok(near(crU.meso / 1e8, 20.10, 0.05), "큐브: 160~199제 유니크→레전드리 약 20.10억", (crU.meso / 1e8).toFixed(2));
var cr200 = cubeRange(cm, 0, 3, 1);
ok(near(cr200.meso / 1e8, 25.51, 0.05), "큐브: 200~249제 레어→레전드리 약 25.51억", (cr200.meso / 1e8).toFixed(2));
var cr2 = cubeRange(CUBE_METHODS[4], 0, 3, 0);
ok(!isFinite(cr2.tries), "큐브: 레전드리 불가 방식은 무한");

var yup = BOSS_CRYSTALS.filter(function (b) { return b.name === "유피테르"; })[0];
ok(!!yup && near(yup.diffs[1].v, 53.87, 1e-9), "분배금: 유피테르 하드 53.87억");

var craftSf = sfCompute({ level: 160, start: 0, target: 22, spare: 0, starCatch: true, guard: {}, mvp: 0, pc: false, event: "none", autoRestore: true, rate: 2000 });
ok(craftSf.costMeso > 0 && isFinite(craftSf.costMeso), "직작: 스타포스 기대값 계산", (craftSf.costMeso / 1e8).toFixed(1));

ok(hashStr("abc") === hashStr("abc") && hashStr("abc") !== hashStr("abd"), "운세: 해시 결정론");

/* ---- 5. 공통 ---- */
ok(fmtDuration(2) === "2시간", "표기: 2시간");
ok(fmtDuration(0.5) === "30분", "표기: 30분");
ok(fmtDuration(3.5) === "3시간 30분", "표기: 3시간 30분");
ok(btFormat(138) === "2:18", "표기: 138초 → 2:18", btFormat(138));
ok(btFormat(9.4) === "9.4", "표기: 10초 미만 소수", btFormat(9.4));
ok(btFormat(12.3) === "13", "표기: 10초 이상 정수 반올림", btFormat(12.3));
ok(hlParseNumber("1,234,567") === 1234567, "OCR: 콤마 숫자 파싱");
ok(hlParseNumber("12 34") === 1234, "OCR: 공백 숫자 파싱");
ok(hlParseNumber("abc") === null, "OCR: 숫자 없으면 null");
ok(hlParseNumber("") === null, "OCR: 빈 문자열 null");

hlLive.last = { meso: null, sol: null }; hlLive.total = { meso: 0, sol: 0 }; hlLive.base = { meso: null, sol: null };
hlAccumulate("meso", 1000); hlAccumulate("meso", 2500); hlAccumulate("meso", 4000);
ok(hlLive.total.meso === 3000, "OCR: 증가분 누적", hlLive.total.meso);
hlAccumulate("meso", 100);
hlAccumulate("meso", 600);
ok(hlLive.total.meso === 3500, "OCR: 값이 줄면 새 기준으로 재설정", hlLive.total.meso);

ok(hlSupported() === false, "화면 공유 미지원 감지");
ok(BT_PRESETS.length >= 12, "타이머 프리셋 12개 이상", BT_PRESETS.length);
var p1 = BT_PRESETS.filter(function (p) { return p.group.indexOf("1페이즈") >= 0; });
var p3 = BT_PRESETS.filter(function (p) { return p.group.indexOf("3페이즈") >= 0; });
var p2 = BT_PRESETS.filter(function (p) { return p.group.indexOf("2페이즈") >= 0; });
ok(p1.length >= 5, "타이머: 1페이즈 프리셋", p1.length);
ok(p3.length >= 3, "타이머: 3페이즈 프리셋", p3.length);
ok(p2.length === 0, "타이머: 2페이즈는 없음", p2.length);
ok(BT_PRESETS.some(function (p) { return p.id === "common-cycle" && p.sec === 138; }), "타이머: 힘의 순환 138초");
ok(BT_PRESETS.every(function (p) { return p.sec > 0 && p.name; }), "타이머: 모든 프리셋에 초·이름");
var sona = BT_PRESETS.find(function (p) { return p.id === "p1-sona"; });
ok(near(sona.sec, 5.04, 0.1), "타이머: 성률의 소나기 3.06+1.98", sona.sec);
var two = BT_PRESETS.find(function (p) { return p.id === "p1-2sword"; });
ok(near(two.sec, 2.4, 0.05), "타이머: 2검 2타 0.84+0.54+1.02", two.sec);
var three = BT_PRESETS.find(function (p) { return p.id === "p1-3sword"; });
ok(near(three.sec, 3.6, 0.05), "타이머: 3검 3타 0.90+0.42+0.48+1.80", three.sec);

btState.custom = []; btState.overrides = {}; btState.id = null; btState.total = 0; btState.remain = 0;
btBuildList();
ok(document.getElementById("btPresetList").innerHTML.indexOf("힘의 순환") >= 0, "타이머: 목록 렌더");
btSelect(BT_PRESETS[0]);
ok(btState.total === BT_PRESETS[0].sec && btState.running === false, "타이머: 프리셋 선택 시 총 시간 세팅");
btStart();
ok(btState.running === true && btState.remain > 0, "타이머: 시작");
btPause();
ok(btState.running === false && btState.remain > 0, "타이머: 일시정지 후 남은 시간 유지");
btReset();
ok(btState.remain === btState.total, "타이머: 리셋");
btState.total = 2; btState.remain = 2; btState.running = true; btState.spoken = {}; btState.done = false;
btState.endAt = performance.now() + 5000;
btLoop();
ok(btState.running === true && btState.remain > 2.0, "타이머: 재시작 시 남은 시간 증가");
btState.endAt = performance.now() + 5000; btState.total = 2.0;
btState.repeat = true;
btState.endAt = performance.now() - 10;
btLoop();
ok(btState.running === true && btState.done === false, "타이머: 반복 켜면 자동 재시작");
btState.repeat = false; btState.done = false;
btState.endAt = performance.now() - 10;
btLoop();
ok(btState.running === false && btState.remain === 0, "타이머: 반복 끄면 0초에 정지");
ok(typeof btOpenPopup === "function" && typeof bossTimerBlur === "function", "타이머: 팝업·블러 함수 존재");
ok(typeof hlStartShare === "function" && typeof hlBind === "function", "OCR: 화면 공유 함수 존재");

/* ---- 6. 화면 공유 자동 패링 (대적자 돌진 · 1검 · 2검) ---- */
ok(AB_DETECTORS.length === 3 && AB_DETECTORS.map(function (d) { return d.id; }).join(",") === "charge,sword1,sword2", "자동 패링: 감지기 3종", AB_DETECTORS.map(function (d) { return d.id; }).join(","));
ok(AB_DETECTORS[0].name.indexOf("돌진") >= 0 && AB_DETECTORS[1].name === "1검" && AB_DETECTORS[2].name === "2검", "자동 패링: 돌진·1검·2검 이름");
ok(AB_MODES.length === 5 && AB_MODES.some(function (m) { return m.id === "motion"; }) && AB_MODES.some(function (m) { return m.id === "red"; }) && AB_MODES.some(function (m) { return m.id === "gold"; }), "자동 패링: 감지 방식 5종");
ok(abThreshold(1) > abThreshold(50) && abThreshold(50) > abThreshold(100), "자동 패링: 민감도 ↑ → 기준선 ↓", abThreshold(1) + "/" + abThreshold(100));
ok(abThreshold(100) >= 5 && abThreshold(1) <= 100, "자동 패링: 기준선 범위 5~100");
ok(abSupported() === false, "자동 패링: 화면 공유 미지원 감지");

var pxWhite = [], pxRed = [], pxBlue = [], pxGold = [], i;
for (i = 0; i < 400; i++) {
  pxWhite.push(240, 240, 240, 255);
  pxRed.push(220, 40, 30, 255);
  pxBlue.push(40, 90, 230, 255);
  pxGold.push(230, 180, 60, 255);
}
var stW = abAnalyzePixels(pxWhite, null), stR = abAnalyzePixels(pxRed, null);
var stB = abAnalyzePixels(pxBlue, null), stG = abAnalyzePixels(pxGold, null);
ok(stW.n === 400 && stW.bright > 0.99 && stW.luma > 200, "픽셀: 흰 화면 밝기", stW.bright);
ok(stR.red > 0.99 && stR.bright === 0 && stR.luma < 120, "픽셀: 붉은 화면 red 100%", stR.red);
ok(stB.cyan > 0.99 && stB.red === 0, "픽셀: 파란·하얀 판정", stB.cyan);
ok(stG.gold > 0.99, "픽셀: 금색 판정", stG.gold);
ok(abScore("red", stR, null) > 90 && abScore("red", stW, null) === 0, "점수: 붉은 화면은 red 방식이 높음", abScore("red", stR, null));
ok(abScore("cyan", stB, null) > 90 && abScore("gold", stG, null) > 90, "점수: 색상별 점수 계산");
ok(abAnalyzePixels([], null).n === 0 && abScore("motion", abAnalyzePixels([], null), null) === 0, "점수: 빈 데이터는 0점");
var stM = abAnalyzePixels(pxWhite, stR.lumaArr);
ok(stM.motion > 0.5 && abScore("motion", stM, null) === 100, "점수: 프레임이 크게 바뀌면 모션 100", stM.motion.toFixed(2));
ok(abScore("flash", stM, 20) === 100 && abScore("flash", stW, 240) === 0, "점수: 밝기 급변 판정");
ok(abScore("red", stR, null) <= 100 && abScore("gold", stW, null) === 0, "점수: 0~100으로 제한");

var detC = abState.det.charge;
ok(!!detC && detC.cooldown === 1.5 && detC.parry === 1.4 && detC.mode === "motion", "감지기: 돌진 기본 쿨 1.5초·패링 1.4초");
ok(abState.det.sword1.parry === 0.8 && abState.det.sword2.parry === 2.4, "감지기: 1검 0.8초·2검 2.4초 기본값");
ok(abShouldFire(detC, 100, 0) === false, "감지기: 영역이 없으면 트리거 안 함");
detC.roi = { x: 0, y: 0, w: 0.2, h: 0.2 }; detC.sens = 50; detC.on = true; detC.cdUntil = 0; detC.delay = 0; detC.cooldown = 1.5;
ok(abShouldFire(detC, 100, 1000) === true, "감지기: 기준선을 넘으면 트리거");
ok(abShouldFire(detC, 10, 1000) === false, "감지기: 기준선 아래면 무시");
abFire(detC, 1000);
ok(near(detC.cdUntil, 2500, 1), "감지기: 발동 후 쿨다운 설정", detC.cdUntil);
ok(abShouldFire(detC, 100, 2000) === false, "감지기: 쿨다운 중 재감지 차단");
ok(abShouldFire(detC, 100, 2600) === true, "감지기: 쿨다운이 지나면 다시 감지");
detC.on = false;
ok(abShouldFire(detC, 100, 9000) === false, "감지기: 꺼 두면 트리거 안 함");
detC.on = true;
ok(detC.fired >= 1 && abState.banner != null, "감지기: 발동하면 배너·음성 알림");

var r1 = abRoiRect({ x: 0.1, y: 0.2, w: 0.25, h: 0.1 }, 1920, 1080);
ok(r1.x === 192 && r1.y === 216 && r1.w === 480 && r1.h === 108, "ROI: 정규화 좌표 → 픽셀", JSON.stringify(r1));
var r2 = abRoiRect({ x: 0.99, y: 0.99, w: 0.5, h: 0.5 }, 100, 100);
ok(r2.x + r2.w <= 100 && r2.y + r2.h <= 100 && r2.w >= 1 && r2.h >= 1, "ROI: 화면 밖으로 넘어가지 않음", JSON.stringify(r2));
ok(typeof abOpenPopup === "function" && typeof abStartShare === "function" && typeof abStopAll === "function" && typeof abPick === "function", "자동 패링: 공유·영역·팝업 함수 존재");
var abHtml = document.getElementById("abDetCards").innerHTML;
ok(abHtml.indexOf("abCard-charge") >= 0 && abHtml.indexOf("abCard-sword2") >= 0 && abHtml.indexOf("돌진 패링") >= 0, "자동 패링: 카드 3장 렌더");
ok(abHtml.indexOf("data-ab-sens") >= 0 && abHtml.indexOf("data-ab-cd") >= 0 && abHtml.indexOf("data-ab-parry") >= 0, "자동 패링: 민감도·쿨다운·패링 입력 렌더");

/* ---- 4-1. 스타포스 직접 시뮬레이터 ---- */
var simCfg = { level: 200, start: 15, target: 22, starCatch: true, guard: {}, mvp: 0, pc: false,
  event: "none", spare: 0, autoRestore: true, restore: {}, rate: 2000 };
sfSimReset(simCfg);
ok(sfSim.star === 15 && sfSim.target === 22 && sfSim.cost === 0, "시뮬: 초기화(15→22성)", sfSim.star + "/" + sfSim.target);
var alwaysUp = function () { return 0; };
var k1 = sfSimStep(simCfg, alwaysUp);
ok(k1 === "up" && sfSim.star === 16 && sfSim.tries === 1, "시뮬: 성공하면 +1성", sfSim.star);
ok(sfSim.cost === sfAttemptCost(simCfg, 15, sfBaseCosts(200), false, false), "시뮬: 1회 비용이 기대값 비용식과 같음", sfSim.cost);
var alwaysFail = function () { return 0.5; };
var before = sfSim.cost;
var k2 = sfSimStep(simCfg, alwaysFail);
ok(k2 === "fail" && sfSim.star === 16 && sfSim.cost > before, "시뮬: 실패해도 성은 그대로·비용만 증가", sfSim.star);
sfSimReset(simCfg);
var k3 = sfSimStep(simCfg, function () { return 0.99; });
ok(k3 === "boom" && sfSim.booms === 1, "시뮬: 15성 파괴 → 파괴 수 증가", k3);
sfSimReset(simCfg);
var cfgGuard = { level: 200, start: 15, target: 22, starCatch: true, guard: { 15: true }, mvp: 0, pc: false,
  event: "none", spare: 0, autoRestore: true, restore: {}, rate: 2000 };
var k4 = sfSimStep(cfgGuard, function () { return 0.99; });
ok(k4 === "fail" && sfSim.booms === 0, "시뮬: 파괴방지 켜면 같은 난수에서도 파괴 없음", k4);
var cfg100 = { level: 200, start: 10, target: 12, starCatch: true, guard: {}, mvp: 0, pc: false,
  event: "guaranteed", spare: 0, autoRestore: true, restore: {}, rate: 2000 };
sfSimReset(cfg100);
var k5 = sfSimStep(cfg100, function () { return 0.999; });
ok(k5 === "up" && sfSim.star === 11, "시뮬: 10성 100% 이벤트는 실패 난수에도 성공", sfSim.star);
sfSimReset(simCfg);
sfSimStep(simCfg, alwaysUp);
renderSfSim(simCfg);
var simHtml = document.getElementById("sfSimLog").innerHTML;
ok(simHtml.indexOf("성공 15→16성") >= 0, "시뮬: 강화 기록 렌더");
ok(document.getElementById("sfSimStars").innerHTML.indexOf("★") >= 0, "시뮬: 별 표시 렌더");
ok(sfSimAutoToggle && typeof switchSfPane === "function", "시뮬: 자동·서브탭 함수 존재");

/* ---- 4-2. 경험치 루틴 ---- */
ok(expNeed(200) === 2207026470, "경험치표: 200→201", expNeed(200));
ok(expNeed(260) === 1731919984062, "경험치표: 260→261", expNeed(260));
ok(expNeed(267) === 2390008350999, "경험치표: 267→268", expNeed(267));
ok(expNeed(275) === 11377111255510, "경험치표: 275→276", expNeed(275));
ok(expNeed(285) === 99512176519276, "경험치표: 285→286 (구간 3배)", expNeed(285));
ok(expNeed(299) === 1737759854037637, "경험치표: 299→300", expNeed(299));
ok(expNeed(300) === 0 && expNeed(199) === 0, "경험치표: 범위 밖은 0");
ok(fmtExp(1731919984062) === "1.73조", "경험치 표기: 조", fmtExp(1731919984062));
ok(fmtExp(2207026470) === "22.07억", "경험치 표기: 억", fmtExp(2207026470));

/* 몬스터파크 — 레벨에 맞는 최고 지역 자동 선택 */
ok(expMpRegionFor(260).key === "cernium", "몬파: 260 → 세르니움", expMpRegionFor(260).key);
ok(expMpRegionFor(267).key === "arcs", "몬파: 267 → 아르크스", expMpRegionFor(267).key);
ok(expMpRegionFor(274).key === "odium" && expMpRegionFor(275).key === "dowonkyung", "몬파: 구간 경계 274/275");
ok(expMpRegionFor(299).key === "geardrak", "몬파: 299 → 기어드락", expMpRegionFor(299).key);
ok(expMpRegionFor(199) === null, "몬파: 200 미만은 지역 없음");
ok(near(expMpUnit(267, "sunday").exp, expMpUnit(267, "normal").exp * 1.5, 1), "몬파: 일요일 1.5배");
ok(near(expMpUnit(267, "special").exp, expMpUnit(267, "normal").exp * 4, 1), "몬파: 썬데이 4배");

/* 익스트림 몬스터파커 · 에픽던전 — 현재 레벨 경험치통 기준 % */
ok(near(expExtremeExp(267), expNeed(267) * 14.813 / 100, 1), "익몬: 267레벨 14.813%", expExtremeExp(267));
ok(expExtremeExp(259) === 0, "익몬: 260 미만은 0");
ok(near(expEpicExp("high_mountain", 267, 1), expNeed(267) * 13.372 / 100, 1), "에픽: 하이마운틴 267 기본", expEpicExp("high_mountain", 267, 1));
ok(near(expEpicExp("high_mountain", 267, 5), expEpicExp("high_mountain", 267, 1) * 5, 1), "에픽: 1단계는 5배");
ok(near(expEpicExp("high_mountain", 267, 9), expEpicExp("high_mountain", 267, 1) * 9, 1), "에픽: 2단계는 9배");
ok(expEpicExp("angler_company", 260, 1) === 0, "에픽: 270 미만 앵글러는 0");
ok(expEpicDefaultOn(267, "high_mountain") === true && expEpicDefaultOn(267, "angler_company") === false, "에픽: 해금된 가장 높은 던전만 기본 체크");
ok(expEpicDefaultOn(280, "nightmare_paradise") === true && expEpicDefaultOn(280, "high_mountain") === false, "에픽: 280은 악몽선경 기본");

/* 심볼 일퀘 — 해금 지역 자동 체크 */
ok(expSymbolUnlocked(267).length === 11, "심볼: 267레벨 해금 지역 11곳", expSymbolUnlocked(267).length);
ok(expSymbolUnlocked(267).some(function (s) { return s.key === "arcs"; }) && !expSymbolUnlocked(267).some(function (s) { return s.key === "odium"; }), "심볼: 267은 아르크스까지, 오디움은 잠김");
ok(expSymOn({}, expSymbolInfo("cernium"), 267) === true && expSymOn({}, expSymbolInfo("odium"), 267) === false, "심볼: 기본은 해금 지역만 켜짐");
ok(expSymOn({ sym: { cernium: false } }, expSymbolInfo("cernium"), 267) === false, "심볼: 사용자가 끄면 꺼짐 유지");

/* 루틴 합산 */
var rc = expRoutineCompute({
  level: 267, pct: 12.5, target: 270, burn: 0, event: false, sym: { cernium: true, arcs: true },
  mp: { on: true, runs: 7, mode: "normal" }, extreme: true,
  epic: { high_mountain: { on: true, tier: 1 } }
});
var mpItem = rc.items.filter(function (i) { return i.key === "mp"; })[0];
var exItem = rc.items.filter(function (i) { return i.key === "extreme"; })[0];
var hiItem = rc.items.filter(function (i) { return i.key === "epic:high_mountain"; })[0];
ok(rc.items.length === 14, "루틴: 몬파·익몬·에픽 + 심볼 11곳 = 14항목", rc.items.length);
ok(rc.items.filter(function (i) { return i.key.indexOf("sym:") === 0; }).length === 11, "루틴: 해금 심볼 11곳 자동 체크");
ok(near(mpItem.exp, expMpUnit(267, "normal").exp * 7, 1), "루틴: 몬스터파크 7판", mpItem.exp);
ok(near(mpItem.pct, 13.01, 0.01), "루틴: 몬파 7판은 13.01%", mpItem.pct);
ok(near(exItem.exp, expExtremeExp(267), 1) && exItem.weekly === true, "루틴: 익몬은 주간 항목");
ok(near(hiItem.exp, expEpicExp("high_mountain", 267, 1), 1) && hiItem.weekly === true, "루틴: 에픽던전은 주간 항목");
var symExp = expSymbolUnlocked(267).reduce(function (a, s) { return a + s.exp; }, 0);
ok(near(rc.daily, mpItem.exp + symExp, 1), "루틴: 일일 = 몬파 + 심볼", rc.daily);
ok(near(rc.weekly, exItem.exp + hiItem.exp, 1), "루틴: 주간 = 익몬 + 에픽", rc.weekly);
ok(near(rc.today, rc.daily + rc.weekly, 1), "루틴: 오늘 합계 = 일일 + 주간");
ok(near(rc.todayPct, rc.today / expNeed(267) * 100, 1e-9), "루틴: 오늘 %는 현재 레벨 경험치통 기준", rc.todayPct);
ok(near(rc.avg, rc.daily + rc.weekly / 7, 1), "루틴: 하루 평균은 주간을 7로 나눔");
ok(rc.after.ups === 0 && near(rc.after.pct, 12.5 + rc.todayPct, 1e-9), "루틴: 예상 경험치% = 현재 + 오늘%");
ok(near(rc.daysNext, (expNeed(267) * 0.875) / rc.avg, 1e-9), "루틴: 다음 레벨까지 일수", rc.daysNext);
ok(rc.items.every(function (i) { return i.pct > 0; }), "루틴: 항목마다 %가 붙음");

/* 이벤트 +25% — 몬파·심볼·익몬에만 */
var rcEv = expRoutineCompute({
  level: 267, pct: 0, target: 268, burn: 0, event: true, sym: { cernium: true },
  mp: { on: true, runs: 1, mode: "normal" }, extreme: true, epic: { high_mountain: { on: true, tier: 1 } }
});
var mpEv = rcEv.items.filter(function (i) { return i.key === "mp"; })[0];
var exEv = rcEv.items.filter(function (i) { return i.key === "extreme"; })[0];
var hiEv = rcEv.items.filter(function (i) { return i.key === "epic:high_mountain"; })[0];
ok(near(mpEv.exp, expMpUnit(267, "normal").exp * 1.25, 1), "이벤트: 몬파 ×1.25");
ok(near(exEv.exp, expExtremeExp(267) * 1.25, 1), "이벤트: 익몬 ×1.25");
ok(near(hiEv.exp, expEpicExp("high_mountain", 267, 1), 1), "이벤트: 에픽던전은 그대로");

/* 잠김·범위 처리 */
var rcLock = expRoutineCompute({ level: 245, pct: 0, target: 246, burn: 0, event: false, sym: { odium: true }, mp: { on: true, runs: 9, mode: "normal" }, extreme: true, epic: { high_mountain: { on: true, tier: 1 } } });
ok(rcLock.items.length === 8 && rcLock.items[0].key === "mp" && rcLock.items.slice(1).every(function (i) { return i.key.indexOf("sym:") === 0; }), "루틴: 245는 몬파 + 아케인 심볼 7곳, 잠긴 콘텐츠는 빠짐", rcLock.items.length);
ok(near(rcLock.items[0].exp, expMpRegionFor(245).normal * 7, 1), "루틴: 판수는 7판을 넘지 않음");
var symOff = {};
EXP_SYMBOL_DAILIES.forEach(function (s) { symOff[s.key] = false; });
var rcNone = expRoutineCompute({ level: 267, pct: 0, target: 268, burn: 0, event: false, mp: { on: false }, extreme: false, epic: {}, sym: symOff });
ok(rcNone.today === 0 && rcNone.daysNext === Infinity, "루틴: 아무것도 안 고르면 일수는 -");

/* 목표까지 총 경험치 */
var cost = expCostTo(256, 0, 260, 0);
ok(near(cost.total, expNeed(256) + expNeed(257) + expNeed(258) + expNeed(259), 1), "목표: 256→260 총 경험치", cost.total);
ok(expCostTo(260, 50, 261, 0).total === expNeed(260) * 0.5, "목표: 50%면 절반");

/* 닉네임 검색 → 레벨·경험치% 반영 */
var applied = expApplyCharacter({ name: "쿠오재우모야", world: "엘리시움", job: "렌", level: 267, exp_rate: "12.34", image: "" });
ok(applied === true, "검색: 267레벨 캐릭터 반영");
ok(document.getElementById("expLevel").value === "267", "검색: 레벨 자동 입력", document.getElementById("expLevel").value);
ok(document.getElementById("expPct").value === "12.34", "검색: 경험치% 자동 입력", document.getElementById("expPct").value);
ok(document.getElementById("expCharName").textContent === "쿠오재우모야", "검색: 캐릭터 카드 렌더");
ok(document.getElementById("expCharLv").textContent === "Lv.267", "검색: 카드 레벨 표시");
ok(document.getElementById("expTarget").value === "268", "검색: 목표 레벨은 현재+1로 보정", document.getElementById("expTarget").value);
ok(expApplyCharacter({ name: "저레벨", level: 120, exp_rate: "0" }) === false, "검색: 200 미만은 거절");
ok(document.getElementById("expSearchNote").textContent.indexOf("200") >= 0, "검색: 200레벨 안내 문구");

/* 화면 렌더 */
renderExp();
ok(document.getElementById("expMpExp").textContent !== "-", "렌더: 몬파 행 경험치 표시", document.getElementById("expMpExp").textContent);
ok(String(document.getElementById("expTotalPct").textContent).charAt(0) === "+", "렌더: 오늘 합계 % 표시", document.getElementById("expTotalPct").textContent);
ok(document.getElementById("expBreakBody").innerHTML.indexOf("몬스터파크") >= 0, "렌더: 항목별 표에 몬스터파크");
ok(document.getElementById("expForecast").textContent.indexOf("→") >= 0, "렌더: 예상 경험치 문장", document.getElementById("expForecast").textContent);
ok(document.getElementById("expSymGrid").innerHTML.indexOf("세르니움") >= 0, "렌더: 심볼 지역 칩");
ok(document.getElementById("expEpicRows").innerHTML.indexOf("하이마운틴") >= 0, "렌더: 에픽던전 행");
ok(typeof expSearchCharacter === "function" && typeof expRoutineCompute === "function", "함수: 검색·계산 노출");
expSearchNotice("테스트 안내", true);
ok(document.getElementById("expSearchNote").textContent === "테스트 안내", "검색: 안내 문구 갱신");

/* ---- 4-2b. 전역 캐릭터 바 · 멀티 탭 연동 ---- */
var CHAR_PAIRS = [
  ["fieldLevel", "fieldPct"], ["expoptLevel", "expoptPct"], ["mpLevel", "mpPct"], ["epicLevel", "epicPct"],
  ["berryLevel", "berryPct"], ["couponLevel", "couponPct"], ["elixirLevel", "elixirPct"], ["afkLevel", "afkPct"]
];
ok(CHAR_TABS.length === 8 && CHAR_TABS.indexOf("berry") >= 0 && CHAR_TABS.indexOf("mp") >= 0 && CHAR_TABS.indexOf("exp") === -1,
  "캐릭터 바: 레벨·경험치 탭 8곳에 표시(경험치 계산기는 자체 카드)", CHAR_TABS.join(","));
var chNow = charLoad();
ok(!!chNow && chNow.name === "쿠오재우모야" && chNow.level === 267 && near(chNow.pct, 12.34, 1e-9), "연동: 검색한 캐릭터를 기억", chNow && (chNow.name + " " + chNow.level));
ok(String(store.get("mb_char")).indexOf("쿠오재우모야") >= 0, "연동: localStorage mb_char 저장");
CHAR_PAIRS.forEach(function (p) {
  var lvSel = document.getElementById(p[0]), pctIn = document.getElementById(p[1]);
  ok(lvSel.value === "267" && pctIn.value === "12.34", "연동: " + p[0] + " 레벨·경험치 자동 입력", lvSel.value + " / " + pctIn.value);
});
ok(document.getElementById("charBarName").textContent === "쿠오재우모야", "바: 닉네임", document.getElementById("charBarName").textContent);
ok(document.getElementById("charBarLv").textContent === "Lv.267" && document.getElementById("charBarPct").textContent === "12.34%",
  "바: 레벨·경험치%", document.getElementById("charBarLv").textContent + " " + document.getElementById("charBarPct").textContent);
ok(document.getElementById("charBarCard").hidden === false && document.getElementById("charBarBtns").hidden === false, "바: 캐릭터 배지·버튼 보임");
ok(document.getElementById("charBarInput").placeholder.indexOf("다른 닉네임") >= 0, "바: 다른 닉네임으로 변경 안내", document.getElementById("charBarInput").placeholder);
charBarSync("calc");
ok(document.getElementById("charBar").hidden === true, "바: 수익 탭에서는 숨김");
charBarSync("berry");
ok(document.getElementById("charBar").hidden === false, "바: 딸기 농장 탭에서 보임");
/* 페이지를 다시 열었을 때(init) 연동 복원 */
setTab("berry", { scroll: false });
charLoaded = false; charCur = null; charOver = {};
charInit();
ok(document.getElementById("charBar").hidden === false && document.getElementById("charBarName").textContent === "쿠오재우모야", "재방문: 딸기 농장 탭에 캐릭터 바 복원");
ok(document.getElementById("berryLevel").value === "267" && document.getElementById("berryPct").value === "12.34", "재방문: 검색 없이 레벨·경험치 자동 입력", document.getElementById("berryLevel").value);

/* 탭 하나만 직접 조정해도 그 탭은 유지, 적용 버튼으로 되돌림 */
document.getElementById("berryLevel").value = "270";
document.getElementById("berryPct").value = "5";
charMarkManual("berry");
ok(charOver.berry && charOver.berry.level === 270 && near(charOver.berry.pct, 5, 1e-9), "수동 조정: 딸기 농장 탭 값 기억", JSON.stringify(charOver.berry));
charApplyAll(false);
ok(document.getElementById("berryLevel").value === "270" && document.getElementById("berryPct").value === "5", "수동 조정: 다른 탭 값에 덮어쓰지 않음", document.getElementById("berryLevel").value);
ok(document.getElementById("mpLevel").value === "267" && document.getElementById("afkPct").value === "12.34", "수동 조정: 나머지 탭은 캐릭터 유지");
ok(String(store.get("mb_char_over")).indexOf("berry") >= 0, "수동 조정: localStorage mb_char_over 저장");
/* 새로고침(페이지 다시 열기) 시뮬레이션 */
charLoaded = false; charCur = null; charOver = {};
charLoad();
charApplyAll(false);
ok(document.getElementById("berryLevel").value === "270" && document.getElementById("berryPct").value === "5", "새로고침: 캐릭터·수동 조정 값 유지", document.getElementById("berryLevel").value);
ok(!!charCur && charCur.name === "쿠오재우모야", "새로고침: 연동 캐릭터 복원");
/* 내 캐릭터 적용 */
charApplyCurrent();
ok(document.getElementById("berryLevel").value === "267" && document.getElementById("berryPct").value === "12.34", "내 캐릭터 적용: 수동 조정 되돌림", document.getElementById("berryLevel").value);
ok(!charOver.berry && !store.get("mb_char_over"), "내 캐릭터 적용: 수동 표시 삭제");
ok(document.getElementById("charBarNote").textContent.indexOf("267") >= 0, "바: 적용 안내 문구", document.getElementById("charBarNote").textContent);
/* 레벨 select는 다시 그려도 고른 값을 덮어쓰지 않음 */
var selKept = { options: [{ value: "200" }], value: "270", innerHTML: "", setAttribute: function () {}, getAttribute: function () { return null; } };
fillLvSelect(selKept, 260);
ok(selKept.value === "270", "레벨 선택: 다시 그려도 고른 레벨 유지", selKept.value);
var selFresh = { options: [], value: "", innerHTML: "", setAttribute: function () {}, getAttribute: function () { return null; } };
fillLvSelect(selFresh, 260);
ok(selFresh.value === "260", "레벨 선택: 처음 그릴 때 기본 레벨", selFresh.value);
/* 연동 해제 */
charUnlink();
ok(!store.get("mb_char") && !store.get("mb_char_over"), "연동 해제: 저장 삭제");
ok(document.getElementById("mpLevel").value === "267", "연동 해제: 탭 값은 그대로 남김", document.getElementById("mpLevel").value);
ok(document.getElementById("charBarCard").hidden === true && document.getElementById("charBarBtns").hidden === true, "바: 해제하면 배지 숨김");
ok(document.getElementById("charBarInput").placeholder.indexOf("연동") >= 0, "바: 해제 후 다시 닉네임 안내", document.getElementById("charBarInput").placeholder);
charLoaded = false; charCur = null;
ok(charLoad() === null, "연동 해제: 다시 열어도 캐릭터 없음");

/* ---- 4-3. MVP작 계산기 ---- */
ok(mvpGradeOf(0) === null, "MVP등급: 15만 미만은 등급 없음");
ok(mvpGradeOf(150000).key === "bronze", "MVP등급: 15만 = 브론즈");
ok(mvpGradeOf(299999).key === "bronze" && mvpGradeOf(300000).key === "silver", "MVP등급: 30만 = 실버");
ok(mvpGradeOf(2500000).key === "black", "MVP등급: 250만 = 블랙");
ok(mvpGradeByKey("없음").key === "dia", "MVP등급: 알 수 없는 키는 다이아 기본");
ok(MVP_GRADES[1].need === 300000 && MVP_GRADES[3].star === 10, "MVP등급: 기준 금액·스타 할인 데이터");
mvpRows = [{ name: "로얄스타일", cash: 3300, qty: 1, price: 2 }];
var m1 = mvpCompute({ spent: 0, target: "silver", chargeRate: 93, mesoRate: 1600, fee: 5, marketRate: 2300 });
ok(near(m1.rows[0].paid, 3300 * 0.93, 1e-9), "MVP작: 투입 현금 = 캐시×충전비율", m1.rows[0].paid);
ok(near(m1.rows[0].back, 2 * 0.95 * 1600, 1e-9), "MVP작: 회수 = 판매가×수수료 제외×시세", m1.rows[0].back);
ok(near(m1.totals.rate, (2 * 0.95 * 1600) / (3300 * 0.93), 1e-9), "MVP작: 회수율", m1.totals.rate);
ok(m1.needCash === 300000 && near(m1.needPaid, 279000, 1e-9), "MVP작: 목표 등급까지 필요한 캐시", m1.needCash);
mvpRows = [{ name: "a", cash: 10000, qty: 2, price: 10 }, { name: "b", cash: 5000, qty: 1, price: 5 }];
var m2 = mvpCompute({ spent: 200000, target: "gold", chargeRate: 100, mesoRate: 2000, fee: 3, marketRate: 2000 });
ok(m2.totals.cash === 25000 && near(m2.totals.meso, 20 * 0.97 + 5 * 0.97, 1e-9), "MVP작: 여러 행 합계", m2.totals.cash);
ok(near(m2.totals.back, (20 * 0.97 + 5 * 0.97) * 2000, 1e-9), "MVP작: 총 회수 금액", m2.totals.back);
ok(m2.cur.key === "bronze" && m2.needCash === 400000, "MVP작: 현재 등급·남은 금액", m2.cur.key + "/" + m2.needCash);
mvpRows = [];
var m3 = mvpCompute({ spent: 0, target: "silver", chargeRate: 93, mesoRate: 1600, fee: 5, marketRate: 2300 });
ok(m3.totals.paid === 0 && m3.outlay === m3.needPaid, "MVP작: 아이템이 없으면 실지출 = 투입액", m3.outlay);
renderMvp();
ok(document.getElementById("mvpBenefitBody").innerHTML.indexOf("실버") >= 0, "MVP작: 등급 혜택 표 렌더");

/* ③ 캐시템 표 빠른 추가 버튼 — 원더베리 · 부티크 */
mvpRows = [];
mvpAddBerry();
ok(mvpRows.length === 1 && mvpRows[0].name === "위습의 원더베리" && mvpRows[0].cash === 5400 && mvpRows[0].qty === 1,
  "빠른추가: 원더베리 5,400 C 1개", JSON.stringify(mvpRows[0]));
mvpAddBoutique();
ok(mvpRows.length === 2 && mvpRows[1].name === "부티크 기프트" && mvpRows[1].cash === 3300 && mvpRows[1].qty === 1,
  "빠른추가: 부티크 3,300 C 1개", JSON.stringify(mvpRows[1]));
mvpAddBerry();
ok(mvpRows.length === 3 && mvpRows[2].cash === 5400, "빠른추가: 같은 상품도 누를 때마다 한 행씩", mvpRows.length);
ok(JSON.parse(store.get("mb_mvp_rows")).length === 3, "빠른추가: localStorage에 저장");
var qa = mvpCompute({ spent: 0, target: "silver", chargeRate: 93, mesoRate: 1600, fee: 5, marketRate: 2300 });
ok(qa.totals.cash === 5400 + 3300 + 5400 && near(qa.totals.paid, 14100 * 0.93, 1e-9),
  "빠른추가: 종합 결과에 합산", qa.totals.cash);
mvpRows = [];

/* ---- 4-3b. 원더베리 · 부티크 (가챠형 캐시템) ---- */
ok(GACHA_PRODUCTS.berry.packs[0].cash === 5400 && GACHA_PRODUCTS.berry.packs[0].qty === 1,
  "원더베리: 단품 5,400 캐시");
ok(GACHA_PRODUCTS.berry.packs[1].cash === 54000 && GACHA_PRODUCTS.berry.packs[1].qty === 11,
  "원더베리: 11개 54,000 캐시", GACHA_PRODUCTS.berry.packs[1].cash);
ok(gachaPackOf("berry", "m11").cash / gachaPackOf("berry", "m11").qty === 54000 / 11,
  "원더베리: 11개 묶음 개당 4,909캐시");
ok(GACHA_PRODUCTS.boutique.packs[0].cash === 3300, "부티크: 기프트 1개 3,300 캐시");
ok(GACHA_PRODUCTS.berry.cashOnly === true && GACHA_PRODUCTS.boutique.cashOnly === true,
  "가챠: 두 상품 모두 넥슨캐시 전용");
var pb = GACHA_PRODUCTS.berry.prob;
ok(pb.rare === 0.0996 && pb.normal === 0.6 && pb.item === 0.3004, "원더베리: 9.96 / 60 / 30.04");
ok(near(pb.rare + pb.normal + pb.item, 1, 1e-9), "원더베리: 확률 합 100%", pb.rare + pb.normal + pb.item);
ok(near(gachaEv(GACHA_TICKETS), 2.4199, 1e-9), "부티크: 일반 기대 티켓 2.4199", gachaEv(GACHA_TICKETS));
ok(near(gachaEv(GACHA_TICKETS_FEVER), 5.491, 1e-9), "부티크: 피버 기대 티켓 5.491(2배 전)", gachaEv(GACHA_TICKETS_FEVER));
ok(near(gachaEv(GACHA_TICKETS), 2.4199, 1e-9) && near(GACHA_TICKETS.reduce(function (a, r) { return a + r.p; }, 0), 1, 1e-9),
  "부티크: 일반 확률표 합 100%");
ok(near(GACHA_TICKETS_FEVER.reduce(function (a, r) { return a + r.p; }, 0), 1, 1e-9), "부티크: 피버 확률표 합 100%");
ok(near(gachaTicketsPerGift(true), 3.27611, 1e-6), "부티크: 피버 포함 1회당 3.276개", gachaTicketsPerGift(true));
ok(near(gachaTicketsPerGift(false), 2.4199, 1e-9), "부티크: 피버 없으면 2.4199개");
ok(near(gachaTicketsPerGift(true), (gachaEv(GACHA_TICKETS) * 9 + gachaEv(GACHA_TICKETS_FEVER) * 2) / 10, 1e-9),
  "부티크: 10회 중 9회 일반 + 1회 피버(2배)");
ok(near(gachaBase("berry", "m11", 22).cash, 108000, 1e-9), "원더베리: 22개 = 108,000 캐시", gachaBase("berry", "m11", 22).cash);
ok(near(gachaBase("berry", "m1", 1).cash, 5400, 1e-9) && gachaBase("berry", "이상한값", 1).cash === 5400,
  "원더베리: 잘못된 묶음은 기본값");

var gb = gachaBerryCompute({ pack: "m11", count: 11, black: 5, normal: 0.3, item: 0.05, charge: 93, mesoRate: 1600, fee: 5 });
var gbMeso = 11 * 0.0996 * 5 + 11 * 0.6 * 0.3 + 11 * 0.3004 * 0.05;
ok(gb.cash === 54000 && near(gb.paid, 54000 * 0.93, 1e-9), "원더베리: 총 캐시·투입 현금", gb.cash + "/" + gb.paid);
ok(near(gb.nBlack, 1.0956, 1e-9) && near(gb.nNormal, 6.6, 1e-9) && near(gb.nItem, 3.3044, 1e-9),
  "원더베리: 기대 획득량", gb.nBlack.toFixed(4) + "/" + gb.nNormal + "/" + gb.nItem.toFixed(4));
ok(near(gb.mesoEok, gbMeso, 1e-9), "원더베리: 기대 메소", gb.mesoEok.toFixed(5));
ok(near(gb.back, gbMeso * 0.95 * 1600, 1e-9), "원더베리: 수수료·시세 반영 회수", gb.back.toFixed(2));
ok(near(gb.rate, (gbMeso * 0.95 * 1600) / (54000 * 0.93), 1e-9), "원더베리: 회수율", (gb.rate * 100).toFixed(2) + "%");
ok(near(gachaBerryCompute({ pack: "m11", count: 11, black: gb.breakEven, normal: 0.3, item: 0.05, charge: 93, mesoRate: 1600, fee: 5 }).rate, 1, 1e-9),
  "원더베리: 본전 시세를 넣으면 회수율 100%", gb.breakEven.toFixed(3) + "억");
ok(gb.breakEven > 0 && isFinite(gb.breakEven), "원더베리: 본전 블랙 시세를 역산", gb.breakEven.toFixed(2) + "억");
ok(gachaBerryCompute({ pack: "m11", count: 11, black: 0, normal: 0, item: 0, charge: 93, mesoRate: 1600, fee: 5 }).priced === false,
  "원더베리: 시세 0이면 미계산");

var gq = gachaBoutiqueCompute({ count: 10, tickets: 0, fever: true, need: 180, price: 10, charge: 93, mesoRate: 1600, fee: 5 });
var gqTickets = gachaTicketsPerGift(true) * 10;
ok(gq.cash === 33000 && near(gq.tickets, gqTickets, 1e-9), "부티크: 10회 33,000 캐시·기대 티켓", gq.tickets.toFixed(2));
ok(near(gq.perTicket, 3.27611, 1e-6), "부티크: 티켓 0이면 공식 기대값", gq.perTicket);
ok(near(gq.mesoEok, gqTickets * (10 / 180), 1e-9), "부티크: 티켓→아이템 환산 메소", gq.mesoEok.toFixed(3));
ok(near(gq.back, gqTickets * (10 / 180) * 0.95 * 1600, 1e-9), "부티크: 수수료·시세 반영 회수");
ok(near(gq.rate, (gqTickets * (10 / 180) * 0.95 * 1600) / (33000 * 0.93), 1e-9), "부티크: 회수율", (gq.rate * 100).toFixed(2) + "%");
ok(near(gq.perTicketCash, 3300 / gachaTicketsPerGift(true), 1e-9), "부티크: 티켓 1개당 캐시", gq.perTicketCash.toFixed(1));
ok(near(gachaBoutiqueCompute({ count: 10, tickets: gq.perTicket, need: 180, price: gq.breakEven, charge: 93, mesoRate: 1600, fee: 5 }).rate, 1, 1e-9),
  "부티크: 본전 아이템 시세면 회수율 100%", gq.breakEven.toFixed(2) + "억");
ok(gachaBoutiqueCompute({ count: 10, tickets: 3.28, need: 180, price: 0, charge: 93, mesoRate: 1600, fee: 5 }).priced === false,
  "부티크: 시세 0이면 미계산");
ok(gachaBoutiqueCompute({ count: 10, tickets: 3.28, need: 0, price: 10, charge: 93, mesoRate: 1600, fee: 5 }).need === 1,
  "부티크: 필요 티켓 0이면 1로 보정");
ok(near(gachaBoutiqueCompute({ count: 10, tickets: 3.28, fever: false, need: 180, price: 10, charge: 93, mesoRate: 1600, fee: 5 }).tickets, 32.8, 1e-9),
  "부티크: 직접 넣은 기대 티켓을 그대로 사용");

ok(gachaPct(0.1764) === "17.6%" && gachaOutlay(-2507).indexOf("이익") === 0 && gachaOutlay(2507).indexOf("이익") < 0,
  "가챠: 음수 실지출은 이익으로 표기", gachaOutlay(-2507));
ok(BOUTIQUE_EXCHANGE.length >= 20, "부티크: 교환 목록 20종 이상", BOUTIQUE_EXCHANGE.length);
ok(BOUTIQUE_EXCHANGE.some(function (x) { return x.name === "부티크 헤어 쿠폰" && x.need === 180; }), "부티크: 헤어 쿠폰 180티켓");
ok(BOUTIQUE_EXCHANGE.some(function (x) { return x.name === "커스텀 스킨 쿠폰" && x.need === 130; }), "부티크: 스킨 쿠폰 130티켓");
ok(BOUTIQUE_EXCHANGE.some(function (x) { return x.need === 240 && x.name.indexOf("하트 이펙트") >= 0; }), "부티크: 하트 이펙트 240티켓");
ok(BOUTIQUE_EXCHANGE.every(function (x) { return x.need > 0 && x.name; }), "부티크: 교환 목록 값 이상 없음");
ok(document.getElementById("gqItem").innerHTML.indexOf("커스텀 스킨 쿠폰") >= 0, "부티크: 교환 목록 셀렉트 렌더");

mvpRows = [{ name: "로얄스타일", cash: 3300, qty: 1, price: 2 }];
ok(gachaApply("berry") === true && mvpRows.length === 2 && mvpRows[1].cash === 54000,
  "원더베리: ③ 캐시템 표에 반영", mvpRows.length + "행");
ok(near(mvpRows[1].price, gb.mesoEok, 1e-3) && mvpRows[1].name === "위습의 원더베리 11개",
  "원더베리: 표에 기대 메소가 들어감", mvpRows[1].price);
ok(gachaApply("berry") === true && mvpRows.length === 2, "원더베리: 같은 이름은 교체(중복 방지)");
ok(gachaApply("boutique") === true && mvpRows.length === 3 && mvpRows[2].cash === 33000,
  "부티크: ③ 캐시템 표에 반영", mvpRows.length + "행");
var applied = mvpCompute({ spent: 0, target: "silver", chargeRate: 93, mesoRate: 1600, fee: 5, marketRate: 2300 });
ok(near(applied.totals.cash, 3300 + 54000 + 33000, 1e-9), "가챠: 표 합계에 캐시가 더해짐", applied.totals.cash);
ok(applied.totals.rate > 0, "가챠: 표 회수율에 기대값이 반영", (applied.totals.rate * 100).toFixed(1) + "%");
mvpRows = [{ name: "로얄스타일", cash: 3300, qty: 1, price: 0 }];
gachaApply("berry");
ok(document.getElementById("gbStatus").textContent.indexOf("반영") >= 0, "원더베리: 반영 안내 문구");
gachaView("boutique");
ok(document.getElementById("gachaBerry").hidden === true && document.getElementById("gachaBoutique").hidden === false,
  "가챠: 상품 탭 전환");
gachaView("berry");
ok(document.getElementById("gachaBerry").hidden === false && document.getElementById("gachaBoutique").hidden === true,
  "가챠: 원더베리 탭으로 복귀");
gachaPaint();
ok(document.getElementById("gbCash").textContent.replace(/,/g, "").indexOf("54000") >= 0, "원더베리: 화면 렌더(총 캐시)", document.getElementById("gbCash").textContent);
ok(document.getElementById("gbRate").textContent.indexOf("%") >= 0, "원더베리: 화면 렌더(회수율)", document.getElementById("gbRate").textContent);
ok(document.getElementById("gbBreak").textContent.indexOf("억") >= 0, "원더베리: 화면 렌더(본전 시세)", document.getElementById("gbBreak").textContent);
ok(document.getElementById("gqTicketTotal").textContent.indexOf("32.76") >= 0, "부티크: 화면 렌더(기대 티켓)", document.getElementById("gqTicketTotal").textContent);
ok(document.getElementById("gqPerTicket").textContent.indexOf("C") >= 0, "부티크: 화면 렌더(티켓 1개당)", document.getElementById("gqPerTicket").textContent);
ok(document.getElementById("gqRate").textContent.indexOf("%") >= 0, "부티크: 화면 렌더(회수율)", document.getElementById("gqRate").textContent);
var gsync = gachaSyncTickets();
ok(near(gsync, 3.276, 1e-3) && document.getElementById("gqTickets").value === String(Math.round(gsync * 1000) / 1000),
  "부티크: 피버 체크에 맞춰 기대 티켓 동기화", gsync);

/* ---- 4-4. 재획 일지 ---- */
ok(near(journalProfit({ meso: 5, sol: 8, cost: 0.5 }), 5 + 8 * 25000000 / 1e8 - 0.5, 1e-9), "일지: 실수익 = 메소+조각×시세-소재비", journalProfit({ meso: 5, sol: 8, cost: 0.5 }));
journalRows = [];
document.getElementById("jnDate").value = "2026-12-10";
document.getElementById("jnHours").value = "2";
document.getElementById("jnMeso").value = "5";
document.getElementById("jnSol").value = "8";
document.getElementById("jnCost").value = "0.5";
document.getElementById("jnMemo").value = "테스트";
journalAdd();
ok(journalRows.length === 1 && journalRows[0].meso === 5, "일지: 기록 추가", journalRows.length);
ok(store.get("mb_journal").indexOf("테스트") >= 0, "일지: localStorage 저장");
ok(document.getElementById("jnList").innerHTML.indexOf("2026-12-10") >= 0, "일지: 목록 렌더");
ok(document.getElementById("jnMonth").textContent !== "-", "일지: 이번 달 합계 표시", document.getElementById("jnMonth").textContent);

/* ---- 4-5. 쿠폰·도핑 타이머 ---- */
tmTimers = [];
tmAdd("경험치 쿠폰", 30);
ok(tmLoad().length === 1 && tmLoad()[0].running === true, "타이머: 추가하면 바로 시작");
ok(near((tmLoad()[0].endAt - Date.now()) / 1000, 1800, 30), "타이머: 30분 = 1800초", (tmLoad()[0].endAt - Date.now()) / 1000);
tmPause(tmLoad()[0]);
ok(tmLoad()[0].running === false && tmLoad()[0].remain > 1700, "타이머: 일시정지 후 남은 시간 유지", tmLoad()[0].remain);
tmToggleIdx(0);
ok(tmLoad()[0].running === true, "타이머: 다시 시작");
ok(store.get("mb_timers").indexOf("경험치 쿠폰") >= 0, "타이머: localStorage 저장");
ok(document.getElementById("tmList").innerHTML.indexOf("경험치 쿠폰") >= 0, "타이머: 목록 렌더");
tmRenderResets();
ok(document.getElementById("tmDaily").textContent !== "-", "타이머: 일일 리셋 카운트다운", document.getElementById("tmDaily").textContent);
tmDeleteIdx(0);
ok(tmLoad().length === 0, "타이머: 삭제");

/* ---- 결과 출력 ---- */
__RESULT__ = JSON.stringify({ ok: __ok, fail: __fail, lines: __lines });
"""


def main() -> int:
    html = HTML.read_text(encoding="utf-8")
    scripts = re.findall(r"<script(?![^>]*application/ld\+json)[^>]*>(.*?)</script>", html, re.S)
    failures = 0

    # 1) 문법 검사
    for i, s in enumerate(scripts):
        try:
            esprima.parseScript(s)
        except Exception as e:  # noqa: BLE001
            print(f"SYNTAX FAIL block {i}: {e}")
            failures += 1
    if failures:
        return 1
    print(f"JS 문법: OK ({len(scripts)}개 블록)")

    # 2) JSON-LD
    for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        json.loads(s)
    print("JSON-LD: OK")

    py_ok = 0
    py_fail = 0

    def check(cond, name, extra=""):
        nonlocal py_ok, py_fail
        if cond:
            py_ok += 1
            print("PASS  " + name + (("  · " + str(extra)) if extra else ""))
        else:
            py_fail += 1
            print("FAIL  " + name + (("  · " + str(extra)) if extra else ""))

    # 0) 페이지 마크업
    for needle, name in (
        ('id="expName"', "페이지: 닉네임 검색 입력칸"),
        ('id="expSearchBtn"', "페이지: 불러오기 버튼"),
        ('id="expSymGrid"', "페이지: 심볼 일일 퀘스트 칩 영역"),
        ('id="expEpicRows"', "페이지: 에픽던전 행 영역"),
        ('id="expTotalPct"', "페이지: 오늘 합계 % 표시"),
        ("익스트림 몬스터파커", "페이지: 익스트림 몬스터파커 행"),
        ("아직 넥슨 API 키 연결 전입니다", "페이지: API 키 미설정 안내 문구"),
        ("/api/nexon?action=character&name=", "페이지: 프록시 호출 경로"),
        ("mb_exp_routine", "페이지: 루틴 설정 저장 키"),
        ('id="charBar"', "페이지: 전역 캐릭터 바"),
        ('id="charBarCard"', "페이지: 캐릭터 배지"),
        ('id="charBarInput"', "페이지: 바 안 닉네임 입력칸"),
        ('id="charBarApply"', "페이지: 내 캐릭터 적용 버튼"),
        ('id="charBarRefresh"', "페이지: 새로고침 버튼"),
        ('"mb_char"', "페이지: 캐릭터 저장 키"),
        ('"mb_char_over"', "페이지: 탭별 수동 조정 저장 키"),
        ("position: sticky; top: 0; z-index: 45", "페이지: 캐릭터 바 상단 고정 스타일"),
        ('id="mvpAddRoyal"', "페이지: ③ 캐시템 빠른 추가 — 로얄스타일"),
        ('id="mvpAddBerry"', "페이지: ③ 캐시템 빠른 추가 — 원더베리"),
        ('id="mvpAddBoutique"', "페이지: ③ 캐시템 빠른 추가 — 부티크"),
        ("+ 원더베리 (5,400 C)", "페이지: 원더베리 버튼 문구"),
        ("+ 부티크 (3,300 C)", "페이지: 부티크 버튼 문구"),
        (".mvp-table { table-layout: fixed; }", "페이지: ③ 캐시템 표 열 폭 고정"),
        (".mvp-table th:nth-child(2), .mvp-table td:nth-child(2) { width: 59px; }", "페이지: 캐시 칸 폭 59px"),
    ):
        check(needle in html, name)

    # 0-2) 넥슨 프록시
    check(API.exists(), "프록시: api/nexon.js 존재")
    api_src = API.read_text(encoding="utf-8") if API.exists() else ""
    if api_src:
        try:
            esprima.parseScript(api_src)
            check(True, "프록시: JS 문법")
        except Exception as e:  # noqa: BLE001
            check(False, "프록시: JS 문법", e)
        check("process.env.NEXON_API_KEY" in api_src, "프록시: 환경변수에서 키를 읽음")
        check("x-nxopen-api-key" in api_src, "프록시: x-nxopen-api-key 헤더 사용")
        check('"NEXON_API_KEY_NOT_CONFIGURED"' in api_src, "프록시: 키 미설정 503 코드")
        for path in ("/id", "/character/basic", "/character/stat", "/user/union", "/character/symbol"):
            check('"' + path + '"' in api_src, "프록시: 화이트리스트 " + path)

        HARNESS = r"""
function __mkres() {
  return { statusCode: 0, headers: {}, body: "",
    setHeader: function (k, v) { this.headers[k] = v; },
    end: function (b) { this.body = b || ""; } };
}
function __call(req) {
  var r = __mkres();
  module.exports(req, r);
  var body = null;
  try { body = JSON.parse(r.body || "null"); } catch (e) { body = r.body; }
  return JSON.stringify({ status: r.statusCode, cache: r.headers["Cache-Control"] || "", body: body });
}
"""
        ctx2 = quickjs.Context()
        ctx2.eval("var module = { exports: null }; var process = { env: {} };")
        ctx2.eval(api_src)
        ctx2.eval(HARNESS)
        res = json.loads(ctx2.eval('__call({ method: "GET", query: { action: "character", name: "테스트" } })'))
        check(res["status"] == 503, "프록시: 키 없으면 503", res["status"])
        check(res["body"].get("error") == "NEXON_API_KEY_NOT_CONFIGURED", "프록시: 503 본문 코드", res["body"].get("error"))
        check(res["cache"] == "no-store", "프록시: 실패 응답은 캐시하지 않음")
        res = json.loads(ctx2.eval('__call({ method: "POST", query: {} })'))
        check(res["status"] == 405, "프록시: GET만 허용", res["status"])
        ctx2.eval('process.env.NEXON_API_KEY = "test-key";')
        res = json.loads(ctx2.eval('__call({ method: "GET", query: { action: "character" } })'))
        check(res["status"] == 400 and res["body"].get("error") == "NAME_REQUIRED", "프록시: 닉네임 없으면 400", res["body"].get("error"))
        res = json.loads(ctx2.eval('__call({ method: "GET", query: { action: "delete_all" } })'))
        check(res["status"] == 400 and res["body"].get("error") == "ACTION_NOT_ALLOWED", "프록시: 허용 안 된 action 거절", res["body"].get("error"))
        res = json.loads(ctx2.eval('__call({ method: "GET", query: { path: "/etc/passwd", ocid: "x" } })'))
        check(res["status"] == 400 and res["body"].get("error") == "PATH_NOT_ALLOWED", "프록시: 허용 안 된 path 거절", res["body"].get("error"))

    defaults = {
        "huntHours": "2", "huntMobs": "12000", "huntMobMeso": "2000", "huntMesoAcq": "100",
        "huntDropAcq": "0", "huntSolCount": "8", "huntSolPrice": "25000000", "huntOther": "0",
        "huntTarget": "100", "huntTargetUnit": "eok", "weeklyInvest": "30",
        "sfLevel": "160", "sfSpare": "0", "sfStart": "0", "sfTarget": "17", "sfMvp": "0",
        "hlSolPrice": "25000000", "hlPeriod": "4", "btVolume": "70", "btLead": "3",
        "btCustomSec": "30", "btCustomName": "",
        "gbPack": "m11", "gbCount": "11", "gbBlack": "5", "gbNormal": "0.3", "gbItem": "0.05",
        "gqCount": "10", "gqTickets": "3.276", "gqNeed": "180", "gqPrice": "10",
        "mvpChargeRate": "93", "mvpFee": "5", "mvpMesoRate": "1600",    }
    ctx = quickjs.Context()
    ctx.eval(PRELUDE.replace("__DEF_DEFAULTS__", json.dumps(defaults)))
    for i, s in enumerate(scripts):
        try:
            ctx.eval(s)
        except Exception as e:  # noqa: BLE001
            print(f"RUNTIME FAIL block {i}: {e}")
            return 1
    ctx.eval(TESTS)
    result = json.loads(ctx.get("__RESULT__"))
    for line in result["lines"]:
        print(line)
    total_ok = result["ok"] + py_ok
    total_fail = result["fail"] + py_fail
    print(f"\n결과: {total_ok} 통과 / {total_fail} 실패")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
