# LegalMind Use-Case Demo Documentation (MVP)

## 1. Objective

This demo shows how LightRAG was adapted to satisfy the "Gen AI - Use Case" brief for a legal assistant:

- high factual accuracy with source attribution
- citation-first responses
- "I do not know" fallback when evidence is insufficient
- agentic evaluation to stress-test response quality

This is an MVP demonstration for interview/recruiter review, not a full production release.

## 2. What Was Implemented

### API additions

Main implementation file:

- `lightrag/api/routers/query_routes.py`

New endpoints:

- `POST /query/usecase`
- `POST /query/usecase/evaluate`

Behavior of `/query/usecase` is fixed for demo consistency:

- forces `hybrid` retrieval mode
- enables reranking
- includes references/citations
- injects legal-safe prompt with explicit fallback:
  - `I do not know based on the provided documents.`

`/query/usecase/evaluate` adds inline agentic evaluation output with three blocks:

- `compliance_auditor`
- `shepardizer`
- `adversarial_lawyer`

### WebUI additions

Updated files:

- `lightrag_webui/src/features/RetrievalTesting.tsx`
- `lightrag_webui/src/components/retrieval/QuerySettings.tsx`
- `lightrag_webui/src/api/lightrag.ts`
- `lightrag_webui/src/stores/settings.ts`

New demo controls in Retrieval settings:

- `Use server use-case mode`
- `Agentic evaluation`
- `Groundedness threshold`
- `Adversarial follow-up count`

### Demo client script

Added helper script:

- `examples/legal_use_case_demo.py`

Supports:

- standard use-case query call
- evaluated query call (`--agentic-eval`)
- configurable threshold and adversarial count

## 3. Requirement Coverage Matrix (Case Study vs MVP)

| Case-study ask | MVP status | Notes |
|---|---|---|
| Modular RAG pattern | Partially covered | Built on LightRAG modular architecture; demo focused on query/evaluation path. |
| Ingestion pipeline (decoupled, parsing/chunking/metadata) | Existing LightRAG baseline | Not redesigned in this demo; relies on existing upload/index pipeline. |
| Hybrid retrieval (semantic + keyword) | Covered | Use-case flow fixes mode to `hybrid`. |
| Re-ranking stage | Covered | `enable_rerank=True` in use-case query flow (requires configured rerank model). |
| Citation-first generation + "I do not know" fallback | Covered | Prompt enforces citations and exact fallback string. |
| Adversarial Lawyer agent | Covered (MVP form) | Auto-generated follow-up stress questions and pass/fail per response. |
| Compliance Auditor agent | Covered (MVP form) | Groundedness check via lexical overlap + fallback awareness. |
| Shepardizer agent | Covered (MVP form) | Checks references exist and include IDs/paths. |
| Automated unit tests with Ragas/DeepEval | Not implemented | Out of scope for this MVP demo timeline. |
| Synthetic 50+ golden dataset generation | Not implemented | Could be next phase. |
| GitHub Actions quality gate | Not implemented | Could be next phase. |

## 4. Agentic Evaluation Logic (Current MVP)

### 4.1 Compliance Auditor

- Computes lexical overlap score between answer tokens and retrieved chunk tokens.
- Passes if:
  - score >= groundedness threshold, or
  - model explicitly uses insufficient-context fallback.

### 4.2 Shepardizer

- Verifies returned citations exist.
- Checks each reference has `reference_id` and `file_path`.
- Combines citation validity with groundedness/fallback status.

### 4.3 Adversarial Lawyer

- Runs explicit adversarial questions (if provided), otherwise auto-generates follow-ups.
- Queries each follow-up through the same use-case path.
- Evaluates each follow-up with groundedness + references check.
- Produces per-question pass/fail and aggregate pass/fail.

## 5. How To Run the Demo

### 5.1 Server

```bash
cd lightrag
lightrag-server
```

### 5.2 Upload documents

- Use WebUI upload or your current ingestion path.
- Wait until document state is `processed`.

### 5.3 Run from WebUI (recommended for interview recording)

In Retrieval tab:

- enable `Use server use-case mode`
- enable `Agentic evaluation`
- ask legal-domain question

Expected response sections:

- answer text
- `Sources`
- `Agentic Evaluation`

### 5.4 Run from terminal (optional)

```bash
cd lightrag
python examples/legal_use_case_demo.py \
  --query "What liability caps apply across agreements?" \
  --include-chunk-content \
  --agentic-eval \
  --groundedness-threshold 0.2 \
  --adversarial-count 2
```

## 6. Example API Calls

### 6.1 Query-only

```bash
curl -X POST http://localhost:9621/query/usecase \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What indemnity obligations are defined in our contracts?",
    "top_k": 20,
    "chunk_top_k": 20,
    "include_chunk_content": true
  }'
```

### 6.2 Query + evaluation

```bash
curl -X POST http://localhost:9621/query/usecase/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What liability caps apply across agreements?",
    "top_k": 20,
    "chunk_top_k": 20,
    "include_chunk_content": true,
    "groundedness_threshold": 0.2,
    "adversarial_count": 2
  }'
```

## 7. Config Knobs Used for MVP

Relevant environment toggles:

- `DEFAULT_QUERY_MODE` (default fallback mode when not passed)
- `FORCE_HYBRID_QUERY` (force non-usecase query routes to hybrid)
- `FORCE_INCLUDE_REFERENCES` (force references in query routes)
- `AGENTIC_GROUNDEDNESS_THRESHOLD` (evaluation threshold default)
- `AGENTIC_MAX_ADVERSARIAL_QUESTIONS` (upper bound for follow-ups)

## 8. Known Gaps and Honest Scope

This demo intentionally does not yet include:

- Ragas/DeepEval-driven automated regression tests
- synthetic golden dataset generation at 50+ scale
- CI/CD quality gates (GitHub Actions)

Reason:

- objective for this phase was to prove end-to-end use-case behavior and agentic evaluation concept quickly for stakeholder review.

Planned next hardening phase:

1. Add golden dataset generation workflow
2. Wrap faithfulness/relevance/context metrics in pytest
3. Add CI gate to fail on metric regression

## 9. What To Share With Recruiter

Minimum package:

1. This document (`docs/UseCase_Demo_Documentation.md`)
2. Quickstart (`docs/UseCase_Demo_Quickstart.md`)
3. 2-3 screenshot snippets of:
   - answer with references
   - agentic evaluation section
   - one fail/pass adversarial example
4. Optional short terminal run log from `examples/legal_use_case_demo.py --agentic-eval`

This is enough for an interview conversation as long as scope and next steps are stated clearly.
