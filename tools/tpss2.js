const fs = require("fs"); const HASH = "4df6284f982e57bec70f23c77e2c219dc792eb19af7fb3d3a81767aa3f1958aa"; const out = [];
(async () => { const V = { countryCode: "TR", languageCode: "en", nextCursor: "", pageOffset: 0, pageSize: 24, searchTerm: "uncharted" };
  const u = "https://web.np.playstation.com/api/graphql/v1//op?operationName=getSearchResults&variables=" + encodeURIComponent(JSON.stringify(V)) + "&extensions=" + encodeURIComponent(JSON.stringify({ persistedQuery: { version: 1, sha256Hash: HASH } }));
  const base = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36" };
  const sets = { plain: base, ct: { ...base, "content-type": "application/json" }, loc: { ...base, "content-type": "application/json", "x-psn-store-locale-override": "en-TR" },
    full: { ...base, "content-type": "application/json", "x-psn-store-locale-override": "en-TR", Origin: "https://store.playstation.com", Referer: "https://store.playstation.com/", "apollographql-client-name": "@sie-private/web-commerce-anywhere", "apollographql-client-version": "3.23.0", "x-apollo-operation-name": "getSearchResults" } };
  for (const [k, h] of Object.entries(sets)) { for (const uu of [u, u.replace("v1//op", "v1/op")]) { try { const r = await fetch(uu, { headers: h }); out.push([k, uu.includes("//op"), r.status, (await r.text()).slice(0, 300)]); } catch (e) { out.push([k, String(e)]); } } }
  fs.mkdirSync("tmp/srch", { recursive: true }); fs.writeFileSync("tmp/srch/tpss2.json", JSON.stringify(out, null, 1)); })();
