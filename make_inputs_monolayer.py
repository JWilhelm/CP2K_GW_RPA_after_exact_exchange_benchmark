"""Monolayer hBN (periodic in x and y, with vacuum in a cell periodic in x, y and z), 9x9 k-points with Γ and K on the mesh, from the inputs of Si."""
for method in ("GW", "RPA"):
    for kind in ("RI", "RI_RS"):
        t = open(f"inputs/Si_{method}_HF_{kind}.inp").read()
        def r(a, b):
            global t
            assert t.count(a) == 1, a
            t = t.replace(a, b)
        r("MONKHORST-PACK 3 3 3", "MONKHORST-PACK 9 9 1")
        r("    &QS\n", "    &POISSON\n      PERIODIC XYZ\n      POISSON_SOLVER PERIODIC\n    &END POISSON\n    &QS\n")
        if method == "GW":
            r("        SPECIAL_POINT GAMMA 0.0 0.0 0.0\n", "        NPOINTS 1\n        SPECIAL_POINT GAMMA 0.0 0.0 0.0\n        SPECIAL_POINT K 0.3333333333333333 0.3333333333333333 0.0\n")
        a, b = t.index("    &CELL\n"), t.index("  &END SUBSYS\n")
        t = t[:a] + """    &CELL
      A 2.504 0.0 0.0
      B -1.252 2.16852761 0.0
      C 0.0 0.0 15.0
      PERIODIC XYZ
    &END CELL
    &COORD
      B 0.0 1.44568507 7.5
      N 1.252 0.72284254 7.5
    &END COORD
    &KIND B
      BASIS_SET DZVP-MOLOPT-SR-GTH-q3
      POTENTIAL GTH-PBE-q3
    &END KIND
    &KIND N
      BASIS_SET DZVP-MOLOPT-SR-GTH-q5
      POTENTIAL GTH-PBE-q5
    &END KIND
""" + t[b:]
        open(f"inputs/hBN_{method}_HF_{kind}.inp", "w").write(t)
# the runs with &HF%RI (minutes per SCF step) start from the converged orbitals of an SCF with &HF%RI_RS
t = open("inputs/hBN_GW_HF_RI_RS.inp").read()
i, j = t.index("  &PROPERTIES\n"), t.index("  &END PROPERTIES\n") + len("  &END PROPERTIES\n")
restart_off = "        &RESTART OFF\n        &END RESTART\n"
assert restart_off in t
open("inputs/hBN_start.inp", "w").write((t[:i] + t[j:]).replace(restart_off, "        &RESTART ON\n        &END RESTART\n").replace("PROJECT run", "PROJECT start"))
for method in ("GW", "RPA"):
    name = f"inputs/hBN_{method}_HF_RI.inp"
    t = open(name).read().replace("SCF_GUESS ATOMIC", "SCF_GUESS RESTART").replace("  &DFT\n", "  &DFT\n    WFN_RESTART_FILE_NAME ../hBN_start/start-RESTART.kp\n", 1)
    open(name, "w").write(t)
