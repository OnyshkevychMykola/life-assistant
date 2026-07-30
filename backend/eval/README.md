# Agent Evaluation Suite

Evaluates the LangGraph memory agent across 7 scenarios.

## Prerequisites

- Backend running: `uvicorn app.main:app --reload`
- PostgreSQL with pgvector available
- `OPENAI_API_KEY` set in `.env`

## Run

```bash
cd backend
python eval/eval_agent.py
```

## What it tests

| TC | Scenario | Automated | Manual |
|---|---|---|---|
| TC-01 | Relevant retrieval (deposit) | intent, retrieved ≥ 1, similarity ≥ 0.65 | answer references past case |
| TC-02 | Multi-situation retrieval (consumer rights) | intent, retrieved ≥ 2 | multiple situations cited |
| TC-03 | Irrelevant query (cooking recipe) | intent, similarity < 0.55, saved == False | no memory hallucination |
| TC-04 | Save new episode | intent == save_situation, saved == True | confirmation in answer |
| TC-05 | Skip trivial lookup | intent, saved == False | no spurious save |
| TC-06 | Cross-domain accuracy (car repair) | intent, retrieved ≥ 1, correct top result | car mechanic situation in top-2 |
| TC-07 | Archived memory exclusion | — (manual DB update required) | archived record not retrieved |

## Cleanup

The script automatically seeds and removes test situations (prefixed with `[EVAL]`).
TC-07 requires a manual DB status update and cleanup.
