# Gate reports

One file per physical test: `G-<ID>.md`. Gate definitions are in
`docs/design/system_design_spec.md` §11 and in the feature specs. Agents may fill "Procedure" and
do the analysis; the measured values come from the owner.

```
Gate: G-XXX        Date:            Operator:
Config: params hash, git SHA, preset id, hardware serials
Procedure: (as run)
Measured: (numbers, files)
Pass criterion: (from the spec)
Result: PASS | FAIL | INCONCLUSIVE
Follow-up: parameter changes / branch decision
```
