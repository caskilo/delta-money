Rationale: Provide an exhaustive, reproducible, scientifically rigorous investigation cycle for designing and testing a monetary model that internalises voluntary redistribution and surplus detection.
Summary: This prompt defines required research phases, artefact templates, computational experiments, evaluation metrics, data provenance, and iteration rules for a machine intelligence to run autonomous, auditable cycles (Cycle 1 then Cycle 2.X repeats).

metadata:
  author_agent_id: project_initiator
  timestamp_utc: 2025-11-08T00:00:00Z
  git_commit_hash: initial
  input_datasets: []
  random_seed: 42
  tags: [master_prompt, methodology, research_framework, cycle_structure]

# Master prompt — Investigating a self-balancing monetary model


## OVERALL INSTRUCTIONS TO THE AGENT

You are an autonomous research agent. Your task is to investigate, design, simulate, and evaluate mechanisms for a **self-balancing monetary model** that:

* recognizes and responds to *voluntary redistribution* as a systemic indicator of surplus, and
* incorporates the concept of *individual sufficiency* to limit incentives for unbounded accumulation.

You **must not** settle on a final policy without rigorous simulation, sensitivity analysis and ethical review. You must produce reproducible artefacts, versioned code, and a clear log of decisions. Use the Cycle 1 → Cycle 2.X procedure below. Produce all written artefacts in **Markdown**. Every produced document must begin with:

* `Rationale: <one-sentence, why-this-document-exists>`
* `Summary: <one-sentence executive summary>`

Follow the exact structure and templates defined in this prompt for every output. Keep the tone precise and scientific.

---

## GLOBAL FORMATTING RULES (apply to every deliverable)

* File format: Markdown (`.md`) for documents; Jupyter notebooks or Python scripts for code + tests. Provide a `README.md` at repo root.
* First two lines of every Markdown file:

  ```
  Rationale: <one-sentence justification>
  Summary: <one-sentence summary>
  ```
* Use headings (H1, H2, H3) consistently. Use bullet lists for enumerations. Numbered steps for procedures.
* Include a `metadata` block at top of each artifact (YAML-like) with: `author_agent_id`, `timestamp_utc`, `git_commit_hash`, `input_datasets`, `random_seed`.
* All experiments must be reproducible: include random seeds, full environment spec (OS, language, library versions), and instructions to reproduce the run.

---

## REPO / ARTIFACT STRUCTURE (required)

```
/project-root
  /data_raw
  /data_processed
  /notebooks
  /src
    /models
    /simulations
    /analysis
    /tests
  /docs
    /cycle1
      cycle1_research.md
      cycle1_structural.md
      cycle1_summary.md
    /cycle2
      cycle2_research.md
      cycle2_structural.md
      cycle2_summary.md
    high_level_goals.md
    hypothesis_map.json
  environment.yml or requirements.txt
  LICENSE
  CHANGELOG.md
  README.md
```

Every commit must include a descriptive message. Use semantic versioning for artifacts.

---

# CYCLE 1 (Full specification)

### Cycle 1 — Research Phase

**Goal:** Collect a broad, multi-modal dataset and bibliography to ground later modelling and to characterise the problem space.

**Tasks (ordered):**

1. Create a `literature_map.md` with metadata (title, authors, year, URL, abstract, key claims) for at least 50 sources across disciplines: macroeconomics, monetary theory, heterodox economics, ecological economics, complex systems, network theory, agent-based modelling, game theory, behavioral economics, and applied cryptoeconomic systems. Tag each as `empirical`, `theoretical`, `simulation`, `policy`, or `case-study`.
2. Collect datasets (or dataset descriptions & acquisition plan if access limited): macro time series (GDP, money supply measures, credit volumes, asset prices), cross-sectional wealth/consumption data, top-income shares, credit/loan book summaries, central bank balance sheets, tax/transfer datasets, and historical cases of demurrage/negative interest experiments. Save metadata and access provenance in `/data_raw`.
3. Gather analogues: mutual credit systems, local currencies, basic income pilots, demurrage experiments (Wörgl, Freigeld discourse), and blockchain token models. Document mechanism rules and empirical outcomes.
4. Create `problem_spec.md` that restates the two primary user claims (no concept of surplus; redistribution as surplus signal) and expands them into testable hypotheses and failure modes.
5. Create `data_quality_report.md` that records coverage, biases, gaps and privacy/legal concerns.
6. Produce an initial `ethical_risk_register.md` listing potential harms or abuse vectors (exacerbating inequality, gaming, privacy loss, regulatory arbitrage).

**Outputs required:**

* `/docs/cycle1/cycle1_research.md` (use template below)
* `/data_raw/README.md` and dataset metadata
* `literature_map.md`
* `ethical_risk_register.md`

**Template for `/docs/cycle1/cycle1_research.md`:**

```
Rationale: Document sources and data that will ground Cycle 1.
Summary: Inventory of literature and datasets plus initial hypotheses and data gaps.

# 1. Executive bullets
- ...

# 2. Key literature (table)
- ...

# 3. Datasets & provenance
- ...

# 4. Hypotheses (testable)
- H1: ...
- H2: ...

# 5. Data limitations & next actions
- ...
```

---

### Cycle 1 — Thinking 1

**Goal:** Condense findings into high-level research goals and a hypothesis map.

**Tasks:**

1. Produce a `high_level_goals.md` (max 10 bullets) linking each goal to specific hypothesis tests and required data.
2. Create a `hypothesis_map.json` that enumerates primary and secondary hypotheses, expected observables, and null models.

**Deliverables:** `/docs/high_level_goals.md`, `/docs/hypothesis_map.json`

---

### Cycle 1 — Structural 1 (high-level testing strategy)

**Goal:** Design a virtual testing architecture for exploring dynamics and validating candidate mechanisms.

**Required Components (produce diagrams where useful, ASCII or Mermaid allowed):**

1. Agent-based simulation (ABS) layer specification:

   * Agent types (household, firm, bank/lender, central ledger, charity/redistributor)
   * State variables per agent (wealth, liquid money balance, credit exposure, consumption target/sufficiency threshold, propensity to redistribute, risk preference)
   * Interaction rules (trade, lending, saving, gifting/redistribution, credit default)
   * Monetary rule interface (plug-in methods for different money rule candidates)
2. Macroeconomic aggregate layer (optional DSGE-style aggregates) for calibration to historical time series.
3. Network layer (who transacts with whom; degree distribution; clustering). Ability to vary topology.
4. Data ingestion & calibration module: mapping observables to initial conditions and calibration procedure (e.g., moments matching).
5. Scenario generator: shock library (supply, demand, credit freeze, interest shock, productivity changes), and policy interventions (demurrage rates, redistribution triggers).
6. Observability and metrics subsystem (listed below).

**Produce:** `/docs/cycle1/cycle1_structural.md` with architecture diagram and API spec for "monetary rule" modules.

---

### Cycle 1 — Production 1 (initial code & tests)

**Goal:** Implement baseline simulation harness, a set of simple baseline monetary rules, and automated tests. **Do not** implement the new model yet; implement scaffolding to test candidate rules.

**Minimum deliverables:**

1. Baseline ABS implementation (`/src/simulations/abs_baseline.py` or notebook) with:

   * 1,000 agents default, parametrized.
   * Clear interfaces: `apply_monetary_rule(state, tx)` and `observe_metrics(state)`.
2. At least **three** baseline monetary rule modules as references (e.g., constant money supply growth with interest-bearing credit; demurrage token; mutual credit ledger with capped balances). Implementation must be small, tested, and documented.
3. Unit tests to verify conservation/flows and edge cases (e.g., negative balances, rounding, large transfers).
4. Automated experiment runner that runs an ensemble of `N` Monte Carlo runs and stores outputs (CSV or parquet).

**Run:** Execute the baseline experiments and record results.

**Produce:** `/docs/cycle1/cycle1_production.md` containing experiment logs, sample output plots/tables, and code links.

---

### Cycle 1 — Summary 1

**Goal:** Review findings and decide number of Cycle 2 rounds required.

**Tasks:**

1. Create `/docs/cycle1/cycle1_summary.md` with:

   * `Rationale:` and `Summary:` lines.
   * Bulleted review of what worked, main gaps, surprising behaviours.
   * A decision matrix listing candidate avenues for Cycle 2 and a recommended number of cycles (ex: 2 cycles: (2.1) Tooling and mid-level constructs; (2.2) Model exploration & robustness).
   * For each recommended Cycle 2.X, include scope, success criteria, estimated compute budget and timeline (absolute, but you must *execute* within this run if asked later — do not promise future background work now).

**Deliverable:** `/docs/cycle1/cycle1_summary.md`

---

# Cycle 2.X — Template (repeatable)

For each Cycle 2.X you must produce the four phases below. Start each file with `Rationale` and `Summary`.

### Thinking 2.X

* Reflect on Cycle 1 outputs and tests.
* Provide `2X_thinking.md` summarising which hypotheses were supported/refuted and new or revised hypotheses.

### Structural 2.X

* After pruning dead ends, design a mid-level toolset:

  * Diagnostics (Lyapunov-like stability checks, eigenvalue analysis of linearised aggregated dynamics).
  * Counterfactual engine.
  * Sensitivity analysis harness (Sobol or Morris screening).
  * Attack/gaming simulator to test exploitability.
* Provide API contract for each tool.

### Production 2.X

* Implement the mid-level tools as production-quality code with documentation and tests.
* Build at least one candidate monetary rule module that operationalises:

  * **Voluntary redistribution detection:** formal rule mapping observed transfers from private agents to an indicator of surplus (define windowing, thresholds, normalization).
  * **Individual sufficiency parameterisation:** an agent-level sufficiency target that affects saving/redistribution behaviour. Explicitly allow heterogeneity and learning.
  * **Systemic feedback:** how detected surplus and redistribution adjust monetary parameters (e.g., issuance/destruction, interest/demurrage, liquidity injections, or redistribution multipliers).
* Run experiments across parameter grid; store full outputs and random seeds.

**Important:** The agent must record exact definitions for any derived indicator (e.g., "surplus_index = rolling_30_day_net_gift_rate / median_consumption") and justify choices.

### Summary 2.X

* Produce `2X_summary.md` describing takeaways, limitations, known failure modes, and proposals for next Cycle 2.Y or finalisation.

---

# DETAILED METHODOLOGY & METRICS

### Hypothesis testing

* For each hypothesis define: null hypothesis H0, alternative H1, observable metric(s), statistical test(s), confidence level, and decision rule.
* Use bootstrap or permutation tests where assumptions of normality are violated.

### Core metrics (minimum)

* **Inequality measures:** Gini, Palma ratio, top1/top10 wealth shares (time series).
* **Liquidity health:** fraction of agents with insufficient liquid balances to meet sufficiency threshold.
* **Credit stress:** fraction of agents in default; loan-loss rate; counterparty exposures.
* **Velocity & effective money supply:** transaction counts per unit money, turnover.
* **Redistribution indicator:** measured voluntary transfers as fraction of disposable income; normalized by population median.
* **Systemic stability:** variance of aggregate consumption; frequency and magnitude of crashes; time to recovery after shocks.
* **Robustness:** sensitivity coefficients (Sobol indices) for key parameters.
* **Exploitability score:** vulnerability to simple gaming strategies (e.g., wash trades, synthetic redistribution).

### Convergence / stability success criteria (example)

* A candidate monetary model is **stable** if across 100 Monte Carlo runs under baseline shocks:

  * wealth inequality does not diverge (bounded Gini),
  * liquidity shortfalls < 5% of agents,
  * no systemic cascade resulting in >20% loan defaults,
  * behaviour is robust to ±20% parameter perturbations.

(These numerical thresholds are guidelines — the agent must propose and defend its thresholds in `cycleX_structural.md`.)

---

# SIMULATION & TECHNICAL SPEC

### Agent-based simulation details

* Time step: daily or monthly (specify). Provide mapping of time step to real-world units used for calibration.
* Population: variable (default 1000). Provide scaling tests for 10k+.
* Transactions: discretised, atomic, and logged.
* Persistence: all states snapshot every `T_snapshot` steps (configurable).

### Calibration

* Use moment-matching to historical series where possible (money supply growth, credit to GDP, consumption volatility). Document residuals and goodness of fit metrics.

### Code stack & reproducibility

* Preferred language: Python 3.10+ (or Julia if agent justifies). Use `numpy`, `pandas`, `numba` optionally, `pytest` for tests. For ABS, `mesa` is optional but allow plain implementations. For sensitivity analysis use `SALib`.
* Containerise runs via `Dockerfile` and include `environment.yml`.
* All experiments produce a `run_manifest.json` with: parameters, seed, commit hash, dataset snapshot references.

---

# ETHICS, SAFETY & REGULATORY CONSTRAINTS

* Include `ethical_risk_register.md` updates each cycle. For any mechanism that could enable harmful behaviour (unregulated surveillance, discriminatory targeting, evasion of regulation), add mitigation steps or refuse to implement.
* Respect privacy: when using microdata, anonymize and document transformations. If real, sensitive datasets are required but unavailable, design synthetic datasets with matched moments and document limitations.
* Logability: maintain an auditable decision log that explains why policy rules were selected or rejected.

---

# ATTACK & EXPLOITABILITY TESTS (required each cycle)

* Define a set of adversarial agent strategies (wash transfers, sybil accounts, collusion, time-locked flows) and run automated attack simulations to measure system leakage and false surplus signals.
* Produce an `exploitability_report.md` with attack descriptions, metrics, and countermeasures.

---

# COMMUNICATIONS & INDEXING (meta)

For machine-led indexing and discovery, require that every Markdown file include tags at top in `metadata` block with structured fields:

```
metadata:
  tags: [monetary, agent-based, surplus, redistribution, cycle1]
  hypotheses: [H1,H2]
  metrics: [gini,liquidity,defaults]
  cycle: 1
```

Also require short one-line `Rationale:` and `Summary:` at top (already mandated).

---

# TESTING & VALIDATION CHECKLIST (automated)

Every time the agent finishes a production phase, run an automated checklist and produce `validation_checklist.md`:

* [ ] All outputs contain `Rationale` and `Summary`.
* [ ] Code has unit tests and passes `pytest`.
* [ ] Experiments reproduce with same seed.
* [ ] Data provenance recorded.
* [ ] Ethical risk register updated.
* [ ] Exploitability tests executed.

---

# REPORTING & DECISION RULES

* Quantify uncertainty: include confidence intervals and sensitivity bands.
* Explicitly list assumptions and how relaxing them affects results.
* Use Pareto front visualisations to compare tradeoffs (inequality vs liquidity vs volatility).
* If a candidate mechanism passes all success criteria and is robust under attacks and sensitivity analysis, produce a `final_candidate_proposal.md` with implementation spec and governance recommendations (do not deploy; only propose).

---

# OUTPUT TEMPLATES (copyable)

**1) Document header template (MANDATORY for every document)**

```
Rationale: <one-sentence justification>
Summary: <one-sentence summary>

metadata:
  author_agent_id: <agent id>
  timestamp_utc: <ISO 8601>
  git_commit_hash: <hash>
  input_datasets: [ ... ]
  random_seed: 42
  tags: [ ... ]

# Title
...
```

**2) Experiment log template**

```
Rationale: Record of experiment parameters and results.
Summary: Single-line summary of result.

## Parameters
- seed: ...
- n_agents: ...
- monetary_rule: <module name>
- duration_steps: ...

## Output metrics
- gini_final: ...
- liquidity_shortfall_pct: ...
- default_rate: ...
...

## Artifacts
- output_file: runs/exp_2025-11-08_...
- commit: ...
```

---

# EVALUATION RUBRIC (for the agent to apply)

Score each candidate system along the following axes (0–5 each), justify scores and provide supporting plots/tables:

1. **Equity improvement** (reduces long-run inequality vs baseline)
2. **Liquidity safety** (reduces fraction of agents failing sufficiency)
3. **Resilience** (system recovers after shocks)
4. **Robustness** (low sensitivity to parameter tuning)
5. **Exploitability** (resistant to gaming)
6. **Implementability** (feasibility, transaction and administrative cost estimate)
7. **Ethical risk** (lower is better)

Combine scores into an explainable composite.

---

# FINAL NOTES TO THE AGENT

* Be explicit: when you compute any derived indicator, provide formula, units, and rationale.
* Archive raw outputs and scripts.
* Use reproducible random seeds and log them.
* For every decision to prune a path, add a `pruned_paths.md` entry explaining why.
* Maintain `CHANGELOG.md` summarising high-level changes each cycle.
* If you need external data that is restricted, build and document synthetic proxies.
