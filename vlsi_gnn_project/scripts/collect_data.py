import csv, os, json

circuits = ["c432","c880","c499","c1355","c1908","c2670","c3540","c5315","c6288","c7552"]
openlane_dir = os.path.expanduser("~/OpenLane")
results = []

for circuit in circuits:
    metrics_path = f"{openlane_dir}/designs/{circuit}/runs/run1/reports/metrics.csv"
    if not os.path.exists(metrics_path):
        print(f"SKIP: {circuit} — not found")
        continue
    with open(metrics_path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            results.append({
                "circuit": circuit,
                "cell_count": row.get("synth_cell_count",""),
                "wire_length": row.get("wire_length",""),
                "critical_path_ns": row.get("critical_path_ns",""),
                "wns": row.get("wns",""),
                "tns": row.get("tns",""),
                "clock_period": row.get("CLOCK_PERIOD",""),
                "die_area": row.get("DIEAREA_mm^2",""),
                "power_typical": row.get("power_typical_internal_uW",""),
            })
    print(f"OK: {circuit}")

# Save
out_path = os.path.expanduser("~/vlsi_gnn_project/data/timing_labels.csv")
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"\nSaved {len(results)} rows → {out_path}")
