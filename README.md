# VLSI Circuit Timing Prediction with Machine Learning

This repository builds a simple data pipeline to predict VLSI circuit timing using graph-based representations of gate-level netlists. It uses OpenLane to generate timing reports for ISCAS85 circuits, then converts netlists into graphs and exports a training-ready dataset.

## What this repo contains

- A minimal pipeline to:
  1. Run OpenLane for a set of benchmark circuits.
  2. Collect timing metrics.
  3. Convert netlists to directed graphs.
  4. Export a compact dataset for ML training.

- A small set of scripts in `vlsi_gnn_project/scripts` that automate each step.

## Project structure

```
./
├─ OpenLane/                         # OpenLane framework (optional if already installed elsewhere)
├─ vlsi_gnn_project/
│  ├─ circuits/
│  │  ├─ iscas85/
│  │  └─ verilog_benchmark_circuits/
│  ├─ data/
│  │  ├─ graphs/                    # Generated graph JSON files
│  │  ├─ kaggle_data/               # Generated ML-ready dataset
│  │  └─ timing_labels.csv          # Generated timing labels
│  └─ scripts/
│     ├─ setup_design.sh            # Create OpenLane design config for a circuit
│     ├─ run_all.sh                 # Run OpenLane flows for all circuits
│     ├─ collect_data.py            # Extract timing metrics from OpenLane reports
│     ├─ netlist_to_graph.py        # Build graph JSONs from gate-level netlists
│     └─ export_for_kaggle.py        # Export ML-ready dataset (pickle)
└─ requirements.txt
```

## Prerequisites

- Linux with Docker installed
- Python 3.10+ with `pip`
- OpenLane (either the `OpenLane/` folder in this repo or an external installation)

## OpenLane overview

OpenLane is a full RTL-to-GDSII flow that wraps tools like OpenROAD, Yosys, Magic, and KLayout. The included OpenLane snapshot is in maintenance mode and is mainly used here to reproduce legacy flows. For new flows, the OpenLane project recommends LibreLane instead, but this pipeline stays with OpenLane for compatibility.

## Quick start

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

2. Prepare OpenLane designs for each circuit (example for `c432`):

```bash
bash vlsi_gnn_project/scripts/setup_design.sh c432
```

3. Run OpenLane flows for all circuits:

```bash
bash vlsi_gnn_project/scripts/run_all.sh
```

4. Collect timing labels:

```bash
python vlsi_gnn_project/scripts/collect_data.py
```

5. Convert netlists to graphs:

```bash
python vlsi_gnn_project/scripts/netlist_to_graph.py
```

6. Export ML-ready dataset:

```bash
python vlsi_gnn_project/scripts/export_for_kaggle.py
```

## Circuits

The pipeline currently targets these ISCAS85 circuits:

`c432`, `c880`, `c499`, `c1355`, `c1908`, `c2670`, `c3540`, `c5315`, `c6288`, `c7552`

The gate-level netlists come from the benchmark collection in `vlsi_gnn_project/circuits/verilog_benchmark_circuits`.

## Notes and assumptions

- The scripts currently assume these absolute paths:
  - `~/OpenLane` for OpenLane
  - `~/vlsi_gnn_project` for this project
- If you place this repo elsewhere, update the paths in:
  - `vlsi_gnn_project/scripts/collect_data.py`
  - `vlsi_gnn_project/scripts/netlist_to_graph.py`
  - `vlsi_gnn_project/scripts/export_for_kaggle.py`
  - `vlsi_gnn_project/scripts/run_all.sh`
  - `vlsi_gnn_project/scripts/setup_design.sh`

## Outputs

- `vlsi_gnn_project/data/timing_labels.csv`
- `vlsi_gnn_project/data/graphs/*.json`
- `vlsi_gnn_project/data/kaggle_data/vlsi_graphs.pkl`

## Dataset details

Each graph node represents a gate. Node features include:

- One-hot gate type (8 types)
- Number of inputs
- Fanout

The label is the circuit critical path delay (ns) from OpenLane reports.

## Citations

If you use OpenLane in your research, please cite the OpenLane paper from the upstream project README.

## License

Add a license file if you plan to publish this repository.
