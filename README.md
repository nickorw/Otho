# Otho

**Towards LLM-Based Agentic AI Ontology Generation from Formal Requirements**

Reference implementation, experimental materials, and reproducibility artifacts
for the master's dissertation of the same title (Graduate Program in Applied
Computing, UNISINOS, 2026).

Otho generates formal **OWL 2 ontologies** for business domains using
autonomous, LLM-based AI agents driven by expert-crafted **Competency Questions
(CQs)**. It is provided so the experiments described in the dissertation can be
reviewed and reproduced.

## Experimental Configurations

The research evaluates four architectural configurations of increasing autonomy
and collaboration. **Each configuration lives on its own branch** — check out
the corresponding branch to review or reproduce that experiment:

| Branch | It. | Description |
|---|---|---|
| [`workflow`](../../tree/workflow) | 0 | **Workflow** — fully automated, pre-orchestrated pipeline extending the *MemorylessCQbyCQ* method (per-CQ generation → combination → refinement). Reference configuration. |
| [`single-agent`](../../tree/single-agent) | 1 | **Single ReAct Agent** — one autonomous ReAct agent owning the whole task (planning, generation, validation, self-correction) in a single agentic loop. |
| [`dual-agent`](../../tree/dual-agent) | 2 | **Dual-Agent** — Generator + independent Reviewer in a structured review-and-refinement loop. |
| [`tri-agent-edifact`](../../tree/tri-agent-edifact) | 3 | **Tri-Agent** — dual-agent extended with a Domain Expert agent (EDIFACT/EANCOM authority), applied to the domain-specific benchmark. |

Every configuration produces a syntactically valid, semantically coherent OWL 2
ontology (Turtle) from a *Story* — domain context plus a set of CQs — and is
assessed by the same three-pillar validation: **syntax** (RDFlib), **pitfalls**
(OOPS! Pitfall Scanner), and **logical consistency** (HermiT / Pellet reasoners).

## This Branch (`main`)

`main` is not a generation workflow — the workflows live on the branches above.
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
- `diagrams/` — architecture diagrams.

## Setup

```bash
git clone <repository>
cd Otho
pip install -r requirements.txt
```

The OOPS! report script expects a local OOPS! Pitfall Scanner (Docker):
```bash
docker run -p 80:8080 mpovedavillalon/oops:v2
```

## License

Released under the [MIT License](LICENSE).

## Citation

> Nickolas de Rezende Werckmeister. *Towards LLM-Based Agentic AI Ontology
> Generation from Formal Requirements.* Master's dissertation, Graduate Program
> in Applied Computing, Universidade do Vale do Rio dos Sinos (UNISINOS),
> São Leopoldo, 2026.
