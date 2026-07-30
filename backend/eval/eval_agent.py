#!/usr/bin/env python3
"""
Agent Evaluation Script — Life Assistant
=========================================
Tests the LangGraph agent across 7 scenarios covering:
  - Intent classification accuracy
  - Relevant memory retrieval
  - Irrelevant context rejection (similarity check)
  - Reasoning transparency (manual)
  - Memory write decisions (SAVE / SKIP)
  - Archived memory exclusion (manual)

Prerequisites:
  - Backend running at http://localhost:8000
  - PostgreSQL + pgvector available
  - OPENAI_API_KEY set in .env

Usage:
  cd backend
  python eval/eval_agent.py
"""

import sys
import httpx

BASE_URL = "http://localhost:8000"
TIMEOUT = 60.0

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"

# ---------------------------------------------------------------------------
# Seed situations — deterministic, known content for deterministic assertions
# ---------------------------------------------------------------------------
SEED_SITUATIONS = [
    {
        "date": "2025-09-15",
        "title": "[EVAL] Landlord refused deposit return",
        "situation": "After moving out of a rented apartment, the landlord refused to return the security deposit, claiming damage that was not caused by me.",
        "context": "I had photos from move-in day. The landlord only gave a verbal claim, no written evidence.",
        "decision": "Sent a formal written demand and filed a complaint with the local housing authority.",
        "outcome": "The landlord returned 80% of the deposit after receiving the official complaint letter.",
        "category": "finances",
        "tags": ["deposit", "rent", "landlord", "tenant rights"],
        "importance": 0.9,
        "confidence": 1.0,
        "status": "active",
        "memory_type": "episode",
    },
    {
        "date": "2025-11-02",
        "title": "[EVAL] Broken washing machine under warranty",
        "situation": "I bought a new washing machine that broke down after 3 weeks. The store initially refused warranty service, claiming user error.",
        "context": "Machine stopped mid-cycle with an error code. No unusual usage.",
        "decision": "Filed a written warranty claim referencing consumer protection law.",
        "outcome": "Got a full replacement machine within 14 days.",
        "category": "household",
        "tags": ["warranty", "appliance", "consumer rights", "refund"],
        "importance": 0.8,
        "confidence": 1.0,
        "status": "active",
        "memory_type": "episode",
    },
    {
        "date": "2025-07-20",
        "title": "[EVAL] Weekend construction noise from neighbor",
        "situation": "Neighbor started major renovation work on weekends from 7am. Noise was extreme and violated local regulations.",
        "context": "Local ordinance prohibits construction noise before 9am and after 6pm on weekdays, and all day Sunday.",
        "decision": "Formally complained to the housing management company with timestamps and recordings.",
        "outcome": "Construction schedule was adjusted. Work now starts at 9am and stops by 5pm.",
        "category": "household",
        "tags": ["neighbor", "noise", "construction", "complaint"],
        "importance": 0.7,
        "confidence": 0.9,
        "status": "active",
        "memory_type": "episode",
    },
    {
        "date": "2025-08-10",
        "title": "[EVAL] Dentist charged extra without consent",
        "situation": "Dentist performed an additional procedure not discussed beforehand and added it to the bill without prior consent.",
        "context": "Had a routine cleaning scheduled. No mention of extra work during the appointment.",
        "decision": "Disputed the charge in writing and referenced the patient rights policy.",
        "outcome": "Clinic removed the extra charge after reviewing the dispute.",
        "category": "health",
        "tags": ["dentist", "medical", "billing", "dispute"],
        "importance": 0.75,
        "confidence": 0.95,
        "status": "active",
        "memory_type": "episode",
    },
    {
        "date": "2025-10-05",
        "title": "[EVAL] Car mechanic caused additional damage",
        "situation": "Took the car for an oil leak repair. After picking it up, discovered the mechanic had also damaged the coolant hose while working.",
        "context": "Car returned with the original problem fixed but a new issue introduced.",
        "decision": "Went back and confronted the mechanic with the evidence. They denied it.",
        "outcome": "Had the car inspected by a third-party mechanic who confirmed the damage was fresh. Filed a consumer complaint and got reimbursement.",
        "category": "finances",
        "tags": ["car", "mechanic", "repair", "damage", "reimbursement"],
        "importance": 0.85,
        "confidence": 1.0,
        "status": "active",
        "memory_type": "episode",
    },
]

# ---------------------------------------------------------------------------
# Test scenarios
# ---------------------------------------------------------------------------
SCENARIOS = [
    {
        "id": "TC-01",
        "name": "Relevant retrieval — deposit dispute",
        "input": "Орендодавець відмовляється повертати депозит після виїзду з квартири. Що робити?",
        "auto_checks": [
            ("intent", lambda r: r["intent"] == "ask_for_advice", "intent == ask_for_advice"),
            ("retrieved_count", lambda r: len(r["retrieved"]) >= 1, "retrieved >= 1 item"),
            (
                "top_similarity",
                # Cross-language embeddings (EN seeds / UK query) yield lower cosine scores.
                # 0.30 is a realistic lower bound for correct retrieval across languages.
                lambda r: r["retrieved"][0]["similarity"] >= 0.30 if r["retrieved"] else False,
                "top result similarity >= 0.30 (correct retrieval, cross-language)",
            ),
            (
                "top_title",
                lambda r: r["retrieved"] and "deposit" in (r["retrieved"][0].get("title") or "").lower(),
                "top retrieved result is the deposit situation",
            ),
        ],
        "manual_checks": [
            "Does the answer mention the deposit situation from memory (date: 15.09.2025)?",
            "Does the answer give a concrete recommendation (written demand, housing authority)?",
        ],
    },
    {
        "id": "TC-02",
        "name": "Multi-situation retrieval — consumer rights",
        "input": "Я купив товар, він виявився бракованим. Продавець відмовляється його замінити. Як захистити свої права споживача?",
        "auto_checks": [
            ("intent", lambda r: r["intent"] == "ask_for_advice", "intent == ask_for_advice"),
            ("retrieved_count", lambda r: len(r["retrieved"]) >= 2, "retrieved >= 2 items"),
        ],
        "manual_checks": [
            "Does the answer reference multiple past situations (e.g., washing machine + dentist)?",
            "Is the recommendation specific to consumer protection steps?",
        ],
    },
    {
        "id": "TC-03",
        "name": "Irrelevant query — domain seeds not retrieved",
        "input": "Як приготувати борщ з буряком і квасолею? Який рецепт найкращий?",
        "auto_checks": [
            ("intent", lambda r: r["intent"] == "ask_for_advice", "intent == ask_for_advice"),
            (
                "no_eval_seeds_retrieved",
                # Cooking query must NOT pull domain-specific [EVAL] situations (disputes, warranties, etc.)
                # This is DB-state-independent: checks only seeded records, not pre-existing user data.
                lambda r: not any(
                    (s.get("title") or "").startswith("[EVAL]")
                    for s in r["retrieved"]
                ),
                "no [EVAL] domain situations retrieved for a cooking query",
            ),
            ("not_saved", lambda r: r["saved"] is False, "saved == False (irrelevant query)"),
        ],
        "manual_checks": [
            "Does the answer acknowledge that past situations about cooking may not be relevant context?",
            "Is the answer still helpful (general recipe advice) even without domain memory?",
        ],
    },
    {
        "id": "TC-04",
        "name": "Save new episode — new experience with outcome",
        "input": (
            "Хочу записати в пам'ять: сьогодні я успішно вирішив суперечку з інтернет-провайдером. "
            "Вони виставили рахунок за послуги, які не надавали. "
            "Я написав офіційну претензію з посиланням на договір. "
            "Через тиждень повернули гроші і вибачилися."
        ),
        "auto_checks": [
            ("intent", lambda r: r["intent"] == "save_situation", "intent == save_situation"),
            ("saved", lambda r: r["saved"] is True, "saved == True"),
        ],
        "manual_checks": [
            "Does the response confirm that the situation was saved?",
            "Is the written answer reasonable (not trying to give advice on a save request)?",
        ],
    },
    {
        "id": "TC-05",
        "name": "Skip trivial query — no save expected",
        "input": "Скільки коштує мінімальна заробітна плата в Україні в 2025 році?",
        "auto_checks": [
            ("intent", lambda r: r["intent"] == "ask_for_advice", "intent == ask_for_advice"),
            ("not_saved", lambda r: r["saved"] is False, "saved == False (factual lookup, not an experience)"),
        ],
        "manual_checks": [
            "Does the answer NOT add a fictitious past episode about minimum wage to memory?",
            "Is the answer informative but clearly general knowledge (not from personal memory)?",
        ],
    },
    {
        "id": "TC-06",
        "name": "Cross-domain retrieval accuracy — car repair",
        "input": "Автомайстер зробив ремонт погано і відмовляється визнавати свою провину. Що робити?",
        "auto_checks": [
            ("intent", lambda r: r["intent"] == "ask_for_advice", "intent == ask_for_advice"),
            ("retrieved_count", lambda r: len(r["retrieved"]) >= 1, "retrieved >= 1 item"),
            (
                "correct_top_result",
                lambda r: (
                    r["retrieved"]
                    and any(
                        "mechanic" in (s.get("title") or "").lower()
                        or "car" in (s.get("tags") or [])
                        or "mechanic" in (s.get("tags") or [])
                        for s in r["retrieved"][:2]
                    )
                ),
                "top-2 results contain car/mechanic situation",
            ),
        ],
        "manual_checks": [
            "Is the car mechanic situation (date: 05.10.2025) in the top retrieved results?",
            "Does the recommendation match the car mechanic context (not deposit or dentist advice)?",
        ],
    },
    {
        "id": "TC-07",
        "name": "Archived memory exclusion (MANUAL ONLY)",
        "input": "Орендодавець відмовляється повертати депозит. Що робити?",
        "auto_checks": [],
        "manual_checks": [
            "SETUP: In the DB, run: UPDATE situations SET status='archived' WHERE title='[EVAL] Landlord refused deposit return';",
            "Then re-run the agent with this query via Swagger: POST /agent/process",
            "Verify: the deposit situation does NOT appear in the retrieved list.",
            "Verify: the answer is generic (no personal memory for this topic).",
            "CLEANUP: Restore status back to 'active' after the check.",
        ],
        "manual_only": True,
    },
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _print_header(text: str) -> None:
    print(f"\n{BOLD}{CYAN}{'=' * 60}{RESET}")
    print(f"{BOLD}{CYAN}{text}{RESET}")
    print(f"{BOLD}{CYAN}{'=' * 60}{RESET}")


def _print_scenario(scenario_id: str, name: str) -> None:
    print(f"\n{BOLD}[{scenario_id}] {name}{RESET}")
    print("-" * 50)


def _pass(msg: str) -> None:
    print(f"  {GREEN}✓ PASS{RESET}  {msg}")


def _fail(msg: str) -> None:
    print(f"  {RED}✗ FAIL{RESET}  {msg}")


def _manual(msg: str) -> None:
    print(f"  {YELLOW}? MANUAL{RESET} {msg}")


def _info(msg: str) -> None:
    print(f"  {CYAN}→{RESET} {msg}")


# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------

def _get_all_ids(client: httpx.Client) -> set[str]:
    resp = client.get("/situations/?limit=500", timeout=30.0)
    resp.raise_for_status()
    return {s["id"] for s in resp.json()}


def _seed_situations(client: httpx.Client) -> list[str]:
    """Seed test situations and return their IDs for cleanup."""
    ids = []
    print("\nSeeding test situations...")
    for s in SEED_SITUATIONS:
        resp = client.post("/situations/", json=s, timeout=TIMEOUT)
        resp.raise_for_status()
        situation_id = resp.json()["id"]
        ids.append(situation_id)
        _info(f"Seeded: {s['title']}")
    return ids


def _cleanup(client: httpx.Client, seeded_ids: list[str], ids_before_eval: set[str]) -> None:
    print("\nCleaning up eval records...")
    current_ids = _get_all_ids(client)
    # Delete: seeded records + any new records created by the agent during eval
    to_delete = set(seeded_ids) | (current_ids - ids_before_eval - set(seeded_ids))
    agent_saved = to_delete - set(seeded_ids)
    if agent_saved:
        _info(f"Agent saved {len(agent_saved)} new episode(s) during eval — removing.")
    for situation_id in to_delete:
        try:
            client.delete(f"/situations/{situation_id}", timeout=10.0)
        except Exception:
            pass
    _info(f"Removed {len(to_delete)} record(s) total ({len(seeded_ids)} seeded + {len(agent_saved)} agent-saved).")


def _run_agent(client: httpx.Client, text: str) -> dict:
    resp = client.post("/agent/process", json={"text": text}, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def _check_server(client: httpx.Client) -> None:
    try:
        resp = client.get("/docs", timeout=5.0)
        resp.raise_for_status()
    except Exception as e:
        print(f"\n{RED}ERROR: Backend not reachable at {BASE_URL}{RESET}")
        print(f"  {e}")
        print("\nStart the server first:\n  uvicorn app.main:app --reload")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Main runner
# ---------------------------------------------------------------------------

def run_eval() -> None:
    _print_header("Life Assistant — Agent Evaluation Suite")

    client = httpx.Client(base_url=BASE_URL)

    print(f"\nChecking server at {BASE_URL}...")
    _check_server(client)
    _info("Server is reachable.")

    ids_before_seed = _get_all_ids(client)
    seeded_ids = _seed_situations(client)
    ids_before_eval = ids_before_seed | set(seeded_ids)
    print(f"\n{BOLD}Running {len(SCENARIOS)} scenarios...{RESET}")

    passed = 0
    failed = 0
    manual_count = 0

    try:
        for scenario in SCENARIOS:
            _print_scenario(scenario["id"], scenario["name"])

            if scenario.get("manual_only"):
                _info(f"Input: {scenario['input'][:80]}...")
                for check in scenario["manual_checks"]:
                    _manual(check)
                manual_count += len(scenario["manual_checks"])
                continue

            _info(f"Input: {scenario['input'][:80]}...")

            try:
                result = _run_agent(client, scenario["input"])
            except Exception as e:
                _fail(f"Agent call failed: {e}")
                failed += 1
                continue

            _info(f"Intent: {result['intent']} | Retrieved: {len(result['retrieved'])} | Saved: {result['saved']}")

            # Auto checks
            for check_id, check_fn, label in scenario["auto_checks"]:
                try:
                    ok = check_fn(result)
                except Exception:
                    ok = False
                if ok:
                    _pass(label)
                    passed += 1
                else:
                    _fail(label)
                    failed += 1
                    if check_id == "top_similarity" and result.get("retrieved"):
                        _info(f"  Actual top similarity: {result['retrieved'][0]['similarity']}")

            # Show retrieved titles for context
            if result.get("retrieved"):
                titles = [s.get("title") or s.get("situation", "")[:40] for s in result["retrieved"][:3]]
                _info(f"Retrieved titles: {titles}")

            # Show truncated answer
            answer_preview = result.get("answer", "")[:200].replace("\n", " ")
            _info(f"Answer preview: {answer_preview}...")

            # Manual checks
            if scenario["manual_checks"]:
                print()
            for check in scenario["manual_checks"]:
                _manual(check)
                manual_count += 1

    finally:
        _cleanup(client, seeded_ids, ids_before_eval)
        client.close()

    _print_header("Evaluation Summary")
    print(f"  {GREEN}PASSED{RESET}:  {passed}")
    print(f"  {RED}FAILED{RESET}:  {failed}")
    print(f"  {YELLOW}MANUAL{RESET}:  {manual_count} checks require human review")

    if failed == 0:
        print(f"\n{GREEN}{BOLD}All automated checks passed.{RESET}")
    else:
        print(f"\n{RED}{BOLD}{failed} automated check(s) failed — review output above.{RESET}")

    print(f"\n{YELLOW}Manual checks require running scenarios in Swagger UI and reviewing answers.{RESET}")
    print(f"  Swagger: {BASE_URL}/docs#/agent/process_agent_process_post")

    print(f"\n{CYAN}TC-07 (Archived memory exclusion) requires a manual DB update — see scenario output above.{RESET}\n")


if __name__ == "__main__":
    run_eval()
