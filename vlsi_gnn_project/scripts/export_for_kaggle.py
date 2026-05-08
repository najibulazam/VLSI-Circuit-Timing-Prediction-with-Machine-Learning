import json, os, pickle
import numpy as np
import pandas as pd

GATE_TYPES = ["nand","nor","not","and","or","xor","xnor","buf"]
GRAPHS_DIR = os.path.expanduser("~/vlsi_gnn_project/data/graphs")
OUT_DIR    = os.path.expanduser("~/vlsi_gnn_project/data/kaggle_data")
os.makedirs(OUT_DIR, exist_ok=True)

all_data = []

for fname in sorted(os.listdir(GRAPHS_DIR)):
    if not fname.endswith(".json"):
        continue

    with open(os.path.join(GRAPHS_DIR, fname)) as f:
        g = json.load(f)

    circuit   = g["circuit"]
    n_nodes   = g["n_nodes"]
    label     = g["critical_path_ns"]
    nodes     = g["nodes"]
    edges     = g["edges"]

    # Node id → index map
    node_list = [n[0] for n in nodes]
    id2idx    = {nid: i for i, nid in enumerate(node_list)}

    # Node features: [type_onehot(8), num_inputs, fanout]
    fanout = {nid: 0 for nid in node_list}
    for src, dst in edges:
        if src in fanout:
            fanout[src] += 1

    node_features = []
    for nid, attrs in nodes:
        onehot    = attrs.get("type_onehot", [0]*8)
        num_in    = attrs.get("num_inputs", 0)
        fo        = fanout[nid]
        node_features.append(onehot + [num_in, fo])

    # Edge index [2, E]
    edge_index = [[id2idx[s], id2idx[d]]
                  for s, d in edges
                  if s in id2idx and d in id2idx]

    all_data.append({
        "circuit":     circuit,
        "node_features": np.array(node_features, dtype=np.float32),
        "edge_index":    np.array(edge_index,    dtype=np.int64).T if edge_index else np.zeros((2,0),dtype=np.int64),
        "label":         np.float32(label)
    })
    print(f"Exported: {circuit} | nodes={n_nodes} | features={len(node_features[0])} | label={label:.2f}ns")

# Save as pickle
out_path = os.path.join(OUT_DIR, "vlsi_graphs.pkl")
with open(out_path, "wb") as f:
    pickle.dump(all_data, f)

print(f"\nSaved {len(all_data)} graphs → {out_path}")
print("Node feature dim:", all_data[0]["node_features"].shape[1])
print("Labels:", [f"{d['circuit']}={d['label']:.2f}" for d in all_data])
