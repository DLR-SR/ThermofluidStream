# Simulation regression

Pull requests to main and merge groups run eight groups of models against the pinned external reference release. The final required check is named **Simulation regression**. Enable it in the main branch rules after reviewing the first complete run and resolving failures.

The model name comes from the directory of each `comparisonSignals.txt` under `ThermofluidStream/Resources/Reference`. The first entry must be `time`, followed by one MAT variable name per line. Each selected model requires a matching `<qualified model name>_ref.mat` in the external repository. To enable an additional reference model, add its signal list here. To add a new reference file, publish reviewed data in the external repository and update the reference commit in the workflow.

Each model uses its Modelica experiment settings. The checker verifies the time span, reads signed aliases and constants, and samples the simulation on the reference time grid. It compares both sides of duplicate timestamps when the event times coincide. Timing differences around discontinuities may need model-specific review. Initial tolerances are 0.01% of the reference value plus the absolute allowances in `regression.py`; other units use an absolute floor of 1e-8. Review these limits against physical requirements.

Download the eight `regression-group-*` artifacts for the per-model results. Models under `reference_only` have reference files but no signal selection and are outside the passing set. A missing reference for a configured model fails the check. Missing or renamed variables require reviewing both the signal list and the release data.

For local runs, use Docker and Python with SciPy 1.15.3. Check out the external reference and Modelica Standard Library revisions pinned in the workflow, then run from the TFS checkout:

```sh
python3 .CI/regression.py /path/to/ReferenceData /path/to/ModelicaStandardLibrary --inventory
python3 .CI/regression.py /path/to/ReferenceData /path/to/ModelicaStandardLibrary --model ThermofluidStream.Examples.SimpleStream
python3 .CI/regression.py /path/to/ReferenceData /path/to/ModelicaStandardLibrary
```

By default the JSON report is written to the current directory. Use `--report` to choose another path.
