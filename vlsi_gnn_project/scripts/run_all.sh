#!/bin/bash
CIRCUITS="c432 c880 c499 c1355 c1908 c2670 c3540 c5315 c6288 c7552"

for circuit in $CIRCUITS; do
    echo "========================================="
    echo "Running: $circuit"
    echo "========================================="
    cd ~/OpenLane
    docker run --rm \
        -v ~/OpenLane:/openlane \
        -v ~/OpenLane/designs:/openlane/install \
        -v ~:/home/najib \
        -v ~/.ciel:/home/najib/.ciel \
        -e PDK_ROOT=/home/najib/.ciel \
        -e PDK=sky130A \
        --user 1000:1000 \
        --network host \
        --security-opt seccomp=unconfined \
        ghcr.io/the-openroad-project/openlane:ff5509f65b17bfa4068d5336495ab1718987ff69-amd64 \
        sh -c "./flow.tcl -design $circuit -tag run1 -overwrite"
    echo "Done: $circuit"
done
echo "All circuits completed!"
