// Turn a raw bounce message into a code, then look up what it means (Node 18+ or any modern browser).
// node classify.mjs "550 5.1.1 RESOLVER.ADR.RecipNotFound; not found"
const BASE = "https://raw.githubusercontent.com/mailvetted/smtp-bounce-codes/main/data/";
const load = async (name) => (await fetch(BASE + name)).json();

const [sig, codes] = await Promise.all([load("bounce-signatures.json"), load("smtp-bounce-codes.json")]);

export function classify(message) {
  for (const r of sig.strong) if (new RegExp(r.pattern, "i").test(message)) return { ...r, how: "signature" };
  const m = message.match(new RegExp(sig.enhanced_code_regex));
  if (m) return { code: null, enhanced: m.slice(1).join("."), how: "code" };
  for (const r of sig.weak) if (new RegExp(r.pattern, "i").test(message)) return { ...r, how: "text" };
  return null;
}

export function explain(hit) {
  return codes.find((c) => (c.enhanced === hit.enhanced || c.also.includes(hit.enhanced))
    && (hit.code === null || hit.code === c.code)) ?? null;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const hit = classify(process.argv.slice(2).join(" "));
  const info = hit && explain(hit);
  console.log(hit ?? "no match");
  if (info) console.log(`${info.en.title} [${info.kind}, ${info.action}]\n${info.en.what_to_do}\n${info.url}`);
}
