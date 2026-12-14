#!/usr/bin/env python3
"""Quorum simulator (modelled on pinned postfiatd parameters).

Model: quorum = ceil(0.8 * effective UNL size) unless minimumQuorum
override; negative-UNL validators excluded from effective set;
conflicting validations for two ledger hashes split the vote.
Labelled modelled behaviour, not upstream execution.
"""
import hashlib
import json
import math


def quorum(effective_unl, minimum=None):
    if minimum:
        return minimum
    return math.ceil(0.8 * effective_unl)


def run(name, unl, negative, votes, minimum=None):
    effective = unl - negative
    q = quorum(effective, minimum)
    # votes: dict ledger_hash -> trusted validations
    winner = max(votes, key=votes.get) if votes else None
    if winner and votes[winner] >= q:
        state = f"validated:{winner}"
    elif len(votes) > 1:
        state = "stall:conflicting-validations"
    else:
        state = "stall:below-quorum"
    digest = hashlib.sha256(json.dumps(
        {"case": name, "q": q, "votes": votes},
        sort_keys=True).encode()).hexdigest()
    print(f"case={name} unl={unl} negative_unl={negative} "
          f"effective={effective} quorum={q} votes={votes} "
          f"final_state={state} case_sha256={digest}")
    return state


if __name__ == "__main__":
    results = {
        "full-quorum": run("full-quorum", 35, 0, {"ledgerA": 30}),
        "below-quorum-stall": run("below-quorum-stall", 35, 0,
                                  {"ledgerA": 20}),
        "negative-unl-exclusion": run("negative-unl-exclusion", 35, 5,
                                      {"ledgerA": 24}),
        "conflicting-validations": run("conflicting-validations", 35, 0,
                                       {"ledgerA": 18, "ledgerB": 17}),
        "minimum-quorum-override": run("minimum-quorum-override", 35, 0,
                                       {"ledgerA": 3}, minimum=3),
    }
    expected = {
        "full-quorum": "validated:ledgerA",
        "below-quorum-stall": "stall:below-quorum",
        "negative-unl-exclusion": "validated:ledgerA",
        "conflicting-validations": "stall:conflicting-validations",
        "minimum-quorum-override": "validated:ledgerA",
    }
    ok = results == expected
    for k in sorted(results):
        print(f"result case={k} final={results[k]} expected={expected[k]}")
    print(f"simulator={'PASS' if ok else 'FAIL'}")
    raise SystemExit(0 if ok else 1)
