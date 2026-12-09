const h = require("./pss.js"); const fs = require("fs"); const out = {};
(async () => { for (const q of ["uncharted", "uncharted 4", "fc 27", "gta"]) { await new Promise((ok) => h({ query: { q } }, { setHeader() {}, status(c) { return { send(b) { out[q] = [c, JSON.parse(b)]; ok(); } }; } })); }
  fs.mkdirSync("tmp/srch", { recursive: true }); fs.writeFileSync("tmp/srch/tpss.json", JSON.stringify(out, null, 1)); })();
