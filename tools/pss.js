// 11.55 (his "PS Store-da olan kimi tapmır, məs. Uncharted 4"): the store's browse lists (what pub/store/*.json is built from) miss
// some products that the store's own search finds (UNCHARTED 4 & Lost Legacy bundle…). /api/pss?q=<text> asks the PlayStation Store
// search itself, TR and UKR at once, and answers in the same row shape as pub/store/<kind>.json:
//   {"items": [[id, name, pf, img, cls, tr, ua], ...]}  pf 1 PS4 / 2 PS5 / 3 both; tr/ua 0 or [base, price, discount%, plus]
// The query hash is the store website's own (getSearchResults, read from its search page 09.12.2026).
const HASH = "4df6284f982e57bec70f23c77e2c219dc792eb19af7fb3d3a81767aa3f1958aa", IMG = "https://image.api.playstation.com/";
const UA = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36", "content-type": "application/json" };
const num = (t) => { t = String(t || "").replace(/[^\d,.]/g, ""); if (!t) return 0; t = t.includes(",") ? t.replace(/\./g, "").replace(",", ".") : /\.\d{3}$/.test(t) ? t.replace(/\./g, "") : t; const v = Math.round(parseFloat(t) * 100) / 100; return isFinite(v) ? v : 0; };
const clean = (n) => String(n || "").replace(/ /g, " ").replace(/[™®©]/g, "").replace(/\s{2,}/g, " ").trim();
const cover = (p) => { const M = p.media || []; for (const r of ["MASTER", "GAMEHUB_COVER_ART", "PORTRAIT_BANNER", "FOUR_BY_THREE_BANNER", "SCREENSHOT"]) { const m = M.find((x) => x.role === r && x.type === "IMAGE" && x.url); if (m) return m.url; } return ""; };
async function one(q, cc, lang, loc, off) {
  const V = { countryCode: cc, languageCode: lang, nextCursor: "", pageOffset: off, pageSize: 24, searchTerm: q };
  const u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=getSearchResults&variables=" + encodeURIComponent(JSON.stringify(V)) + "&extensions=" + encodeURIComponent(JSON.stringify({ persistedQuery: { version: 1, sha256Hash: HASH } }));
  const ac = new AbortController(), tm = setTimeout(() => ac.abort(), 9000);
  try { const r = await fetch(u, { headers: { ...UA, "x-psn-store-locale-override": loc }, signal: ac.signal }); if (!r.ok) return null; const j = await r.json(); return (j && j.data && j.data.universalSearch) || null; } catch (e) { return null; } finally { clearTimeout(tm); } }
module.exports = async (req, res) => {
  const q = String((req.query && req.query.q) || "").trim().slice(0, 80);
  res.setHeader("Access-Control-Allow-Origin", "*"); res.setHeader("Content-Type", "application/json; charset=utf-8");
  if (q.length < 2) { res.status(200).send(JSON.stringify({ items: [] })); return; }
  // 24 a page (the store refuses bigger pages), up to 4 pages per store
  const all = async (cc, lang, loc) => { let R = null; for (let off = 0; off < 96; off += 24) { const S = await one(q, cc, lang, loc, off); if (!S) break; R = R || { results: [] }; R.results.push(...(S.results || [])); if (!S.pageInfo || S.pageInfo.isLast) break; } return R; };
  const [T, U] = await Promise.all([all("TR", "en", "en-TR"), all("UA", "uk", "uk-UA")]);
  if (!T && !U) { res.setHeader("Cache-Control", "no-store"); res.status(502).send(JSON.stringify({ items: [], err: "store" })); return; }
  const A = new Map();
  [[T, "tr"], [U, "ua"]].forEach(([S, rk]) => { ((S && S.results) || []).forEach((p) => { if (!p || p.__typename !== "Product" || !p.id) return; const pr = p.price || {};
    const b = num(pr.basePrice), qv = num(pr.discountedPrice), free = !!pr.isFree; if (!(b > 0 || qv > 0 || free)) return; const d = String(pr.discountText || "").replace(/\D/g, "");
    let a = A.get(p.id); if (!a) { a = { id: p.id, n: "", pf: 0, img: "", c: p.storeDisplayClassification || "", tr: 0, ua: 0 }; A.set(p.id, a); }
    if (rk === "tr" || !a.n) a.n = clean(p.name); (p.platforms || []).forEach((x) => { a.pf |= x === "PS4" ? 1 : x === "PS5" ? 2 : 0; }); if (!a.img) a.img = cover(p);
    a[rk] = [b || qv, qv > 0 || free ? qv : b, d ? +d : 0, pr.isTiedToSubscription ? 1 : 0]; }); });
  const items = [...A.values()].map((a) => [a.id, a.n, a.pf, a.img.startsWith(IMG) ? a.img.slice(IMG.length) : a.img, a.c, a.tr, a.ua]);
  res.setHeader("Cache-Control", "public, max-age=0, s-maxage=1800");
  res.status(200).send(JSON.stringify({ q, items }));
};
