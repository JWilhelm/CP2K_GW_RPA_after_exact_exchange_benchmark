# GW and RPA with k-points after an SCF with exact exchange

Test calculations for a pull request to [CP2K](https://github.com/cp2k/cp2k). After an SCF with k-points and exact exchange from
`&HF%RI_RS` or from four-centre integrals, `&GW` and `&RI_RS_RPA` stopped with a segmentation fault. After an SCF with `&HF%RI` they did not.

## All test cases

HSE06 starting point (PBE0 with ADMM for the four-centre test), GTH pseudopotentials. Each run with `&HF%RI_RS`: 4 MPI ranks, 2 OpenMP threads (8 cores), AMD EPYC.

| Test | Quantity | Current CP2K master | This pull request | Reference, `&HF%RI` | Difference (meV) | Run time (s) |
|---|---|---|---|---|---:|---:|
| H₂ in a 3 Å cell | G₀W₀ gap (eV) | segmentation fault | 23.657 | 23.654 | 3.0 | 3 |
| H₂ in a 3 Å cell | RPA total energy (Ha) | segmentation fault | -0.936871 | -0.936998 | 3.5 | 1 |
| H₂ in a 3 Å cell, finer RI-RS grid | G₀W₀ gap (eV) | segmentation fault | 23.651 | 23.654 | -3.0 | 3 |
| H₂ in a 3 Å cell, finer RI-RS grid | RPA total energy (Ha) | segmentation fault | -0.937018 | -0.936998 | -0.5 | 1 |
| hBN monolayer | G₀W₀ gap (eV) | segmentation fault | 8.146 | 8.140 | 6.0 | 16 |
| hBN monolayer | RPA total energy (Ha) | segmentation fault | -12.868146 | -12.868316 | 4.6 | 14 |
| Si | G₀W₀ gap (eV) | segmentation fault | 1.761 | not run |  | 28 |
| Si | RPA total energy (Ha) | segmentation fault | -7.854624 | not run |  | 29 |
| diamond | G₀W₀ gap (eV) | segmentation fault | 6.453 | not run |  | 260 |
| diamond | RPA total energy (Ha) | segmentation fault | -11.376976 | not run |  | 272 |
| MgO | G₀W₀ gap (eV) | segmentation fault | 8.502 | not run |  | 85 |
| MgO | RPA total energy (Ha) | segmentation fault | -79.103331 | not run |  | 87 |
| H₂ in a 3 Å cell, PBE0 with ADMM, four-centre integrals | G₀W₀ gap (eV) | segmentation fault | 34.381 | 34.381 | 0.0 | 3 |

- **References:** `&HF%RI` with the same input otherwise. H₂: 2 MPI ranks, 4 OpenMP threads. hBN: 4 MPI ranks, 6 (G₀W₀) or 10 (RPA) OpenMP threads, started from the
  orbitals of an SCF with `&HF%RI_RS` (`hBN_start.inp`).
- **RI metric of the references:** the default metric (H₂) or a Coulomb metric truncated at 1.5 Å (hBN). The overlap metric
  (`RI_METRIC IDENTITY`) is not accurate enough: see the next table.
- **No reference for Si, diamond and MgO:** `&HF%RI` is too expensive for these cells. A first Si run (overlap metric) exceeded the 300 GB of
  memory available, a second one was stopped after 80 s; diamond and MgO were not run. The inputs are included. These tests only
  show that the calculation finishes.
- **H₂, coarse and finer RI-RS grid:** the coarse RI-RS settings for the exchange of the SCF are those of the input with which the crash was found.
- **H₂ RPA with a 2x2x2 mesh** (`H2_RPA_HF_RI.inp`, `H2_RPA_HF_RI_RS.inp`): RPA stops on purpose with "needs >= 4 k-points per direction on even
  meshes", with either method. With `&HF%RI_RS`, the current CP2K master crashes before it reaches this check. The table has the 3x3x3 mesh.

## Exchange energy of the SCF against a supercell without k-points

H₂ in a 3 Å cell, 3x3x3 k-points, exchange energy (25 % exact exchange) in Ha per cell. The exact value is a 3x3x3 supercell at Γ with
four-centre integrals (`outputs/exchange_energy/`):

| Interaction | Supercell, four-centre | `&HF%RI_RS` | Four-centre with k-points | `&HF%RI`, truncated metric 1.5 Å | `&HF%RI`, overlap metric |
|---|---:|---:|---:|---:|---:|
| erfc(ωr)/r, ω = 0.11 bohr⁻¹ | -0.17854 | -0.17803 | | -0.17771 | -0.18636 |
| 1/r truncated at 1.5 Å | -0.20543 | | -0.20543 | -0.20478 | -0.21447 |

## Not fixed: k-points outside the SCF mesh

After an SCF with `&HF%RI_RS`, G₀W₀ band energies can be wrong at k-points that are not in the SCF mesh. The band gap of MgO is at Γ:

| k mesh of the SCF | Γ in the mesh | SCF gap (eV) | G₀W₀ gap (eV) |
|---|---|---:|---:|
| 3x3x3 (`MgO_GW_HF_RI_RS`) | yes | 6.410 | 8.502 |
| 4x4x4 (`MgO_4x4x4_GW_HF_RI_RS`) | no | 0.025 | -33.707 |

## Files

- `inputs/`: all inputs; `REGTEST_BASIS` is the basis set file of the H₂ tests (from the CP2K regtests)
- `outputs/current_master/`, `outputs/this_pull_request/`, `outputs/reference/`: outputs (`run.out`) and error messages (`run.err`)
- `pull_request.patch`: the change of the pull request, on top of the CP2K master of 26 December 2026
- `make_inputs.py`, `make_inputs_monolayer.py`: write the inputs of the crystals and of hBN; `run_tests.sh`: runs the tests; `make_table.py`: prints the
  first table
