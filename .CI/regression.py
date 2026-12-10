"""Simulate TFS regression cases and compare the selected MAT trajectories."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
SIGNALS = ROOT / "ThermofluidStream/Resources/Reference"
IMAGE = "openmodelica/openmodelica@sha256:ac9a0223e69b8055d444b42f58ccb9680342b56848c68b81385bf83d7c0ba824"
# Initial cross-tool allowances in reference SI units, subject to maintainer review.
ABSOLUTE = {"K": 0.01, "kg/s": 0.0001, "J/kg": 1.0, "Pa": 1.0}
RELATIVE = 1e-4


class Result:
    def __init__(self, path):
        self.mat = loadmat(path, chars_as_strings=False)
        self.index = {"".join(col).strip(" \x00"): i for i, col in enumerate(self.mat["name"].T)}
        self.time = self.mat["data_2"][0].astype(float)
        if (len(self.time) < 2 or not np.isfinite(self.time).all()
                or np.any(np.diff(self.time) < 0) or self.time[-1] <= self.time[0]):
            raise ValueError(f"{path}: invalid simulation interval")

    def signal(self, name):
        column = self.index[name]
        dataset, index = self.mat["dataInfo"][:2, column]
        if dataset not in (1, 2) or not index:
            raise ValueError(f"Unsupported dataInfo entry for {name}")
        values = self.mat[f"data_{dataset}"][abs(index) - 1].astype(float) * np.sign(index)
        if dataset == 1:
            values = np.full(self.time.shape, values[0])
        if not np.isfinite(values).all():
            raise ValueError(f"Non-finite {name}")
        return values

    def unit(self, name):
        desc = "".join(self.mat["description"][:, self.index[name]]).strip(" \x00")
        match = re.search(r"\[([^\]|]*)(?:\|[^\]]*)?\]$", desc)
        return match.group(1).strip() if match else ""


def compare(reference, actual, signals):
    ref, sim = Result(reference), Result(actual)
    endpoints = [0, -1]
    if not np.allclose(ref.time[endpoints], sim.time[endpoints], rtol=1e-7, atol=1e-10):
        raise ValueError(f"Expected interval {ref.time[endpoints]}, got {sim.time[endpoints]}")
    # np.interp selects the right limit at duplicate timestamps. Compare the
    # left limit too when both simulators recorded the event at the same time.
    before = np.flatnonzero(np.diff(ref.time) == 0)
    left = np.searchsorted(sim.time, ref.time[before], side="left").clip(max=len(sim.time)-1)
    exact = sim.time[left] == ref.time[before]
    errors = []
    for name in signals:
        expected = ref.signal(name)
        values = sim.signal(name)
        observed = np.interp(ref.time, sim.time, values)
        observed[before[exact]] = values[left[exact]]
        limit = ABSOLUTE.get(ref.unit(name), 1e-8) + RELATIVE * np.abs(expected)
        ratio = np.abs(observed - expected) / limit
        i = np.argmax(ratio)
        if ratio[i] > 1:
            errors.append(f"{name} at {ref.time[i]:g} s: expected {expected[i]:.9g}, "
                          f"got {observed[i]:.9g}, tolerance {limit[i]:.4g}")
    if errors:
        raise ValueError("\n".join(errors))


def read_signals(path):
    entries = path.read_text().split()
    if len(entries) < 2 or entries[0] != "time":
        raise ValueError(f"{path}: expected time followed by comparison signals")
    return entries[1:]


def simulate(model, msl, output):
    if not re.fullmatch(r"ThermofluidStream(?:\.[A-Za-z_]\w*)+", model):
        raise ValueError(f"Invalid model name: {model}")
    script = (ROOT / ".CI/load_regression_libraries.mos").read_text()
    script += f'\nsimulate({model});\nprint(getErrorString());\n'
    (output / "run.mos").write_text(script)
    log = output / "omc.log"
    with log.open("w") as stream:
        process = subprocess.run([
            "docker", "run", "--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}",
            "-e", "HOME=/results", "-v", f"{ROOT}:/repo:ro", "-v", f"{msl}:/msl:ro",
            "-v", f"{output}:/results", "-w", "/results", IMAGE,
            "timeout", "-k", "15s", "8m", "omc", "run.mos"
        ], stdout=stream, stderr=subprocess.STDOUT)
    result = output / f"{model}_res.mat"
    if process.returncode or not result.exists() or "The simulation finished successfully." not in log.read_text():
        raise ValueError(f"Simulation failed (exit {process.returncode}):\n{log.read_text()[-4000:]}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("references", type=Path, help="External ReferenceData directory")
    parser.add_argument("msl", type=Path, help="Modelica Standard Library source directory")
    parser.add_argument("--model", help="Run a single configured model")
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--inventory", action="store_true")
    parser.add_argument("--report", type=Path, default=Path("regression-report.json"))
    args = parser.parse_args()
    refs = {p.name.removesuffix("_ref.mat"): p for p in args.references.glob("*_ref.mat")}
    lists = {".".join(p.parent.relative_to(SIGNALS).parts): p for p in SIGNALS.rglob("comparisonSignals.txt")}
    if not refs or not lists or not 0 <= args.shard < args.shards:
        parser.error("Empty inventory or invalid shard")
    missing = sorted(refs.keys() - lists.keys())
    cases = sorted(lists)[args.shard::args.shards]
    if args.model:
        if args.model not in lists:
            parser.error(f"No signal list for {args.model}")
        cases = [args.model]
    report = {"reference_only": missing, "missing_reference": sorted(lists.keys() - refs.keys()),
              "configured": len(lists), "results": {}}
    print(f"{len(refs)} references, {len(lists)} configured, {len(missing)} without signal selection", flush=True)
    if args.inventory:
        unavailable = {}
        for model in sorted(lists.keys() & refs.keys()):
            reference = Result(refs[model])
            absent = sorted(set(read_signals(lists[model])) - reference.index.keys())
            if absent:
                unavailable[model] = absent
        report["absent_reference_signals"] = unavailable
        for model, signals in unavailable.items():
            print(f"{model}: missing {len(signals)} reference signals")
    else:
        if not cases:
            parser.error("No models selected")
        for model in cases:
            try:
                signals = read_signals(lists[model])
                reference = refs[model]
                with tempfile.TemporaryDirectory() as work:
                    actual = simulate(model, args.msl.resolve(), Path(work))
                    compare(reference, actual, signals)
                outcome = "passed"
            except (OSError, ValueError, IndexError, KeyError) as error:
                outcome = f"failed: {error}"
            print(f"{model}: {outcome}", flush=True)
            report["results"][model] = outcome
            args.report.write_text(json.dumps(report, indent=2))
    args.report.write_text(json.dumps(report, indent=2))
    return bool(report["missing_reference"] or any(v != "passed" for v in report["results"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
