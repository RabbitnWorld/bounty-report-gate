# bounty-report-gate

**A pre-submission readiness gate for bug bounty report drafts.**

Most rejected bug bounty reports fail for the same reason: they describe a
*finding* — "something looks odd here" — without proving a *vulnerability*.
Triagers ask three questions of every report:

1. **Can it be exploited?** In the real system, not in theory.
2. **Does it matter?** For real users and real money, measured — not claimed.
3. **Is it new?** Not already known, disclosed, audited, or fixed.

`bounty-report-gate` scores a Markdown report draft against those questions
plus basic evidence hygiene, and tells you — before a triager does — whether
the draft is ready to submit.

## Why this exists

Programs are drowning in unverified, AI-generated submissions. Alpen Labs
reported that 92% of AI-generated reports they received in September 2026
were false positives, and that finding one valid signal cost about an hour
of expert triage time. GitHub's security team publicly raised its quality
bar for the same reason. Every weak report a researcher sends costs the
program time and costs the researcher reputation.

This tool is the cheap half of the fix: a five-minute self-check that keeps
unproven drafts out of the queue.

## Install

No dependencies. Python 3.10+ standard library only.

```bash
git clone https://github.com/RabbitnWorld/bounty-report-gate
cd bounty-report-gate
```

## Usage

```bash
python3 report_gate.py path/to/your-report.md
```

Exit code `0` means READY, `1` means NOT READY, `2` is a usage/IO error —
so it drops straight into a CI job or a pre-submit hook.

## Example

A complete draft (see [`examples/ready-report.md`](examples/ready-report.md)):

```text
Report gate: 5/5 checks passed

[PASS] Exploitability - Can it be exploited? Show a runnable proof, not a pattern.
[PASS] Impact - Does it matter? State measured impact on real users / funds.
[PASS] Novelty - Is it new? State the distance from known issues and prior reports.
[PASS] Scope - Is the affected component named and in the program's scope?
[PASS] Evidence - Is there concrete evidence a triager can verify in minutes?

VERDICT: READY
```

A theoretical draft (see [`examples/weak-report.md`](examples/weak-report.md))
scores 0/5 and is told exactly which questions it failed to answer.

## The five checks

| Check | What it looks for |
| --- | --- |
| Exploitability | A reproduction section **and** a runnable code/PoC block |
| Impact | An impact section with quantified amounts and measured-outcome language |
| Novelty | An explicit duplicate-distance / known-issue statement |
| Scope | The affected component named and tied to the program's scope |
| Evidence | At least two verifiable artefacts (hashes, raw requests, block heights, images) |

The gate is deliberately conservative: it is a floor, not a verdict on the
underlying bug. Passing means your draft *answers the questions*; the proof
itself still has to be real.

## Development

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
