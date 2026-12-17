# Otho — Agentic Architectures for Ontology Generation

Supplemental material for the paper *Exploring Agentic Architectures for
Ontology Generation from Formal Requirements*.

*Otho* generates OWL 2 ontologies (Turtle) from a *Story* (domain context plus
a set of Competency Questions, CQs) using LLM-based agents. It is realized as
three configurations of increasing autonomy and collaboration, evaluated on a
benchmark derived from the UN/EDIFACT D.96A EANCOM INVOIC message type.

## Repository layout

Each configuration folder is self-contained: change into it to inspect or
reproduce that experiment.

| Folder | Paper | Description |
|---|---|---|
| [`single-agent/`](single-agent) | Sec. 3.2, Iteration 1 | Single ReAct agent with scratchpad, inline syntax and pitfall validators, and a save tool. |
| [`dual-agent/`](dual-agent) | Sec. 3.3, Iteration 2 | Generator plus an independent Reviewer in a two-cycle review–refinement loop. |
| [`tri-agent/`](tri-agent) | Sec. 3.4, Iteration 3 | Dual-agent extended with an EDIFACT Domain Expert agent (`ask` and `audit` tools). |
| [`results/`](results) | Sec. 4 | Generated ontologies, aggregated results, reference ontology, and evaluation scripts. |

## Where to find what

| Artifact | Location |
|---|---|
| Agent prompts (Generator, Reviewer, refinement, Domain Expert) | `<configuration>/src/prompts/prompts.yaml` |
| Benchmark dataset (EDIFACT Story and 14 CQs) | `<configuration>/data/input/`, `results/data/input/` |
| Reference ontology and its reduced subset (Sec. 4.1) | `results/data/TUMedifact/` |
| All generated ontologies (20 per configuration) | `results/data/FinalResults/Ontologies/{singleAgent,dualAgent,triAgent}/All/` (also `<configuration>/data/output/`) |
| Aggregated execution and validation results (Table 2) | `results/data/FinalResults/Ontologies/{singleAgent,dualAgent,triAgent}/log_analysis_{data.json,report.txt}`, `results/oops_report.md`, `results/run_timing_analysis.md` |
| Structural metrics (Table 3) | `results/data/FinalResults/ontology_report*.md`, produced by `results/generate_ontology_report.py` |
| Expert-panel material (Sec. 4.4): guidelines, rubric, and the anonymized ontologies given to the panel | `results/data/FinalResults/Selected/` |

The reference ontology archive in `Selected/` is named so that evaluators open
it only after completing their individual scores, as required by the
guidelines.

## Reproducing the experiments

1. `cd` into a configuration folder and follow its README (installation,
   environment variables, and usage).
2. Start the OOPS! Pitfall Scanner locally:
   `docker run -p 80:8080 mpovedavillalon/oops:v2`.
3. Run the configuration in batches; each run writes its ontology and logs.
4. Aggregate the run logs with `analyze_logs.py`, and recompute pitfalls,
   reasoner consistency (HermiT/Pellet), and structural metrics with the scripts
   in `results/`. The raw run logs of the reported batches are not included;
   their aggregates are, and the validation and structural metrics can also be
   recomputed directly from the published ontologies.
