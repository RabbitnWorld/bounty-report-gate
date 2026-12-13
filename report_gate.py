#!/usr/bin/env python3
"""bounty-report-gate: check a bug bounty report draft before you submit it.

Most AI-assisted and rushed reports fail triage for the same reasons: they
describe a *finding* ("something looks odd") without proving a *vulnerability*
(it is exploitable, it matters for real users and real money, and it is new).
This tool scores a Markdown report draft against a fixed readiness gate built
from those three questions plus basic evidence hygiene:

  1. Exploitability  - is there a runnable proof of concept / reproduction?
  2. Impact          - is the impact stated and *measured* (numbers, amounts)?
  3. Novelty         - does the report state its distance from known issues,
                       prior disclosures, audits, or duplicate candidates?
  4. Scope           - does the report name the in-scope component it hits?
  5. Evidence        - are there concrete artefacts (requests, outputs, hashes,
                       screenshots referenced, transaction ids)?

Usage:
    python3 report_gate.py REPORT.md [--strict]

Exit code 0 = READY, 1 = NOT READY (or any missing check under --strict),
2 = usage / IO error. Standard library only.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field


@dataclass
class Check:
    name: str
    question: str
    passed: bool
    detail: str


@dataclass
class Report:
    checks: list[Check] = field(default_factory=list)

    @property
    def score(self) -> int:
        return sum(1 for c in self.checks if c.passed)

    @property
    def ready(self) -> bool:
        return all(c.passed for c in self.checks)


def _has_heading(text: str, *words: str) -> bool:
    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            low = line.lower()
            if any(w in low for w in words):
                return True
    return False


def _contains(text: str, *patterns: str) -> bool:
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)


def check_exploitability(text: str) -> Check:
    has_code = "```" in text
    has_steps = _has_heading(text, "reproduc", "proof of concept", "poc", "steps") or \
        _contains(text, r"step\s*1", r"how to reproduce", r"proof of concept")
    passed = has_code and has_steps
    detail = (f"code block: {'yes' if has_code else 'no'}; "
              f"reproduction section: {'yes' if has_steps else 'no'}")
    return Check("Exploitability",
                 "Can it be exploited? Show a runnable proof, not a pattern.",
                 passed, detail)


def check_impact(text: str) -> Check:
    has_section = _has_heading(text, "impact") or _contains(text, r"\bimpact\b")
    amounts = re.findall(r"(\$|usd|eth|btc|sol)\s?[\d][\d.,]*|[\d][\d.,]*\s?(usd|eth|btc|sol|tokens?|%)",
                         text, re.IGNORECASE)
    measured_words = _contains(text, r"measured", r"observed", r"result(s)? (in|was|show)",
                               r"at risk", r"drained", r"stolen", r"locked")
    passed = bool(has_section and amounts and measured_words)
    detail = (f"impact section: {'yes' if has_section else 'no'}; "
              f"quantified amounts: {len(amounts)}; "
              f"measured-outcome language: {'yes' if measured_words else 'no'}")
    return Check("Impact",
                 "Does it matter? State measured impact on real users / funds.",
                 passed, detail)


def check_novelty(text: str) -> Check:
    passed = _contains(text, r"not a duplicate", r"duplicate (check|search|distance)",
                       r"known issue", r"previously (disclosed|reported|known)",
                       r"audit(ed)? (by|report|finding)", r"distance from",
                       r"first (report|disclosure)")
    return Check("Novelty",
                 "Is it new? State the distance from known issues and prior reports.",
                 passed, "novelty / duplicate-distance statement found" if passed
                 else "no duplicate-distance or known-issue statement found")


def check_scope(text: str) -> Check:
    passed = _contains(text, r"in[- ]scope", r"\bscope\b.{0,80}(contract|component|endpoint|module|program)",
                       r"affected (component|contract|endpoint|module)")
    return Check("Scope",
                 "Is the affected component named and in the program's scope?",
                 passed, "scope / affected-component statement found" if passed
                 else "no explicit scope or affected-component statement found")


def check_evidence(text: str) -> Check:
    artefacts = 0
    artefacts += len(re.findall(r"0x[0-9a-fA-F]{16,}", text))            # hashes / tx ids
    artefacts += len(re.findall(r"(GET|POST|PUT|DELETE)\s+/", text))     # raw requests
    artefacts += len(re.findall(r"!\[", text))                           # embedded images
    artefacts += len(re.findall(r"\b(block|height|slot)\s*#?\s*\d{4,}", text, re.IGNORECASE))
    passed = artefacts >= 2
    return Check("Evidence",
                 "Is there concrete evidence a triager can verify in minutes?",
                 passed, f"verifiable artefacts found: {artefacts} (need >= 2)")


CHECKS = (check_exploitability, check_impact, check_novelty, check_scope, check_evidence)


def evaluate(text: str) -> Report:
    return Report(checks=[fn(text) for fn in CHECKS])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", help="Path to the Markdown report draft")
    parser.add_argument("--strict", action="store_true",
                        help="Fail unless every check passes (same as default verdict; "
                             "kept for CI symmetry)")
    args = parser.parse_args(argv)

    try:
        with open(args.report, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"error: cannot read {args.report}: {exc}", file=sys.stderr)
        return 2

    result = evaluate(text)
    print(f"Report gate: {result.score}/{len(result.checks)} checks passed\n")
    for c in result.checks:
        mark = "PASS" if c.passed else "FAIL"
        print(f"[{mark}] {c.name} - {c.question}")
        print(f"       {c.detail}")
    print()
    if result.ready:
        print("VERDICT: READY - the draft answers the three triage questions with evidence.")
        return 0
    print("VERDICT: NOT READY - a finding is not a vulnerability until it is "
          "exploitable, measured, and new.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
