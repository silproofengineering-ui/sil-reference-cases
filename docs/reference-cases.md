# Reference cases

`cases/reference-cases.json` (and `.csv`) hold cases for comparing another tool. The checker only validates the file
structure and prints the table; it does not recompute them, because the full models (diagnostics, repair time,
numerical models) are not part of this repository.

## Fields

| Field | Meaning |
|---|---|
| `id` | unique case id, `REF-...` |
| `title` | short description |
| `architecture` | voting, for example `1oo2`, or `1oo2D` |
| `inputs` | the inputs. Rates end in `_fit` (1 FIT = 1E-9 per hour); times end in `_h` (hours) |
| `expected` | `pfd_avg` or `pfh_per_h`, the SIL band (`sil_band`) and for low demand the whole-number `rrf`; `combined_sil` for the leg-combining cases |
| `tolerance` | relative tolerance for a closed-form tool (0.005 is 0.5 %); `0` means an exact match |
| `tolerance_numerical_model` | where present, the looser tolerance for a numerical or Markov model of the same case |
| `source_reference` | the clause the equation comes from, cited by name only |
| `source_type` | `standard-reference` (a closed-form equation of the standard), `hand-calculation` (worked by hand from stated equations) |

A case whose expected value had been produced by software rather than by an equation or by hand is not published.

## Compare your tool

Save your results in a CSV with the columns `id,value` (and optionally `sil`, `rrf`) and run

```
python check/check.py --compare my-results.csv
```

Use the `value` that matches the case: PFDavg, PFH in per hour, or the combined SIL for the leg-combining cases.
