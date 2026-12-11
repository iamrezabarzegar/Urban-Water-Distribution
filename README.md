# Urban Water Distribution

The two-phase project of the Water Conveyance Systems course. In Phase 1 I modeled a looped benchmark network in WaterGEMS and wrote a Python solver for the same network. In Phase 2 I designed a gravity distribution network for the Yousefabad neighborhood of Tehran and ran a 24-hour simulation of it in WaterGEMS.

The workflow is complete, and the review I made for the report found where its numbers go wrong: the saved Phase 1 WaterGEMS model has its second pump connected in reverse, and the Phase 2 model imported the junction elevations as feet. Both are described below, so the files can be used as a starting point rather than as a finished design.

## Phase 1: a looped network with two pumps

The brief gave a network of seven junctions and fourteen pipes with two pumped sources, an elevated tank and a pressure-reducing valve, and a total demand of 210 L/s.

![The Phase 1 network with its junctions, pipes, pumps, tank and valve as given in the brief](docs/images/phase-1-network.png)

[`phase-1/hydraulic_solver.py`](phase-1/hydraulic_solver.py) writes the energy equation for every pipe with Hazen-Williams losses,

$$h_f = \frac{10.67 L}{C^{1.852} D^{4.8704}} Q^{1.852}$$

with $L$ and $D$ in meters and $Q$ in m³/s, describes one pump by a power-law curve and the other by a PCHIP interpolation of its curve, applies a rule for the valve, and solves the resulting nonlinear system with SciPy's least squares.

| Junction | Elevation (m) | Demand (L/s) | Solver head (m) | EPANET 2.2 head (m) | Saved WaterGEMS head (m) |
|:--|--:|--:|--:|--:|--:|
| J-1 | 60 | 20 | 62.06 | 61.90 | 5.80 |
| J-2 | 62 | 30 | 61.18 | 61.01 | 1.16 |
| J-3 | 65 | 0 | 60.37 | 60.21 | 2.86 |
| J-4 | 63 | 40 | 57.41 | 57.25 | −0.10 |
| J-5 | 45 | 40 | 41.08 | 40.90 | −17.54 |
| J-6 | 40 | 50 | −1.85 | −2.06 | −60.18 |
| J-7 | 42 | 30 | −7.71 | −7.93 | −66.05 |

An independent EPANET 2.2 model of the network as specified agrees with the solver within 0.21 m at all seven junctions. The saved WaterGEMS model does not: its second pump is connected in reverse, and its heads lie 56 to 60 m lower. Even the solver gives negative pressure at six of the seven junctions, down to −49.7 m at J-7: the network as specified cannot deliver its 210 L/s.

![Junction heads from the Python solver, EPANET 2.2 and the saved WaterGEMS model](docs/images/phase-1-junction-heads.png)

## Phase 2: the Yousefabad network

| Item | Value |
|:--|:--|
| Network | 341 junctions, 598 pipes, 88.65 km of assigned pipe length, fed by gravity from a reservoir |
| Population | 70,000 today, about 94,300 after a design life of 25 years |
| Demand | 240 L per person per day; 262 L/s on average, 393 L/s on the maximum day |
| Simulation | 24-hour extended period simulation with one daily demand pattern for all junctions |

The junction elevations were fetched for every point of the layout with [`phase-2/elevations/get_elevations.py`](phase-2/elevations/get_elevations.py), which queries the free Open-Elevation API in batches and falls back to OpenTopoData, and can be viewed in 3D with `elevation_3d_viewer.html`. In the saved model they were imported as feet, which compresses the 171 m relief of the terrain to 52 m. At the evening peak, 141 of the 341 junctions fall below 20 m of pressure head.

![Pressure head at the 341 junctions of the final model at 00:00 and at 18:00](docs/images/phase-2-pressure-map.png)

![Pressure head over 24 hours at one junction and the lowest junction pressure of the network](docs/images/phase-2-pressure-24h.png)

## Running it

The Phase 1 solver needs Python with NumPy and SciPy:

```bash
pip install -r requirements.txt
python phase-1/hydraulic_solver.py
```

It prints the heads and pipe flows of the table above. I ran it on 11 December 2026 with Python 3.11 and got the same values. The title it prints still claims a match with WaterGEMS; the comparison above shows why that does not hold for the saved model.

The WaterGEMS models open in Bentley WaterGEMS: Phase 1 in V8i (`.wtg` with its `.mdb` database), Phase 2 with both the `.mdb` and the newer `.wtg.sqlite` database. Keep the files of each model together and under their original names. To fetch elevations again:

```bash
python phase-2/elevations/get_elevations.py phase-2/elevations/input_coords.txt output_elevations.csv
```

## Repository layout

| Path | Contents |
|:--|:--|
| `phase-1/hydraulic_solver.py` | Python solver for the benchmark network |
| `phase-1/watergems/` | WaterGEMS V8i model of Phase 1 |
| `phase-1/phase-1-report.pdf` | The Phase 1 report as submitted |
| `phase-2/watergems/` | WaterGEMS model of the Yousefabad network |
| `phase-2/tables/` | Junction and pipe tables exported from the model |
| `phase-2/cad-design.dxf` | Network layout drawing |
| `phase-2/24-hour-graph.pdf` | Pressure over 24 hours at one junction, exported from WaterGEMS |
| `phase-2/elevations/` | Elevation lookup script, coordinates, results and the 3D viewer |
| `phase-2/phase-2-report-fa.docx` | The Phase 2 report as submitted (in Persian) |
| `docs/` | Project report (PDF and Word) and the figures used here |

The two course briefs are not included.

## Report

[docs/Urban Water Distribution - Project Report.pdf](docs/Urban%20Water%20Distribution%20-%20Project%20Report.pdf) ([Word version](docs/Urban%20Water%20Distribution%20-%20Project%20Report.docx)) covers both phases in detail: the governing equations, the solver, the comparison with EPANET and WaterGEMS, the demand and terrain data of Yousefabad, the 24-hour simulation and what remains to make the network a design.

Course project for Water Conveyance Systems (instructor: Dr. Mohamad Ali Bijarchi), Sharif University of Technology, June to July 2026.

## License

MIT License. See [LICENSE](LICENSE).

---

Reza Barzegar, B.Sc. student in Mechanical Engineering, Sharif University of Technology · [github.com/iamrezabarzegar](https://github.com/iamrezabarzegar)
