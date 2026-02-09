# Use Case Demo Quickstart

This is the simplest demo path for the LegalMind-style use case.
For a recruiter/interview-ready functional + scope document, see:
- `docs/UseCase_Demo_Documentation.md`

## 1. Start server

```bash
cd lightrag
lightrag-server
```

## 2. Upload documents

Use the WebUI or your existing upload flow. Wait until documents are in `processed` state.

## 3. Run fully from WebUI (recommended for recording)

In `Retrieval` tab:
- Type only the natural-language question in the input box.
- Keep `Use Case Demo -> Use server use-case mode` enabled.
- Keep `Use Case Demo -> Agentic evaluation` enabled.
- Click send.

The assistant response will include:
- answer text
- `Sources` section
- `Agentic Evaluation` section (compliance auditor, shepardizer, adversarial lawyer)

## 4. Optional terminal query

If you want the same flow from terminal:

In another terminal:

```bash
cd lightrag
python examples/legal_use_case_demo.py \
  --query "What indemnity obligations are defined in our contracts?"
```

Optional with chunk text included:

```bash
python examples/legal_use_case_demo.py \
  --query "What liability caps apply across agreements?" \
  --include-chunk-content
```

## 5. Run with agentic evaluation (terminal)

This prints three evaluation blocks in output:
- `compliance_auditor`
- `shepardizer`
- `adversarial_lawyer`

```bash
python examples/legal_use_case_demo.py \
  --query "What liability caps apply across agreements?" \
  --include-chunk-content \
  --agentic-eval
```

## What this endpoint does

The endpoint used by this script is `POST /query/usecase`.
It always:
- uses `hybrid` retrieval mode,
- includes references (citations),
- enables reranking (if configured),
- uses a legal-safe prompt that requires "I do not know..." when evidence is insufficient.

When `--agentic-eval` is used, the endpoint is `POST /query/usecase/evaluate`.
