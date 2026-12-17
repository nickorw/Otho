# Otho

**Towards LLM-Based Agentic AI Ontology Generation from Formal Requirements**

This repository contains the reference implementation, experimental materials,
and reproducibility artifacts for the master's dissertation of the same title
(Graduate Program in Applied Computing, UNISINOS, 2026).

Otho generates formal **OWL 2 ontologies** for business domains using
autonomous, LLM-based AI agents driven by expert-crafted **Competency Questions
(CQs)**. It is provided so the experiments described in the dissertation can be
reviewed and reproduced.

## Experimental Configurations

The research evaluates four architectural configurations of increasing autonomy
and collaboration. **Each configuration lives on its own branch** of this
repository — check out the corresponding branch to review or reproduce that
experiment:

| Branch | It. | Description |
|---|---|---|
| [`workflow`](../../tree/workflow) | 0 | **Workflow** — fully automated, pre-orchestrated pipeline extending the *MemorylessCQbyCQ* method (per-CQ generation → combination → refinement). Reference configuration. |
| [`single-agent`](../../tree/single-agent) | 1 | **Single ReAct Agent** — one autonomous ReAct agent owning the whole task (planning, generation, validation, self-correction) in a single agentic loop. |
| [`dual-agent`](../../tree/dual-agent) | 2 | **Dual-Agent** — Generator + independent Reviewer in a structured review-and-refinement loop. |
| [`tri-agent-edifact`](../../tree/tri-agent-edifact) | 3 | **Tri-Agent** — dual-agent extended with a Domain Expert agent (EDIFACT/EANCOM authority), applied to the domain-specific benchmark. |

> **You are on the `workflow` branch (Iteration 0).** This is the fully
> automated pipeline reference configuration. Check out another branch to review
> a different configuration.

## Shared Framework

All configurations share a common **input–output contract** and the same
**three-pillar validation protocol**, differing only in the internal
architecture used to generate the ontology.

**Input — a Story**, comprising:
- **Context**: domain-specific text serving as the primary knowledge source.
- **Competency Questions (CQs)**: formal queries the resulting ontology must answer.

**Output**: a syntactically valid, semantically coherent OWL 2 ontology in
Turtle syntax that answers all provided CQs.

**Three-pillar validation** (applied to every generated ontology):
1. **Syntax** — RDF/Turtle verified with RDFlib.
2. **Pitfalls** — modeling anti-patterns detected via the OOPS! Pitfall Scanner.
3. **Consistency** — Description Logic reasoners (HermiT, Pellet) detect inconsistencies and unsatisfiabilities.

## LLM Configuration

Otho is **model-agnostic**. It ships with a working **direct Google Gemini**
path; any other provider is left as a placeholder for you to plug in. LLM access
is centralized in **`src/utils/llm_manager.py`**:

- `call_gemini(...)` / `get_gemini_llm(...)` — working direct Gemini path via the
  `google-genai` SDK (reads `GEMINI_API_KEY` from `.env`).
- `get_openai_llm(...)`, `call_openai(...)`, `get_anthropic_llm(...)`,
  `call_anthropic(...)` — **placeholder stubs** raising `NotImplementedError`;
  implement them with your own provider SDK to add those backends.
- `call_llm(llm_type, prompt, model=None)` — the dispatcher used by this
  pipeline. `'gemini-direct'` / `'gemini'` / `'google'` route to the working
  Gemini path; `'openai'` and `'anthropic'` route to the placeholder stubs.

The pipeline entry point (`otho.py`) selects the provider through the module-level
`llm_type` variable. Set it to `"gemini-direct"` to use the working Gemini path,
or plug in your own provider in `llm_manager.py`.

> Only the Gemini path is functional as shipped. **Plug in your own model** in
> `llm_manager.py` to run other providers.

## Usage

### Full Pipeline
```bash
python otho.py --story-id MusicS
```
Generates OWL for each CQ, validates, combines them into a single ontology, and
automatically attempts to fix any OOPS! pitfalls.

### Available Story IDs
- `MusicS` — Music streaming domain
- `HospitalS` — Hospital management domain
- `FestS` — Festival organization domain

### Command-Line Options
```bash
# Process a specific story (default: MusicS)
python otho.py --story-id <STORY_ID>

# Skip CQ generation and jump directly to the combination phase
# (loads existing per-CQ OWL files from data/output/)
python otho.py --story-id MusicS --skip-to-combine

# Run the story N times without sharing context between runs
python otho.py --story-id MusicS --repeat <N>
```

**Options:**
- `--story-id <STORY_ID>`: Story ID to process (default: MusicS)
- `--skip-to-combine`: Skip generation, load existing OWL files, run combination + validation
- `--repeat <N>`: Run the story N times independently (for benchmarking)

## Environment Setup

### API Keys
Copy `.env.example` to `.env` and add your key(s):
```bash
cp .env.example .env
```
```bash
# .env
GEMINI_API_KEY=your-gemini-api-key-here
```
If you plug in a different provider, add whatever environment variables its SDK requires.

### OOPS! Pitfall Scanner
Pitfall detection uses the OOPS! Pitfall Scanner, run locally via Docker:
1. Run the container:
   ```bash
   docker run -p 80:8080 mpovedavillalon/oops:v2
   ```
2. Optionally mount WordNet:
   ```bash
   docker run -v ./WordNet:/usr/local/tomcat/WordNet -p 80:8080 mpovedavillalon/oops:v2
   ```
3. Access the scanner at: http://localhost/OOPS/

## Architecture

> **This branch (`workflow`, Iteration 0)** implements the fully automated
> pipeline — no autonomous agents.

Otho is built on **LangGraph**. This configuration is a deterministic,
pre-orchestrated pipeline: the LLM is invoked per Competency Question with no
memory across CQs (the *MemorylessCQbyCQ* strategy), fragments are combined into
a single ontology, and the merged ontology is refined against OOPS! pitfalls.
Branching is governed solely by validation outcomes, not by agent decisions:

```
per-CQ generation  (call_llm once per CQ)  →  syntax validation (+ retry)
        ↓
combination  (call_llm merges all fragments into one ontology)
        ↓
combined-ontology refinement  (call_llm corrects OOPS! pitfalls, up to 5 iterations)
        ↓
final 3-pillar validation  (syntax + OOPS! + HermiT/Pellet reasoners)
```

All LLM calls go through `call_llm(...)` in `src/utils/llm_manager.py`; the
review/validation stages are deterministic (RDFlib, OOPS!, reasoners), not
LLM-based. See the other branches for the agent-based configurations.

## Project Structure
```
src/
├── workflow/
│   └── graph_nodes.py          # (node definitions placeholder)
├── models/
│   └── requirement_models.py   # Story and CompetencyQuestion models
├── prompts/
│   ├── prompt_manager.py
│   ├── prompts.yaml            # Pipeline prompts
│   └── owl2_datatype_map.txt   # OWL2 datatype reference
├── reviewers/
│   ├── reviewer.py             # RDFSyntaxReviewer, OopsPitfallReviewer
│   └── reasoner_validator.py   # Reasoner-based validation
└── utils/
    ├── excel_processor.py      # Dataset loading
    ├── file_handler.py         # File I/O operations
    ├── llm_manager.py          # LLM configuration (plug in your model here)
    ├── ontology_converter.py   # OWL format conversion
    └── oops_parser.py          # OOPS! XML parsing

data/
├── input/                      # Dataset with CQs (OthoDataset.xlsx)
└── output/                     # Generated ontologies and validation results

otho.py                         # Main entry point — the LangGraph pipeline
```

## Installation

### Prerequisites
- Python 3.10+
- Docker (for the OOPS! Pitfall Scanner)

### Setup
1. Clone the repository and check out the configuration you want to reproduce:
   ```bash
   git clone <repository>
   cd Otho
   git checkout workflow
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure environment variables:
   ```bash
   cp .env.example .env
   # edit .env and add your GEMINI_API_KEY (or your own provider's keys)
   ```
4. Start the OOPS! Pitfall Scanner:
   ```bash
   docker run -p 80:8080 mpovedavillalon/oops:v2
   ```

## Requirements
See `requirements.txt` for the full list. Main dependencies:
- `langgraph` — pipeline/workflow framework
- `rdflib` — RDF/OWL parsing and validation
- `owlready2` — ontology handling and reasoning
- `google-genai` — direct Gemini API client
- `langchain-google-genai` — LangChain-compatible Gemini
- `pandas` — dataset processing
- `pydantic` — data models

## License

Released under the [MIT License](LICENSE).

## Citation

> Nickolas de Rezende Werckmeister. *Towards LLM-Based Agentic AI Ontology
> Generation from Formal Requirements.* Master's dissertation, Graduate Program
> in Applied Computing, Universidade do Vale do Rio dos Sinos (UNISINOS),
> São Leopoldo, 2026.
