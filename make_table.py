"""Table of all test cases (README.md) from the CP2K outputs in outputs/<version>/<test>/run.out."""
import os
import re

HA = 27.211386  # eV


def value(text, label):
    found = re.findall(re.escape(label) + r"\s+(-?\d+\.\d+)", text)
    return float(found[-1]) if found else None


def read(version, test):
    folder = f"outputs/{version}/{test}"
    if not os.path.exists(f"{folder}/run.out"):
        return None
    text = open(f"{folder}/run.out", errors="replace").read()
    crashed = "Segmentation fault" in open(f"{folder}/run.err", errors="replace").read()
    if "PROGRAM ENDED" not in text:
        return "segmentation fault" if crashed else "stops"
    if "GW" in test:
        result = value(text, "G0W0 indirect band gap (eV):")
    else:
        result = value(text, "RI-RS-RPA| Total energy E^DFT-E^xc+E^EXX+E_c^RPA:")
    seconds = float(re.findall(r"^ CP2K +1 +1\.0.* (\d+\.\d+)$", text, re.M)[-1])
    return result, seconds


def cell(r, digits):
    if r is None:
        return "not run"
    return r if isinstance(r, str) else f"{r[0]:.{digits}f}"


print("| Test | Quantity | Current CP2K master | This pull request | Reference, `&HF%RI` | Difference (meV) "
      "| Run time (s) |\n|---|---|---|---|---|---:|---:|")
TESTS = [("H2", "", "H₂ in a 3 Å cell"), ("H2", "_fine", "H₂ in a 3 Å cell, finer RI-RS grid"), ("hBN", "", "hBN monolayer"),
         ("Si", "", "Si"), ("diamond", "", "diamond"), ("MgO", "", "MgO")]
for name, grid, label in TESTS:
    for method in ("GW", "RPA_k3" if name == "H2" else "RPA"):
        test = f"{name}_{method}_HF_RI_RS{grid}"
        before, after, ref = read("current_master", test), read("this_pull_request", test), read("reference", f"{name}_{method}_HF_RI")
        digits, factor = (3, 1000) if method == "GW" else (6, 1000*HA)
        both = isinstance(after, tuple) and isinstance(ref, tuple)
        print(f"| {label} | {'G₀W₀ gap (eV)' if method == 'GW' else 'RPA total energy (Ha)'} | {cell(before, digits)} | {cell(after, digits)} "
              f"| {cell(ref, digits)} | {f'{(after[0] - ref[0])*factor:.1f}' if both else ''} | {f'{after[1]:.0f}' if isinstance(after, tuple) else ''} |")

# exchange from four-centre integrals (with ADMM) instead of &HF%RI_RS
test = "H2_GW_ADMM_HF_four_centre"
before, after, ref = read("current_master", test), read("this_pull_request", test), read("reference", "H2_GW_ADMM_HF_RI")
print(f"| H₂ in a 3 Å cell, PBE0 with ADMM, four-centre integrals | G₀W₀ gap (eV) | {cell(before, 3)} | {cell(after, 3)} | {cell(ref, 3)} "
      f"| {(after[0] - ref[0])*1000:.1f} | {after[1]:.0f} |")
