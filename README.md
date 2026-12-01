# PMSM Design with FEMM and Python

Parametric 2D finite element modeling of a surface-mounted permanent magnet synchronous motor (SPM PMSM) using [FEMM 4.2](https://www.femm.info) and [pyFEMM](https://www.femm.info/wiki/pyFEMM). The whole geometry is drawn, solved and post-processed from Python, so every dimension is a parameter that can be swept.

Two stator topologies are compared:

- **Slotted:** 12 slots / 10 poles, open slots, M-19 steel stator
- **Slotless:** teeth removed, 3 mm air-gap winding, same rotor and yoke thickness

## Machine parameters

| Parameter | Value |
|---|---|
| Slots / poles | 12 / 10 |
| Stator outer radius | 50 mm (slotted), 41 mm (slotless) |
| Stator bore radius | 30 mm |
| Air gap | 1 mm |
| Magnet thickness | 3 mm (NdFeB 40 MGOe) |
| Magnet arc ratio | 0.8 |
| Stack length | 50 mm |
| Core material | M-19 steel |

## Analyses

1. **No-load (open-circuit) field:** flux density map and radial air-gap flux density $B_r(\theta)$
2. **Cogging torque:** rotor rotated over one cogging period, $360^\circ / \mathrm{lcm}(12, 10) = 6^\circ$, torque computed with the weighted Maxwell stress tensor

## Results

| | Slotted | Slotless |
|---|---|---|
| Cogging torque (peak-to-peak) | 0.26 N·m | ~0.002 N·m (numerical noise level) |
| Peak air-gap $B_r$ | ~1.0 T | to be added |

Removing the teeth eliminates the source of cogging torque, but the larger effective air gap reduces the air-gap flux density and therefore the torque per ampere.

Plots are in [`results/`](results/).

## How to run

Requirements: Windows, FEMM 4.2, Python 3.11

```
pip install -r requirements.txt
python pmsm_slotted.py
python pmsm_slotless.py
```

Each script opens FEMM, builds the model, runs the no-load analysis and the cogging torque sweep, and plots the results.

## Next steps

- Three-phase concentrated winding and on-load torque / torque ripple
- Extraction of $\lambda_m$, $L_d$, $L_q$ for drive simulation (PLECS / Simulink)
- Slotted vs slotless torque comparison at equal current
