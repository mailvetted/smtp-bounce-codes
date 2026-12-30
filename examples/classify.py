"""Turn a raw bounce message into a code, then look up what it means.

python classify.py "550 5.1.1 RESOLVER.ADR.RecipNotFound; not found"
"""
import json
import re
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/mailvetted/smtp-bounce-codes/main/data/"


def load(name: str):
    with urllib.request.urlopen(BASE + name, timeout=10) as r:
        return json.loads(r.read().decode())


SIG = load("bounce-signatures.json")
CODES = load("smtp-bounce-codes.json")


def classify(message: str) -> dict | None:
    """Provider signatures first, then the enhanced code in the text, then generic wording."""
    for rule in SIG["strong"]:
        if re.search(rule["pattern"], message, re.I):
            return {"code": rule["code"], "enhanced": rule["enhanced"], "how": "signature"}
    m = re.search(SIG["enhanced_code_regex"], message)
    if m:
        return {"code": None, "enhanced": ".".join(m.groups()), "how": "code"}
    for rule in SIG["weak"]:
        if re.search(rule["pattern"], message, re.I):
            return {"code": rule["code"], "enhanced": rule["enhanced"], "how": "text"}
    return None


def explain(hit: dict) -> dict | None:
    for c in CODES:
        if c["enhanced"] == hit["enhanced"] or hit["enhanced"] in c["also"]:
            if hit["code"] in (None, c["code"]):
                return c
    return None


if __name__ == "__main__":
    text = " ".join(sys.argv[1:])
    hit = classify(text)
    if not hit:
        print("no match")
        sys.exit(1)
    info = explain(hit)
    print(hit)
    if info:
        print(f'{info["en"]["title"]} [{info["kind"]}, {info["action"]}]')
        print(info["en"]["what_to_do"])
        print(info["url"])
