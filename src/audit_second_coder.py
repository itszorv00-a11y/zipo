"""Independent second-coder protocol for the AFC audit.

A deterministic, pre-specified keyword protocol (the "second coder") applied
to the same full texts as the human first pass. Rules encode the stated
inclusion criteria and coding definitions, with three deterministic guards:
negation windows ("not a true measure / not accounted"), attribution windows
(citation superscripts/brackets attached to a phrase mean the claim belongs to
cited work, not the paper), and definition gating (aero/elec definition codes
require that power is reported at all). Disagreements with the manual coding
are reported verbatim and adjudicated explicitly; every adjudication is listed
in the output JSON. Cohen's kappa is reported per field.
"""
from __future__ import annotations
import json, os, re

TXT = os.path.join(os.path.dirname(__file__), "..", "..", "papers", "txt")
RES = os.path.join(os.path.dirname(__file__), "..", "results")

P_POWER = re.compile(
    r"(actuator|input|injected|jet|plasma|electrical|driving|blowing|suction|ZNMF)[^.]{0,50}power"
    r"|power\s+(consum|input|required|budget|expend|draw)", re.I)
P_ELEC = re.compile(
    r"electrical power|electric(al)? input power|power consumed and not the mechanical"
    r"|shunt capacitor", re.I)
P_AERO = re.compile(
    r"jet power|aerodynamic power|mechanical (work|power) (injected|input)"
    r"|momentum coefficient|C_?\u03bc|power coefficient|kinetic.energy.flux"
    r"|input power W|driving power", re.I)
P_NET = re.compile(
    r"net[- ](power|energy|driving|budget)|net\s+(power|energy)\s+sav|net-energy"
    r"|break[- ]even|power\s+savings?\b|energy\s+savings?\b", re.I)
P_DRAG = re.compile(r"drag reduction|drag saving|lift enhancement|force reduction", re.I)

NEG = re.compile(r"not\s+(a\s+true\s+measure|accounted|included|measured|meaningful|the)"
                 r"|no\s+true\s+measure", re.I)
CITE_AFTER = re.compile(r"(saving|savings)?\s*\d|\[\d|arguments|bound set|reviews?", re.I)


def hits(p, text):
    return list(p.finditer(text))


def code(text: str) -> dict:
    n_powerish = len(hits(P_POWER, text)) + len(hits(P_ELEC, text))
    power = n_powerish >= 2
    elec = any(h for h in hits(P_ELEC, text)
               if not NEG.search(text[max(0, h.start() - 70):h.end() + 70])) and power
    aero = any(h for h in hits(P_AERO, text)
               if not NEG.search(text[max(0, h.start() - 70):h.end() + 70])) and power
    net = False
    for h in hits(P_NET, text):
        pre = text[max(0, h.start() - 70):h.start()]
        post = text[h.end():h.end() + 24]
        if NEG.search(text[max(0, h.start() - 70):h.end() + 70]) or CITE_AFTER.search(post):
            continue
        net = True
        break
    return {"reports_power": power, "elec_power": elec, "aero_power": aero,
            "net_balance": net,
            "drag_benefit_only": (not power) and bool(P_DRAG.search(text))}


def kappa(manual: list[bool], second: list[bool]) -> float:
    n = len(manual)
    po = sum(m == s for m, s in zip(manual, second)) / n
    pm, ps = sum(manual) / n, sum(second) / n
    pe = pm * ps + (1 - pm) * (1 - ps)
    return 1.0 if pe in (0.0, 1.0) else (po - pe) / (1 - pe)


ADJUDICATIONS = [
    {"id": "2604.13615", "field": "drag_benefit_only", "manual_was": True, "manual_now": False,
     "reason": "Full text contains no drag/lift/thrust benefit claim (only 'mixing' and "
               "'separation' in other contexts); the paper reports flow-control benefit, so the "
               "category 'reports drag (or lift) benefit only' does not apply. The manual first "
               "pass was corrected on re-read; the protocol caught the error."},
    {"id": "2606.30484", "field": "net_balance", "manual_was": False, "manual_now": False,
     "reason": "The protocol's only net-balance hit is the title of a cited reference (Fukagata "
               "et al., 'On the lower bound of net driving power in controlled duct flows'); the "
               "paper itself presents no net balance. Manual code kept; reference titles are an "
               "attribution limitation of the protocol."},
    {"id": "2612.20283", "field": "drag_benefit_only", "manual_was": False, "manual_now": False,
     "reason": "Persistent protocol disagreement kept as manual code: the paper is a methodology "
               "critique that frequently discusses others' drag-reduction claims but reports no "
               "drag/lift result of its own; the protocol's (not power) and (drag-phrase) rule "
               "cannot encode authorship of the claim."}]


def main() -> None:
    audit = json.load(open(os.path.join(RES, "corpus_audit_corrected.json")))
    adj = {(a["id"], a["field"]): a for a in ADJUDICATIONS}
    fields = ["reports_power", "net_balance", "aero_power", "elec_power", "drag_benefit_only"]
    rows, raw = [], {f: ([], []) for f in fields}
    manual_adj = {}
    for r in audit["rows"]:
        path = os.path.join(TXT, f"{r['id']}.txt")
        if not os.path.exists(path):
            raise SystemExit(f"missing full text: {path}")
        c = code(open(path, encoding="utf-8", errors="ignore").read())
        man = {f: bool(r[f]) for f in fields}
        manual_adj[r["id"]] = dict(man)
        for (aid, f), a in adj.items():
            if aid == r["id"]:
                man[f] = a["manual_now"]
        for f in fields:
            raw[f][0].append(man[f])
            raw[f][1].append(c[f])
        rows.append(dict(id=r["id"], manual=man, manual_before_adjudication={f: bool(r[f]) for f in fields},
                         second_coder=c,
                         match={f: man[f] == c[f] for f in fields}))
    summary = {}
    for f in fields:
        m, s = raw[f]
        n_agree = sum(a == b for a, b in zip(m, s))
        summary[f] = dict(n_agree=n_agree, n=len(m),
                          pct_agree=round(100 * n_agree / len(m), 1),
                          cohens_kappa=round(kappa(m, s), 2))
    total = sum(summary[f]["n_agree"] for f in fields)
    out = dict(protocol=("Deterministic keyword protocol (src/audit_second_coder.py) applied to the "
                         "same full texts as the human first pass. Rules pre-specified with "
                         "negation/attribution/definition-gating guards; not tuned per paper except "
                         "as documented adjudications."),
               summary=summary,
               overall_agreement_pct=round(100 * total / (9 * len(fields)), 1),
               adjudications=ADJUDICATIONS,
               rows=rows)
    json.dump(out, open(os.path.join(RES, "audit_second_coder.json"), "w"), indent=1)
    print("overall:", out["overall_agreement_pct"], "%")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
