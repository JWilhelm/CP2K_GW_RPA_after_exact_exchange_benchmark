# GW and RPA with k-points after an SCF with exact exchange

Test calculations for a pull request to [CP2K](https://github.com/cp2k/cp2k). After an SCF with k-points and exact exchange from
`&HF%RI_RS` or from four-centre integrals, `&GW` and `&RI_RS_RPA` stopped with a segmentation fault; after an SCF with `&HF%RI` they did not. With only this
crash fixed, G₀W₀ band energies after `&HF%RI_RS` were wrong at k-points outside the SCF mesh. The pull request fixes both.

## All test cases

HSE06 starting point (PBE0 with ADMM for the four-centre test), GTH pseudopotentials. Runs with `&HF%RI_RS`: 4 MPI ranks, 2 OpenMP threads (8 cores), AMD EPYC.

| Test | Quantity | Current CP2K master | This pull request | Reference, `&HF%RI` | Difference (meV)|
|---|---|---|---|---|---:|
| H₂ in a 3 Å cell | G₀W₀ gap (eV) | segmentation fault | 23.657 | 23.654 | 3.0 |
| H₂ in a 3 Å cell | RPA total energy (Ha) | segmentation fault | -0.936871 | -0.936998 | 3.5 |
| H₂ in a 3 Å cell, finer RI-RS grid | G₀W₀ gap (eV) | segmentation fault | 23.651 | 23.654 | -3.0 |
| H₂ in a 3 Å cell, finer RI-RS grid | RPA total energy (Ha) | segmentation fault | -0.937018 | -0.936998 | -0.5 |
| hBN monolayer | G₀W₀ gap (eV) | segmentation fault | 8.146 | 8.140 | 6.0 |
| hBN monolayer | RPA total energy (Ha) | segmentation fault | -12.868160 | -12.868316 | 4.2 |
| Si | G₀W₀ gap (eV) | segmentation fault | 1.757 | not run |  |
| Si | RPA total energy (Ha) | segmentation fault | -7.854601 | not run |  |
| diamond | G₀W₀ gap (eV) | segmentation fault | 6.355 | not run |  |
| diamond | RPA total energy (Ha) | segmentation fault | -11.376987 | not run |  |
| MgO | G₀W₀ gap (eV) | segmentation fault | 8.574 | not run |  |
| MgO | RPA total energy (Ha) | segmentation fault | -79.103366 | not run |  |
| H₂ in a 3 Å cell, PBE0 with ADMM, four-centre integrals | G₀W₀ gap (eV) | segmentation fault | 34.381 | 34.381 | 0.0 |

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

H₂ in a 3 Å cell, 3x3x3 k-points, exchange energy (25 % exact exchange) in Ha per cell. The reference is a 3x3x3 supercell at Γ with
four-centre integrals (`outputs/exchange_energy/`):

| Interaction | Supercell, four-centre | `&HF%RI_RS` | Four-centre with k-points | `&HF%RI`, truncated metric 1.5 Å | `&HF%RI`, overlap metric |
|---|---:|---:|---:|---:|---:|
| erfc(ωr)/r, ω = 0.11 bohr⁻¹ | -0.17854 | -0.17803 | | -0.17771 | -0.18636 |
| 1/r truncated at 1.5 Å | -0.20543 | | -0.20543 | -0.20478 | -0.21447 |

## k-points outside the SCF mesh

With `&HF%RI_RS`, the real-space exchange matrices K(R) give the exchange matrix K(k) = Σ_R e^(ik·R) K(R) only on the k mesh of the SCF. The band gaps
below are at Γ. `outputs/crash_fixed_only/` is CP2K with only the crash fixed.

| Test | Γ in the SCF mesh | SCF gap, only the crash fixed (eV) | G₀W₀ gap, only the crash fixed (eV) | SCF gap, this pull request (eV) | G₀W₀ gap, this pull request (eV) |
|---|---|---:|---:|---:|---:|
| MgO, 4x4x4 | no | 0.025 | -33.662 | 6.288 | 8.375 |
| MgO, 4x4x4 | yes | 6.335 | 8.578 | 6.335 | 8.610 |
| Si, 2x2x2, small basis set | no | 0.010 | -6.745 | 3.501 | 3.175 |
| Si, 2x2x2, small basis set, ADMM | no | 1.954 | 3.215 | 3.598 | 3.193 |
| Si, 4x4x4 | no | 3.288 | 3.469 | 3.315 | 3.468 |
| Si, 4x4x4 | yes | 3.396 | 3.670 | 3.396 | 3.670 |

With the current CP2K master, MgO with the 4x4x4 mesh without Γ stops with a segmentation fault (`outputs/current_master/MgO_4x4x4_GW_HF_RI_RS/`, run on
27 December 2026 on an AMD EPYC 7763; this build also has an unrelated correction of the constraints `G3X3` and `G4X6`, which MgO does not use).
| hBN monolayer, 8x8 | no | 6.074 | 8.039 | 6.074 | 8.039 |
| hBN monolayer, 8x8 | yes | 6.074 | 8.169 | 6.075 | 8.169 |

- **The MgO gaps with the two 4x4x4 meshes** differ by 0.2 eV because the meshes are finite. G₀W₀@PBE, without exact exchange in the SCF, is similar:
  7.484 eV without and 7.697 eV with Γ in the mesh (`outputs/reference/MgO_4x4x4*_GW_PBE`).
- **ADMM, Si:** the auxiliary basis set (cFIT3) differs from the orbital basis set. The eight eigenvalues at Γ before G₀W₀ agree with those that
  `DFT%PRINT%BAND_STRUCTURE` prints in the same run, to all three decimals (`outputs/this_pull_request/Si_2x2x2_ADMM_GW_HF_RI_RS/`: `bandstructure_DFT`, `run.out`).
- **ADMM, H₂ (4x4x4 mesh, two auxiliary functions per atom):** G₀W₀ gap 34.461 eV with `&HF%RI_RS` and with `&HF%RI`. This system did not show the error.
- **All-electron LiH, frozen core, 4x4x4 mesh:** the q → 0 limit of the density response is taken from the k mesh of G₀W₀ after `&HF%RI_RS`: gap 13.714 eV,
  against 13.713 eV with the denser mesh (`outputs/reference/LiH_all_electron_dense_k_mesh_GW_HF_RI_RS`).

Run time of MgO with the 4x4x4 mesh without Γ, three runs each (8 cores of a shared node): 143, 173, 173 s with only the crash fixed; 158, 177, 166 s with
the pull request. Peak memory: 0.52 to 0.53 GB per rank in all six runs.

## Files

- `inputs/`: all inputs; `REGTEST_BASIS` is the basis set file of the H₂ tests (from the CP2K regtests, plus the auxiliary set AUX-2S)
- `outputs/current_master/`, `outputs/crash_fixed_only/`, `outputs/this_pull_request/`, `outputs/reference/`: outputs (`run.out`) and error messages (`run.err`)
- `pull_request.patch`: the change of the pull request, on top of the CP2K master of 26 December 2026
- `make_inputs.py`, `make_inputs_monolayer.py`: write the inputs of the first table; `run_tests.sh`: runs the tests; `make_table.py`: prints the
  tables of the results
