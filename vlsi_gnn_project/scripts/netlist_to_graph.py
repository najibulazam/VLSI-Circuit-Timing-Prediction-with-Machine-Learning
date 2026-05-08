import re
import json
import os
import pandas as pd
import networkx as nx

CIRCUITS = ["c432","c880","c499","c1355","c1908","c2670","c3540","c5315","c6288","c7552"]
NETLIST_DIR = os.path.expanduser("~/vlsi_gnn_project/circuits/verilog_benchmark_circuits")
OUT_DIR = os.path.expanduser("~/vlsi_gnn_project/data/graphs")
os.makedirs(OUT_DIR, exist_ok=True)

GATE_TYPES = ["nand","nor","not","and","or","xor","xnor","buf"]

def gate_type_onehot(gtype):
    vec = [0] * len(GATE_TYPES)
    gtype = gtype.lower()
    for i, g in enumerate(GATE_TYPES):
        if gtype.startswith(g):
            vec[i] = 1
            return vec
    return vec  # unknown = all zeros

def parse_netlist(filepath):
    with open(filepath) as f:
        content = f.read()

    # Remove comments
    content = re.sub(r'//.*', '', content)

    G = nx.DiGraph()
    wire_to_gates = {}   # wire -> list of gate nodes that drive it
    gate_inputs = {}     # gate_node -> list of input wires

    # Find all gate instantiations
    gate_pattern = re.compile(
        r'(\w+)\s+(\w+)\s*\(([^;]+)\)\s*;', re.DOTALL
    )

    gate_id = 0
    for match in gate_pattern.finditer(content):
        gtype = match.group(1).lower()
        gname = match.group(2)
        ports_str = match.group(3)

        # Skip module declaration, input/output/wire
        if gtype in ['module','input','output','wire','assign']:
            continue
        if not any(gtype.startswith(g) for g in GATE_TYPES):
            continue

        # Parse ports: (output, input1, input2, ...)
        ports = [p.strip() for p in ports_str.split(',')]
        if len(ports) < 2:
            continue

        output_wire = ports[0]
        input_wires = ports[1:]

        node_id = f"gate_{gate_id}"
        gate_id += 1

        # Node features
        onehot = gate_type_onehot(gtype)
        G.add_node(node_id,
                   gate_type=gtype,
                   gate_name=gname,
                   output_wire=output_wire,
                   num_inputs=len(input_wires),
                   type_onehot=onehot)

        gate_inputs[node_id] = input_wires
        if output_wire not in wire_to_gates:
            wire_to_gates[output_wire] = []
        wire_to_gates[output_wire].append(node_id)

    # Add edges: if gate A's output feeds gate B's input
    for node_id, inputs in gate_inputs.items():
        for wire in inputs:
            if wire in wire_to_gates:
                for driver in wire_to_gates[wire]:
                    G.add_edge(driver, node_id)

    return G

# Load timing labels
labels_df = pd.read_csv(os.path.expanduser("~/vlsi_gnn_project/data/timing_labels.csv"))
labels = dict(zip(labels_df['circuit'], labels_df['critical_path_ns']))

results = []
for circuit in CIRCUITS:
    path = os.path.join(NETLIST_DIR, f"{circuit}.v")
    if not os.path.exists(path):
        print(f"SKIP: {circuit}")
        continue

    G = parse_netlist(path)

    # Graph stats
    n_nodes = G.number_of_nodes()
    n_edges = G.number_of_edges()
    label = labels.get(circuit, -1)

    # Save graph
    graph_data = {
        "circuit": circuit,
        "nodes": list(G.nodes(data=True)),
        "edges": list(G.edges()),
        "n_nodes": n_nodes,
        "n_edges": n_edges,
        "critical_path_ns": label
    }

    # Save as JSON
    out_path = os.path.join(OUT_DIR, f"{circuit}.json")
    with open(out_path, 'w') as f:
        json.dump(graph_data, f, indent=2)

    results.append({
        "circuit": circuit,
        "n_nodes": n_nodes,
        "n_edges": n_edges,
        "critical_path_ns": label
    })
    print(f"OK: {circuit} — nodes={n_nodes}, edges={n_edges}, label={label:.2f}ns")

# Summary
print("\n=== Summary ===")
for r in results:
    print(f"{r['circuit']:8} | nodes={r['n_nodes']:5} | edges={r['n_edges']:6} | critical_path={r['critical_path_ns']:.2f}ns")
print(f"\nTotal: {len(results)} graphs saved to {OUT_DIR}")
