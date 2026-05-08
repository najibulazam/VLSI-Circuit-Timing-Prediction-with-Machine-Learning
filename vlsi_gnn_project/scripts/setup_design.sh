#!/bin/bash
CIRCUIT=$1
mkdir -p ~/OpenLane/designs/$CIRCUIT/src
cp ~/vlsi_gnn_project/circuits/verilog_benchmark_circuits/$CIRCUIT.v ~/OpenLane/designs/$CIRCUIT/src/
cat > ~/OpenLane/designs/$CIRCUIT/config.json << CONF
{
    "DESIGN_NAME": "$CIRCUIT",
    "VERILOG_FILES": "dir::src/*.v",
    "CLOCK_PERIOD": 10,
    "CLOCK_PORT": null,
    "DESIGN_IS_CORE": true
}
CONF
echo "Setup done for $CIRCUIT"
