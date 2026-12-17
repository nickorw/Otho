# Otho — Evaluation results and tooling

This folder holds the cross-run evaluation tooling and results for the paper
*Exploring Agentic Architectures for Ontology Generation from Formal Requirements*. See the [top-level README](../README.md) for
an overview of the configurations.

## Contents

This folder is not a generation workflow — the workflows live in the sibling
configuration folders ([`single-agent`](../single-agent),
[`dual-agent`](../dual-agent), [`tri-agent`](../tri-agent)).
It holds the **cross-run evaluation tooling and results**: the generated
ontologies from every configuration, the reference ontologies, and the scripts
used to analyse and compare them in bulk.

**Evaluation scripts**
- `generate_ontology_report.py` — structural + quality report across all agent
  types, compared against the reference ontologies.
- `run_oops_report.py` — runs the OOPS! pitfall scanner across all result
  ontologies into a unified report.
- `analyze_logs.py` — aggregates run logs (timings, iterations, outcomes) across
  stories and configurations.
- `src/reviewers/reasoner_validator.py` — standalone HermiT / Pellet consistency
  checker (runnable on any ontology).

**Data & artifacts**
- `data/FinalResults/` — generated ontologies and validation data, per configuration.
- `data/TUMedifact/` — reference EDIFACT ontologies for comparison.
- `data/input/` — the CQ dataset (`OthoDataset.xlsx`).
- `oops_report.md`, `run_timing_analysis.md` — generated reports.

## Setup

```bash
cd results
pip install -r requirements.txt
```

The OOPS! report script expects a local OOPS! Pitfall Scanner (Docker):
```bash
docker run -p 80:8080 mpovedavillalon/oops:v2
```
