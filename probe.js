const { pscParse, pscNum, pscAmt, pscTitle } = require("./psc.js");
const ids = { valorant: "EP3847-PPSA20711_00-VALORANT00000000", cod: "EP0002-PPSA07950_00-CODBO7CROSSGEN01", fc: "UP0006-PPSA34015_00-27STANDARDBUNDLE", apex: "EP0006-PPSA04874_00-APEXLEGENDRSPWN1", wz: "EP0002-PPSA07950_00-CODWZ2BUNDLE0001" };
(async () => { for (const [k, id] of Object.entries(ids)) for (const reg of ["en-tr", "uk-ua"]) {
  const h = await (await fetch("https://store.playstation.com/" + reg + "/product/" + id, { headers: { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36", "Accept-Language": "en" } })).text();
  const L = pscParse(h).sort((a, b) => pscAmt(a.name) - pscAmt(b.name));
  console.log("==", k, reg, L.length, reg === "en-tr" ? pscTitle(k === "fc" ? "EA SPORTS FC 27 Standard Edition PS4 & PS5" : k === "cod" ? "Call of Duty: Black Ops 7 - Cross-Gen Bundle" : k === "apex" ? "Apex Legends PS5" : k, L) : "");
  L.forEach((x) => console.log("  ", pscAmt(x.name), "|", x.name, "|", x.price, x.base, x.ps4, x.img.slice(-20)));
} })();
