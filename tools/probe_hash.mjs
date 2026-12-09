import { parse, print, visit, Kind } from "graphql";
import { createHash } from "crypto";
import fs from "fs";
const UA = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36" };
const T = () => AbortSignal.timeout(25000);
const h = await (await fetch("https://store.playstation.com/en-tr/search/uncharted", { headers: UA, signal: T() })).text();
const srcs = [...new Set([...h.matchAll(/src="([^"]+\.js)"/g)].map((m) => m[1]))].filter((x) => /_app-|searchTerm/.test(x));
let all = "";
for (const s of srcs) { try { all += "\n" + (await (await fetch(s.startsWith("http") ? s : "https://store.playstation.com" + s, { headers: UA, signal: T() })).text()); } catch (e) {} }
// template literal pieces
const pieces = []; for (const m of all.matchAll(/(query|fragment) [A-Za-z]+/g)) { let a = m.index; while (a > 0 && all[a - 1] !== '"') a--; let b = m.index; while (b < all.length && !(all[b] === '"' && all[b - 1] !== "\\")) b++; try { pieces.push(JSON.parse('"' + all.slice(a, b) + '"')); } catch (e) {} if (pieces.length > 3000) break; }
const frags = {}; let q = null;
for (const p of pieces) { const fm = p.matchAll(/fragment (\w+) on \w+/g); for (const m of fm) { const i = p.indexOf(m[0]); let d = 0, j = p.indexOf("{", i); for (let k = j; k < p.length; k++) { if (p[k] === "{") d++; else if (p[k] === "}") { d--; if (!d) { frags[m[1]] = frags[m[1]] || p.slice(i, k + 1); break; } } } }
  if (/query getSearchResults/.test(p)) { const i = p.indexOf("query getSearchResults"); let d = 0, j = p.indexOf("{", p.indexOf(")", i)); for (let k = j; k < p.length; k++) { if (p[k] === "{") d++; else if (p[k] === "}") { d--; if (!d) { q = p.slice(i, k + 1); break; } } } } }
const used = (txt, seen = new Set()) => { for (const m of txt.matchAll(/\.\.\.\s*(\w+)/g)) { const n = m[1]; if (frags[n] && !seen.has(n)) { seen.add(n); used(frags[n], seen); } } return seen; };
const out = { q, frags: Object.keys(frags).length, tries: [] };
const addTN = (doc) => visit(doc, { SelectionSet: { leave(node, key, parent) { if (parent && parent.kind === Kind.OPERATION_DEFINITION) return; if (node.selections.some((s) => s.kind === Kind.FIELD && s.name.value === "__typename")) return; return { ...node, selections: [...node.selections, { kind: Kind.FIELD, name: { kind: Kind.NAME, value: "__typename" } }] }; } } });
const names = [...used(q)];
const orders = [names, names.slice().reverse(), names.slice().sort()];
const V = { countryCode: "TR", languageCode: "en", pageOffset: 0, pageSize: 50, searchTerm: "uncharted" };
for (const ord of orders) for (const tn of [true, false]) {
  const txt = q + "\n" + ord.map((n) => frags[n]).join("\n"); let doc = parse(txt); if (tn) doc = addTN(doc);
  const pr = print(doc), hash = createHash("sha256").update(pr).digest("hex");
  const u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=getSearchResults&variables=" + encodeURIComponent(JSON.stringify(V)) + "&extensions=" + encodeURIComponent(JSON.stringify({ persistedQuery: { version: 1, sha256Hash: hash } }));
  const r = await fetch(u, { signal: T(), headers: { ...UA, "x-psn-store-locale-override": "en-TR", "content-type": "application/json" } }); const t = await r.text();
  out.tries.push({ ord, tn, hash, st: r.status, body: t.slice(0, 3000) }); if (r.ok && !/not whitelisted|PersistedQueryNotFound/i.test(t)) break; }
fs.mkdirSync("tmp/srch", { recursive: true }); fs.writeFileSync("tmp/srch/probe3.json", JSON.stringify(out, null, 1));
