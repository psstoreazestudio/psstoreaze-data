// 11.5 his request: Oyun valyutası → "PS Store-dan": he writes a game (Valorant, FC 27, Call of Duty), the app finds it on the
// PlayStation Store and pulls its in-game currency packs from the TR and the UKR store (picture, store price in TL / UAH);
// every pack shows its real-rate AZN and he types the final price himself. Pro only (the phone reads the store pages itself).
const PSC_KEY = "psstudio-curps";
const pscNum = (s) => { let t = String(s || "").replace(/[^\d,.]/g, ""); if (/,\d{1,2}$/.test(t)) t = t.replace(/\./g, "").replace(",", "."); else t = t.replace(/[.,](?=\d{3}\b)/g, "").replace(",", "."); const v = parseFloat(t); return isNaN(v) ? NaN : v; };
const pscAmt = (n) => { const m = String(n || "").replace(/[™®©]/g, "").match(/\d[\d,.\s]*\d|\d/); return m ? parseInt(m[0].replace(/[^\d]/g, ""), 10) || 0 : 0; };
const pscClean = (n) => String(n || "").replace(/[™®©]/g, "").replace(/\s+/g, " ").trim();
function pscParse(html) {
  const out = {}; const re = /<script id="env:[^"]*" type="application\/json">([\s\S]*?)<\/script>/g; let m;
  while ((m = re.exec(html))) { try { const j = JSON.parse(m[1]); Object.assign(out, (j && j.cache) || {}); } catch (e) {} }
  const nd = html.match(/<script id="__NEXT_DATA__"[^>]*>([\s\S]*?)<\/script>/); if (nd) { try { Object.assign(out, ((JSON.parse(nd[1]).props || {}).apolloState) || {}); } catch (e) {} }
  const L = [];
  Object.values(out).forEach((v) => { if (!v || typeof v !== "object" || v.storeDisplayClassification !== "VIRTUAL_CURRENCY" || !v.id) return;
    const p = v.price || {}, img = (v.boxArt && v.boxArt.url) || (((v.media || []).find((x) => x && x.url) || {}).url) || "";
    const now = pscNum(p.discountedPrice || p.basePrice), base = pscNum(p.basePrice);
    L.push({ id: v.id.replace(/:.*$/, ""), name: pscClean(v.name), img, price: isNaN(now) ? null : now, base: isNaN(base) ? null : base, ps4: !(v.platforms || []).length || (v.platforms || []).includes("PS4") }); });
  const seen = new Set(); return L.filter((x) => (seen.has(x.id) ? false : (seen.add(x.id), true)));
}
function pscTitle(game, packs) {
  const g = pscClean(game).replace(/\s*[-–:]\s*(cross-gen bundle|standard edition|deluxe edition|ultimate edition|vault edition|edition).*$/i, "").replace(/\b(ps4|ps5|ps4\s*&\s*ps5)\b/ig, "").replace(/\s+(standard|deluxe|ultimate|vault|cross-gen)\s+(edition|bundle)\b.*$/i, "").replace(/\s+edition\b.*$/i, "").trim();
  const names = packs.map((x) => x.name).join(" | ");
  const u = (names.match(/V-Bucks|Valorant Points|FC Points|CoD Points|Apex Coins|Shark Cash|Gold Bars|Robux|Points|Coins|Credits|Gems|Crystals/i) || [""])[0];
  if (/call of duty|warzone/i.test(g + names) && /points/i.test(u)) return "CALL OF DUTY POINTS";
  if (u && new RegExp(u.split(" ")[0], "i").test(g)) return g;
  return (g + (u ? " " + u : "")).trim();
}
if (typeof module !== "undefined") module.exports = { pscParse, pscNum, pscAmt, pscTitle };
