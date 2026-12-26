"""Writes the inputs: GW and RPA with k-points after an SCF with exact exchange, &HF%RI_RS against &HF%RI."""
import os
os.makedirs("inputs", exist_ok=True)
CRYSTALS = {
 "Si": (2.7225, [("Si", 0.0), ("Si", 1.36125)], {"Si": 4}),
 "MgO": (2.104, [("Mg", 0.0), ("O", 2.104)], {"Mg": 10, "O": 6}),
 "diamond": (1.7835, [("C", 0.0), ("C", 0.89175)], {"C": 4}),
}
PBE = "      &XC_FUNCTIONAL PBE\n      &END XC_FUNCTIONAL\n"
HSE06 = """      &XC_FUNCTIONAL
        &PBE
          SCALE_C 1.0
          SCALE_X 0.0
        &END PBE
        &XWPBE
          OMEGA 0.11
          SCALE_X -0.25
          SCALE_X0 1.0
        &END XWPBE
      &END XC_FUNCTIONAL
"""
def hf(kind, omega, rs):
    if kind == "RI":
        s = "        &RI\n          EPS_FILTER 1.0E-10\n          EPS_PGF_ORB 1.0E-6\n          RI_METRIC TRUNCATED\n          CUTOFF_RADIUS 1.5\n        &END RI\n"
    else:
        s = rs
    return f"""      &HF
        FRACTION 0.25
        &INTERACTION_POTENTIAL
          OMEGA {omega}
          POTENTIAL_TYPE SHORTRANGE
        &END INTERACTION_POTENTIAL
{s}      &END HF
"""
RS_FINE = """        &RI_RS
          EPS_FILTER 1.0E-10
          &AUTO_RI
            RI_AO_RATIO 3
          &END AUTO_RI
          &GRID_OPTIMIZATION
            RS_AO_RATIO 8
          &END GRID_OPTIMIZATION
        &END RI_RS
"""
GW = """  &PROPERTIES
    &BANDSTRUCTURE
      &BANDSTRUCTURE_PATH
        SPECIAL_POINT GAMMA 0.0 0.0 0.0
      &END BANDSTRUCTURE_PATH
      &GW
        &RI_RS
          &AUTO_RI
          &END AUTO_RI
          &GRID_OPTIMIZATION
          &END GRID_OPTIMIZATION
        &END RI_RS
      &END GW
    &END BANDSTRUCTURE
  &END PROPERTIES
"""
RPA = """      &WF_CORRELATION
        &RI_RS_RPA
          &RI_RS
            &AUTO_RI
            &END AUTO_RI
            &GRID_OPTIMIZATION
            &END GRID_OPTIMIZATION
          &END RI_RS
        &END RI_RS_RPA
      &END WF_CORRELATION
"""
for name, (h, atoms, q) in CRYSTALS.items():
    for method in ("GW", "RPA"):
        for kind in ("RI", "RI_RS"):
            coord = "".join(f"      {e} {x} {x} {x}\n" for e, x in atoms)
            kinds = "".join(f"    &KIND {e}\n      BASIS_SET DZVP-MOLOPT-SR-GTH-q{n}\n      POTENTIAL GTH-PBE-q{n}\n    &END KIND\n" for e, n in q.items())
            t = f"""&GLOBAL
  PRINT_LEVEL MEDIUM
  PROJECT run
  RUN_TYPE ENERGY
&END GLOBAL

&FORCE_EVAL
  METHOD Quickstep
  &DFT
    AUTO_BASIS RI_HFX SMALL
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    POTENTIAL_FILE_NAME GTH_SOC_POTENTIALS
    SORT_BASIS EXP
    &KPOINTS
      PARALLEL_GROUP_SIZE -1
      SCHEME MONKHORST-PACK 3 3 3
      SYMMETRY F
    &END KPOINTS
    &MGRID
      CUTOFF 500
      REL_CUTOFF 60
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-12
      EPS_PGF_ORB 1.0E-6
      METHOD GPW
    &END QS
    &SCF
      ADDED_MOS -1
      EPS_SCF 1.0E-7
      MAX_SCF 100
      SCF_GUESS ATOMIC
      &MIXING
        ALPHA 0.2
        BETA 0.5
        METHOD BROYDEN_MIXING
        NBROYDEN 8
      &END MIXING
      &PRINT
        &RESTART OFF
        &END RESTART
      &END PRINT
    &END SCF
    &XC
{RPA if method == "RPA" else ""}{hf(kind, 0.11, RS_FINE)}{HSE06}    &END XC
  &END DFT
{GW if method == "GW" else ""}  &SUBSYS
    &CELL
      A 0.0 {h} {h}
      B {h} 0.0 {h}
      C {h} {h} 0.0
      PERIODIC XYZ
    &END CELL
    &COORD
{coord}    &END COORD
{kinds}  &END SUBSYS
&END FORCE_EVAL
"""
            open(f"inputs/{name}_{method}_HF_{kind}.inp", "w").write(t)
