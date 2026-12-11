/* 넥슨 Open API 프록시 (Vercel 서버리스 함수)
 *
 * 프론트엔드는 이 함수만 호출하고, 넥슨 API 키는 서버 환경변수 NEXON_API_KEY로만 씁니다.
 *   GET /api/nexon?action=character&name=닉네임
 *   GET /api/nexon?action=basic&ocid=...
 *   GET /api/nexon?action=stat&ocid=...
 *   GET /api/nexon?action=union&ocid=...
 *   GET /api/nexon?action=propensity&ocid=...
 *   GET /api/nexon?action=unionChampion&ocid=...
 *   GET /api/nexon?path=/character/symbol&ocid=...   (허용된 경로만)
 *
 * 키가 없으면 503 { error: "NEXON_API_KEY_NOT_CONFIGURED" }를 돌려줍니다.
 */
"use strict";

const BASE = "https://open.api.nexon.com/maplestory/v1";
const TIMEOUT_MS = 9000;

/* 경로 화이트리스트 — 여기 적힌 경로 외에는 절대 호출하지 않습니다. */
const ACTIONS = {
  id: { path: "/id", label: "캐릭터 식별자" },
  basic: { path: "/character/basic", label: "기본 정보" },
  stat: { path: "/character/stat", label: "종합 스탯" },
  union: { path: "/user/union", label: "유니온" },
  symbol: { path: "/character/symbol", label: "심볼" },
  equipment: { path: "/character/item-equipment", label: "장비" },
  popularity: { path: "/character/popularity", label: "인기도" },
  ability: { path: "/character/ability", label: "어빌리티" },
  propensity: { path: "/character/propensity", label: "성향" },
  unionChampion: { path: "/user/union-champion", label: "유니온 챔피언" },
  hyper: { path: "/character/hyper-stat", label: "하이퍼 스탯" },
  guild: { path: "/user/guild", label: "길드" },
  character: { path: "/id", label: "캐릭터(닉네임)" },
};
const PATH_TO_ACTION = Object.keys(ACTIONS).reduce(function (m, k) {
  m[ACTIONS[k].path] = k;
  return m;
}, {});

function send(res, status, body) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", status === 200 ? "public, s-maxage=60, stale-while-revalidate=300" : "no-store");
  res.end(JSON.stringify(body));
}

function cleanDate(v) {
  const s = String(v || "").trim();
  return /^\d{4}-\d{2}-\d{2}$/.test(s) ? s : "";
}

function cleanOcid(v) {
  const s = String(v || "").trim();
  return /^[A-Za-z0-9+/=_-]{16,120}$/.test(s) ? s : "";
}

function cleanName(v) {
  const s = String(v || "").trim();
  if (!s || s.length > 24) return "";
  return /^[0-9A-Za-z가-힣_]+$/.test(s) ? s : "";
}

async function nexonGet(key, path, query) {
  const qs = Object.keys(query)
    .filter(function (k) { return query[k] !== "" && query[k] != null; })
    .map(function (k) { return encodeURIComponent(k) + "=" + encodeURIComponent(query[k]); })
    .join("&");
  const url = BASE + path + (qs ? "?" + qs : "");
  const ctrl = typeof AbortController === "function" ? new AbortController() : null;
  const timer = ctrl ? setTimeout(function () { ctrl.abort(); }, TIMEOUT_MS) : null;
  let resp;
  try {
    resp = await fetch(url, {
      headers: { "x-nxopen-api-key": key, accept: "application/json" },
      signal: ctrl ? ctrl.signal : undefined,
    });
  } finally {
    if (timer) clearTimeout(timer);
  }
  const text = await resp.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch (e) { data = null; }
  return { status: resp.status, ok: resp.ok, data: data, text: text.slice(0, 300) };
}

module.exports = async function handler(req, res) {
  if (req.method && req.method !== "GET" && req.method !== "HEAD") {
    res.setHeader("Allow", "GET, HEAD");
    return send(res, 405, { ok: false, error: "METHOD_NOT_ALLOWED" });
  }

  const key = process.env.NEXON_API_KEY || "";
  if (!key) {
    return send(res, 503, {
      ok: false,
      error: "NEXON_API_KEY_NOT_CONFIGURED",
      message: "넥슨 Open API 키가 아직 연결되지 않았습니다. Vercel 환경변수 NEXON_API_KEY를 추가하면 캐릭터 조회가 켜집니다.",
    });
  }

  /* Vercel은 req.query를 채워 주지만, 다른 런타임에서도 동작하도록 직접 파싱합니다. */
  let query = req.query || {};
  if (req.url && (!req.query || Object.keys(req.query).length === 0)) {
    const u = new URL(req.url, "http://local");
    query = {};
    u.searchParams.forEach(function (v, k) { query[k] = v; });
  }

  let action = String(query.action || "").trim();
  const rawPath = String(query.path || "").trim();
  if (!action && rawPath) action = PATH_TO_ACTION[rawPath] || "";
  if (!action) action = "character";
  if (rawPath && !PATH_TO_ACTION[rawPath]) {
    return send(res, 400, { ok: false, error: "PATH_NOT_ALLOWED", message: "허용되지 않은 경로입니다." });
  }
  const def = ACTIONS[action];
  if (!def) {
    return send(res, 400, {
      ok: false,
      error: "ACTION_NOT_ALLOWED",
      message: "지원하지 않는 action입니다.",
      allowed: Object.keys(ACTIONS),
    });
  }

  const date = cleanDate(query.date);
  const ocid = cleanOcid(query.ocid);

  try {
    /* 닉네임 → ocid → 기본 정보(+선택 스탯)를 한 번에 */
    if (action === "character") {
      const name = cleanName(query.name || query.character_name);
      if (!name) {
        return send(res, 400, { ok: false, error: "NAME_REQUIRED", message: "캐릭터 닉네임을 넣어 주세요." });
      }
      const idRes = await nexonGet(key, "/id", { character_name: name });
      if (!idRes.ok || !idRes.data || !idRes.data.ocid) {
        return send(res, idRes.status === 200 ? 404 : idRes.status, {
          ok: false,
          error: idRes.status === 404 ? "CHARACTER_NOT_FOUND" : "NEXON_API_ERROR",
          message: idRes.status === 404 ? "그 닉네임의 캐릭터를 찾지 못했습니다." : "넥슨 API가 요청을 거절했습니다.",
          detail: idRes.data || idRes.text,
        });
      }
      const myOcid = idRes.data.ocid;
      const basic = await nexonGet(key, "/character/basic", date ? { ocid: myOcid, date: date } : { ocid: myOcid });
      if (!basic.ok || !basic.data) {
        return send(res, basic.status || 502, {
          ok: false,
          error: "NEXON_API_ERROR",
          message: "캐릭터 기본 정보를 가져오지 못했습니다.",
          detail: basic.data || basic.text,
        });
      }
      const out = {
        ok: true,
        data: {
          ocid: myOcid,
          name: basic.data.character_name,
          world: basic.data.world_name,
          job: basic.data.character_class,
          level: basic.data.character_level,
          exp: basic.data.character_exp,
          exp_rate: basic.data.character_exp_rate,
          image: basic.data.character_image,
          guild: basic.data.character_guild_name || "",
          date: basic.data.date || "",
        },
      };
      if (String(query.stat || "") === "1") {
        const st = await nexonGet(key, "/character/stat", { ocid: myOcid });
        out.data.combat_power = st.ok && st.data && st.data.final_stat
          ? Number((st.data.final_stat.filter(function (x) { return x.stat_name === "전투력"; })[0] || {}).stat_value) || 0
          : 0;
      }
      return send(res, 200, out);
    }

    /* 나머지 action은 ocid가 필요합니다. 닉네임만 있으면 먼저 조회합니다. */
    let useOcid = ocid;
    if (!useOcid) {
      const name = cleanName(query.name || query.character_name);
      if (!name) {
        return send(res, 400, { ok: false, error: "OCID_REQUIRED", message: "ocid 또는 캐릭터 닉네임이 필요합니다." });
      }
      const idRes = await nexonGet(key, "/id", { character_name: name });
      if (!idRes.ok || !idRes.data || !idRes.data.ocid) {
        return send(res, idRes.status === 404 ? 404 : idRes.status || 502, {
          ok: false,
          error: idRes.status === 404 ? "CHARACTER_NOT_FOUND" : "NEXON_API_ERROR",
          message: "캐릭터 식별자를 찾지 못했습니다.",
          detail: idRes.data || idRes.text,
        });
      }
      useOcid = idRes.data.ocid;
    }

    const params = { ocid: useOcid };
    if (date) params.date = date;
    const out = await nexonGet(key, def.path, params);
    if (!out.ok || !out.data) {
      return send(res, out.status || 502, {
        ok: false,
        error: "NEXON_API_ERROR",
        message: "넥슨 API가 요청을 거절했습니다.",
        detail: out.data || out.text,
      });
    }
    return send(res, 200, {
      ok: true,
      action: action,
      label: def.label,
      data: out.data,
    });
  } catch (err) {
    const aborted = err && (err.name === "AbortError" || String(err.message || "").indexOf("abort") >= 0);
    return send(res, aborted ? 504 : 502, {
      ok: false,
      error: aborted ? "NEXON_API_TIMEOUT" : "PROXY_ERROR",
      message: aborted ? "넥슨 API 응답이 없습니다. 잠시 뒤 다시 시도해 주세요." : "프록시에서 오류가 났습니다.",
    });
  }
};
