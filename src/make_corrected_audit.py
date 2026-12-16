import json

rows = [
    # (id, title, reports_power, net_balance, aero_def, elec_def, drag_benefit_only)
    ("2612.20283", "Invalid comparisons and unrealizable controllers in the HydroGym platform for fluid dynamics", False, False, False, False, False),
    ("2604.26481", "A provably robust multi-jet framework applied to active flow control of an airfoil in weakly compressible flow", False, False, False, False, True),
    ("2604.09434", "Physics-guided surrogate learning enables zero-shot control of turbulent wings", True, True, True, False, False),
    ("2608.24435", "Feedback control of vortex shedding using data-driven modelling", True, False, True, False, False),
    ("2606.30484", "Offline accuracy is not enough: closed-loop instability and stabilisation of a wall-sensor neural estimator in opposition control", False, False, False, False, True),
    ("2606.06227", "Reward hacking in physical reinforcement learning revealed by turbulent drag reduction", True, True, True, False, False),
    ("2604.13615", "Nonlinear scalings emerge in a linear regime: an observation in electrokinetic flow", False, False, False, False, False),
    ("2601.17801", "Quantum reinforcement learning-based active flow control", False, False, False, False, True),
    ("2512.03613", "Drag reduction via separation control using plasma actuators on a truck cabin side surface", True, True, False, True, False),
]

EXCLUDED = [
    ("2611.13399", "Lift-element-based dynamic network of vortex gust-airfoil interactions",
     "No actuation: input-output network analysis of gust-airfoil interaction, fails the inclusion criterion (actuated flow required)."),
    ("2610.29867", "Swarmlet: a GPU-resident reformulated vortex particle method for coupled multirotor aerodynamics and flight dynamics",
     "A solver paper; vehicle flight control but no flow actuation, fails the inclusion criterion."),
    ("2611.31789", "Three-dimensional wake reconstruction and cross-scale transfer for floating offshore wind turbines",
     "Wake reconstruction/estimation only; no control loop, fails the inclusion criterion."),
    ("2607.13496", "Turbulent boundary layers altered by passively rotating discs",
     "Passive device only; directly contradicts the stated exclusion of passive studies (flagged in review)."),
    ("2603.02779", "Improved stability-based transition transport model for airships incorporating wall heating effects",
     "Transition modeling with passive wall heating; no actuation or control loop, fails the inclusion criterion."),
    ("2601.06955", "Identifying skin-friction generation structures in turbulent channel flows",
     "Identification/analysis study; no control loop, fails the inclusion criterion."),
]

n = len(rows)
cnt = dict(power=sum(r[2] for r in rows), nb=sum(r[3] for r in rows),
           aero=sum(r[4] for r in rows), elec=sum(r[5] for r in rows))
drag_only = sum(1 for r in rows if r[6])

out = dict(
    afc_papers=n,
    afc_report_any_power=cnt["power"], afc_report_net_balance=cnt["nb"],
    afc_aero_definition=cnt["aero"], afc_elec_definition=cnt["elec"],
    afc_drag_benefit_only=drag_only,
    pct_afc_report_power=round(100 * cnt["power"] / n, 1),
    pct_afc_net_balance=round(100 * cnt["nb"] / n, 1),
    pct_aero_definition=round(100 * cnt["aero"] / n, 1),
    pct_elec_definition=round(100 * cnt["elec"] / n, 1),
    pct_drag_benefit_only=round(100 * drag_only / n, 1),
    note=("Full-text keyword-level re-audit after reviewer round 2 (single coder, greppable evidence in "
          "papers/txt/): the qualifying list was re-checked against the stated inclusion criterion "
          "(actuated open- or closed-loop flow) and six papers were removed with documented reasons "
          "(excluded_papers). Aero/Elec definition codes are set only for papers that report power. "
          "This supersedes corpus_audit.json (which was coded from abstracts and, on re-check, "
          "over-included six papers and mis-coded several power rows)."),
    excluded_papers=[dict(id=i, title=t, reason=r) for i, t, r in EXCLUDED],
    rows=[dict(id=i, title=t, is_afc=True, reports_power=p, net_balance=nb,
               aero_power=a, elec_power=e, drag_benefit_only=d)
             for i, t, p, nb, a, e, d in rows],
)
json.dump(out, open("results/corpus_audit_corrected.json", "w"), indent=1)
print("n =", n, "| power", cnt["power"], f"({out['pct_afc_report_power']}%) | nb", cnt["nb"],
      f"({out['pct_afc_net_balance']}%) | aero", cnt["aero"], "| elec", cnt["elec"],
      "| drag-only", drag_only, f"({out['pct_drag_benefit_only']}%)")
