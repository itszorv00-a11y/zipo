"""Systematic audit of the 100-paper corpus: how do active-flow-control papers
account for actuator power? Quantifies the novelty claim of the draft:
  (a) what fraction of AFC papers report any actuator power at all,
  (b) among those, what fraction report a NET power balance (saved vs spent),
  (c) what units/definitions are used (aerodynamic vs electric).
"""
import json, os, re

TXT = "/workspace/papers/txt"
META = "/workspace/papers/metadata.json"

ACTUATOR = re.compile(r"(flow control|actuator|synthetic jet|plasma|blowing|suction|drag reduction|flow control)", re.I)
POWER = re.compile(r"(power (consumption|input|saving|required|coefficient)|input power|electric power|"
                   r"energy (consumption|efficiency|saving|expenditure)|watts?|net (power|energy)|"
                   r"coefficient of performance|power budget|energy balance|kW|W\b)", re.I)
AERO_PWR = re.compile(r"(jet (power|momentum)|(aerodynamic|hydraulic|mechanical) power|momentum coefficient|"
                      r"C_?[μμu]|momentum ratio|velocity ratio)", re.I)
ELEC_PWR = re.compile(r"(electric(al)? power|voltage|current (amplitude|draw)|supply|watt)", re.I)
NET = re.compile(r"(net (power|energy|saving)|power (saved|balance)|energy (saved|balance)|"
                 r"overall (efficiency|saving)|total (power|energy) )", re.I)


def main():
    papers = json.load(open(META))
    aero = [p for p in papers if p["topic"] == "aerodynamics"]
    rows = []
    for p in aero:
        pid = p["arxiv_id"].split("v")[0]
        path = os.path.join(TXT, f"{pid}.txt")
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8", errors="ignore").read()
        is_afc = bool(ACTUATOR.search(p["abstract"] + " " + text[:3000]))
        reports_power = bool(POWER.search(text))
        aero_def = bool(AERO_PWR.search(text))
        elec_def = bool(ELEC_PWR.search(text))
        net = bool(NET.search(text))
        rows.append({"id": pid, "title": p["title"][:70], "is_afc": is_afc,
                     "reports_power": reports_power, "aero_power": aero_def,
                     "elec_power": elec_def, "net_balance": net})
    afc = [r for r in rows if r["is_afc"]]
    n = len(afc)
    out = {
        "corpus_aero_papers": len(rows),
        "afc_papers": n,
        "afc_report_any_power": sum(r["reports_power"] for r in afc),
        "afc_report_net_balance": sum(r["net_balance"] for r in afc),
        "afc_aero_definition": sum(r["aero_power"] for r in afc),
        "afc_elec_definition": sum(r["elec_power"] for r in afc),
        "rows": rows,
    }
    out["pct_afc_report_power"] = round(100 * out["afc_report_any_power"] / max(n, 1), 1)
    out["pct_afc_net_balance"] = round(100 * out["afc_report_net_balance"] / max(n, 1), 1)
    out["pct_mixed_definitions"] = round(100 * sum(1 for r in afc if r["aero_power"] != r["elec_power"]) / max(n, 1), 1)
    with open("/workspace/afc-thermo/results/corpus_audit.json", "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
    print("\nAFC papers WITHOUT any power reporting:")
    for r in afc:
        if not r["reports_power"]:
            print(f"  [{r['id']}] {r['title']}")


if __name__ == "__main__":
    main()
