# SMTP bounce codes

[![Update data](https://github.com/mailvetted/smtp-bounce-codes/actions/workflows/update-data.yml/badge.svg)](https://github.com/mailvetted/smtp-bounce-codes/actions/workflows/update-data.yml)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-blue)](LICENSE-DATA)
[![Code: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE)

Turn a raw bounce message into a code you can act on.

Most bounce-code lists stop at the RFC tables. Real bounces don't look like RFC tables: Microsoft says
`RESOLVER.ADR.RecipNotFound`, Yahoo says `TSS04`, Yandex uses `5.7.1` for "no such user". This repository maps
**the messages providers actually send** to a code, then tells you what it means and what to do.

```
"550 5.1.1 RESOLVER.ADR.RecipNotFound; not found"
   → 550 5.1.1 · hard bounce · remove the address
```

## Files

| File | What's inside |
| --- | --- |
| [`data/bounce-signatures.json`](data/bounce-signatures.json) | Regex signatures → code. `strong` (provider-specific) first, then the enhanced code in the text, then `weak` (generic wording) |
| [`data/smtp-bounce-codes.json`](data/smtp-bounce-codes.json) | Each code: hard / soft / block, what to do (`remove`, `keep`, `retry`), real provider messages, causes, fix steps; **English and Turkish** |
| [`data/enhanced-status-codes.json`](data/enhanced-status-codes.json) | RFC 3463 classes, subjects and details plus basic SMTP replies, for decoding any code that has no entry above |

The regexes use syntax that works unchanged in Python and JavaScript (case-insensitive).

## Usage

Ready-to-run examples: [Python](examples/classify.py) · [JavaScript](examples/classify.mjs)

```js
for (const r of sig.strong) if (new RegExp(r.pattern, "i").test(msg)) return r;
const m = msg.match(new RegExp(sig.enhanced_code_regex));
if (m) return { enhanced: m.slice(1).join(".") };
for (const r of sig.weak) if (new RegExp(r.pattern, "i").test(msg)) return r;
```

Order matters: provider signatures beat the code in the text (Yahoo's `TSS09` is permanent despite a `421`;
Postfix's "Relay access denied" is not a blacklist despite `5.7.1`).

## Human-readable version

Every code has a page with examples and fixes in the
[bounce code dictionary](https://mailvetted.com/bounce-codes). Paste a bounce message there and it takes you to the
right page.

## Updates and contributions

A GitHub Action pulls the data from [mailvetted.com/open-data](https://mailvetted.com/open-data) daily. Got a bounce
message that isn't matched, or matched wrong? [Open an issue](../../issues) with the message
(remove addresses and IPs first).

## Prevent the bounces in the first place

Most hard bounces come from addresses that never existed. [Mailvetted](https://mailvetted.com) verifies a list before
you send ([API docs](https://mailvetted.com/docs/api)).

## License

Data: [CC BY 4.0](LICENSE-DATA). Please credit "Mailvetted (mailvetted.com)".
Example code: [MIT](LICENSE).
