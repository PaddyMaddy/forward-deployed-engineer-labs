# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## The transitive finding
`data/vulnerable-transitive-sample.json` is the after report with one invented package under `transitivePackages`.

```bash
python tools/cve_gate.py data/vulnerable-transitive-sample.json
```

```
CRITICAL Sample.Transitive.Package 1.0.0 (transitive, eShop.Catalog.Web.csproj, net11.0) https://example.com/sample-advisory
1 vulnerable package(s); gate (fail on high or worse): FAILED
```

## The threshold at moderate

```bash
python tools/cve_gate.py data/vulnerable-before-sample.json --fail-on moderate
```

The gate fails as before, but now log4net (Moderate) would fail it on its own, even after Newtonsoft.Json is fixed.

## The one sentence
The restore audit stops the build on an advisory of any severity because warnings are errors in this project, while the gate reads the full report, applies a threshold that is written down, and leaves a result in the pipeline that a reviewer can see.
