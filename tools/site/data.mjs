// Reads data.js and lib/destinations.js and writes plain JSON for build.py.
import fs from "fs"; import { DESTINATIONS } from "../../lib/destinations.js";
const s = fs.readFileSync("data.js", "utf8");
const db = new Function(s + ";return propertiesDB")();
const clean = (h) => h.replace(/<svg[\s\S]*?<\/svg>/g, "");
const out = Object.entries(db).map(([id, p]) => {
  const f = clean(p.descriptionFeatures || "");
  return { id, ...p, description: (p.description || "").replace(/\s*class="[^"]*"/g, "").replace(/\s+/g, " ").trim(),
    descriptionFeatures: undefined,
    features: [...f.matchAll(/<span[^>]*>([\s\S]*?)<\/span>/g)].map((m) => m[1].trim()) };
});
fs.writeFileSync(process.argv[2], JSON.stringify({ homes: out, places: DESTINATIONS }));
console.log(out.length, out.map((o) => o.features.length).join());
