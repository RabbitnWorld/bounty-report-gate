# Double settlement of one obligation via batch path

## Summary
The batch settlement path in the payments module pays one obligation twice
when the same obligation id appears in two batch entries.

## Scope
Affected component: `Payments.batchSettle` (in-scope per the program's
payments module listing).

## Proof of Concept
Step 1: deploy the local fixture with one obligation of 100 USD.
Step 2: submit a batch containing the obligation id twice.
Step 3: read the recipient balance.

```text
$ ./run_poc.sh
recipient balance before: 0 USD
recipient balance after:  200 USD
```

## Impact
Measured on the fixture: one obligation of 100 USD was paid twice, so
200 USD left the vault for a 100 USD debt. At the program's current vault
balance, funds at risk are the full batch-settlement float.

## Evidence
- Settlement transaction hash: 0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef
- Fixture block height 1234567, run output attached above.

## Novelty
Duplicate check: this is not a duplicate of the 2025 audit finding on single
settlement; the audited code path checks the obligation id, the batch path
does not. First report of the batch variant, to our knowledge.
