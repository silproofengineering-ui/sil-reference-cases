# Contributing

The most useful contribution is a result that disagrees with a case. Open an issue with:

1. the tool name and version,
2. the case id (for example `BM-06` or `REF-pfd-1oo2-du1000-dd1000-b0.1`),
3. the inputs you entered,
4. the output you got (PFDavg, SIL band, RRF),
5. the settings you used (model, units, proof test and mission time options).

Most differences come from settings: FIT against per hour, hours against years, beta against beta_D, a repair time,
or a numerical model. Please check these first; the case notes in `docs/` say what each case assumes.

Pull requests that add a case are welcome. A good case states its inputs, the clause it comes from (by name and
number, not by quoting), and a result a reader can reproduce with a calculator. Add a worked page like
`docs/worked/BM-01.md`. Do not paste text or tables from IEC 61508 or IEC 61511. Do not add results that were
produced by running a product's own engine unless they are marked as such and kept out of the published set.

Run `python check/check.py` and `python -m unittest discover -s check` before you open a pull request.
