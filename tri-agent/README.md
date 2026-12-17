# Otho — Tri-Agent configuration (Iteration 3)

This folder contains the **Tri-Agent** configuration of *Otho*, the framework
evaluated in the paper *Exploring Agentic Architectures for Ontology Generation from Formal Requirements*.
Otho generates OWL 2 ontologies from a *Story* (domain context plus
Competency Questions) using LLM-based agents. See the
[top-level README](../README.md) for an overview of all configurations and
of the evaluation results.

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

The agentic configurations share a persistent **agent workspace / scratchpad**
carrying planning notes, CQ-to-construct mappings, and correction history across
reasoning loops — providing an inspectable, auditable record of each run.

## LLM Configuration

Otho is **model-agnostic**. It ships with a working **direct Google Gemini**
path; any other provider is left as a placeholder for you to plug in. Two places
to wire up a model:

1. **`src/utils/llm_manager.py`** — central LLM setup:
   - `call_gemini(...)` / `get_gemini_llm(...)` — working direct Gemini path via
     the `google-genai` SDK (reads `GEMINI_API_KEY` from `.env`).
   - `get_openai_llm(...)`, `call_openai(...)`, `get_anthropic_llm(...)`,
     `call_anthropic(...)` — **placeholder stubs** raising `NotImplementedError`;
     implement them with your own provider SDK to add those backends.
   - `call_llm(llm_type, prompt, model=None)` — dispatcher over the above.
2. **The workflow nodes** (`src/agents/nodes.py`) — agents obtain their LLM via
   `get_gemini_llm(...)`. Swap that call for your own provider's
   LangChain-compatible object to change the model used by the workflow.

> Only the Gemini path is functional as shipped. **Plug in your own model** in
> `llm_manager.py` or directly in the workflow nodes to run other providers.

## Usage

### Basic Usage
```bash
python otho.py --story-id MusicS
```

Generates a complete OWL ontology for all CQs of a Story: the agent plans on a
persistent scratchpad, generates OWL, self-validates syntax (RDFlib), checks
pitfalls (OOPS!), iterates until validation passes, and saves the result.

### Available Story IDs
- `MusicS` — Music streaming domain
- `HospitalS` — Hospital management domain
- `FestS` — Festival organization domain
- `EDIFACT` — UN/EDIFACT (EANCOM) domain benchmark (tri-agent configuration)

### Command-Line Options
```bash
# Generate ontology for a specific story
python otho.py --story-id <STORY_ID>

# Use default story (MusicS)
python otho.py

# Benchmark mode: run all stories N times
python otho.py --benchmark <N>
```

**Options:**
- `--story-id <STORY_ID>`: Story ID to process (default: MusicS)
- `--benchmark <N>`: Run all stories N times for benchmarking

### Output Files
All outputs are saved to `data/output/` subdirectories with timestamps:
- `ontologies/{story_id}_ontology_{timestamp}.owl` — Final validated ontology
- `validations/{story_id}_validation_{timestamp}.json` — Validation results (syntax + pitfalls)
- `validations/{story_id}_validation_{timestamp}.xml` — OOPS! XML report
- `scratchpads/{story_id}_scratchpad_{timestamp}.json` — Agent planning and iteration history
- `reviews/{story_id}_review_iter{N}_{timestamp}.json` — Review reports per iteration

Execution logs are saved to `logs/` (human-readable `.log` and structured `.json`).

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

> **This configuration (`tri-agent`, Iteration 3)** implements the tri-agent
> configuration and is applied to the domain-specific EDIFACT benchmark.

Otho is built on **LangGraph**. This configuration extends the dual-agent
generator–reviewer loop with a third specialized agent — a **Domain Expert** —
consulted on demand by the generator during its reasoning loop:

```
get_story_node
    ↓
ontology_generation_agent (initial generation)
    │   ↕ consults Domain Expert (ask_edifact_expert / audit_owl_with_expert tools)
    ↓
advisory_review_node (iteration 1)
    ↓
review_routing_node
    ├─→ [< 2 iterations] → ontology_generation_agent (refinement) → advisory_review_node (iteration 2)
    └─→ [≥ 2 iterations] → validate_and_save_node (3-pillar validation) → end_node
```

**Generator agent tools:** `update_scratchpad`, `read_scratchpad`,
`validate_syntax_tool`, `check_pitfalls_tool`, `save_final_ontology`, plus the
Domain Expert consultation tools (`ask_edifact_expert`,
`audit_owl_with_expert`).

**Reviewer** — an independent LLM call (no access to the generator's tools or
scratchpad) evaluating CQ coverage, OWL 2 constraint adherence, structural depth
/ axiom richness, and modeling appropriateness.

**Domain Expert** — a separate LLM agent carrying authoritative EDIFACT/EANCOM
knowledge (segment hierarchy, cardinality/status rules, qualifier semantics),
exposed to the generator as consultation tools. Like the generator and reviewer,
the Domain Expert runs on the pluggable LLM backend (see
[LLM Configuration](#llm-configuration)) — in the published build its model,
along with the others, is a placeholder for you to wire up.

## Project Structure
```
src/
├── agents/
│   ├── workspace.py            # AgentWorkspace — mutable state container
│   ├── tools.py                # Validation tools (syntax, pitfalls)
│   └── nodes.py                # StateGraph nodes and workflow logic
├── models/
│   └── requirement_models.py   # Story and CompetencyQuestion models
├── prompts/
│   ├── prompt_manager.py
│   ├── prompts.yaml            # Agent prompts with tool documentation
│   └── owl2_datatype_map.txt   # OWL2 datatype reference
├── reviewers/
│   ├── reviewer.py             # RDFSyntaxReviewer, OopsPitfallReviewer
│   └── reasoner_validator.py   # Reasoner-based validation
└── utils/
    ├── agent_logger.py         # Structured logging
    ├── excel_processor.py      # Dataset loading
    ├── file_handler.py         # File I/O operations
    ├── llm_manager.py          # LLM configuration (plug in your model here)
    ├── ontology_converter.py   # OWL format conversion
    ├── oops_parser.py          # OOPS! XML parsing
    ├── timing.py               # Execution timing utilities
    └── validation_logger.py    # Validation-specific logging

data/
├── input/                      # Dataset with CQs (OthoDataset.xlsx)
└── output/                     # Generated ontologies, reviews, scratchpads, validations

logs/                           # Agent execution logs
tests/                          # Unit and integration tests

otho.py                         # Main entry point with LangGraph workflow
```

## Installation

### Prerequisites
- Python 3.10+
- Docker (for the OOPS! Pitfall Scanner)

### Setup
1. Change into this configuration's folder (each folder is self-contained):
   ```bash
   cd tri-agent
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
4. (Optional) Plug in a different LLM provider — see [LLM Configuration](#llm-configuration).
5. Start the OOPS! Pitfall Scanner:
   ```bash
   docker run -p 80:8080 mpovedavillalon/oops:v2
   ```

## Requirements
See `requirements.txt` for the full list. Main dependencies:
- `langgraph` — agent workflow framework
- `rdflib` — RDF/OWL parsing and validation
- `owlready2` — ontology handling and reasoning
- `google-genai` — direct Gemini API client
- `langchain-google-genai` — LangChain-compatible Gemini for the agent workflow
- `pandas` — dataset processing
- `pydantic` — data models
