#!/bin/bash

SERVER_IP=$1

if [ -z "$SERVER_IP" ]; then
    echo "Usage: ./run_experiments.sh <SERVER_IP>"
    exit 1
fi

PAYLOADS=(64 512 1024 4096 8192)
CLIENTS=(1 10 100)

REQUESTS=100

mkdir -p results

echo "Starting experiments..."

for P in "${PAYLOADS[@]}"
do
  for C in "${CLIENTS[@]}"
  do
    echo "Running TCP: payload=$P clients=$C"
    python3 client.py \
        --proto tcp \
        --host $SERVER_IP \
        --payload-bytes $P \
        --requests $REQUESTS \
        --clients $C \
        --log results/tcp_${P}_${C}.json

    echo "Running UDP: payload=$P clients=$C"
    python3 client.py \
        --proto udp \
        --host $SERVER_IP \
        --payload-bytes $P \
        --requests $REQUESTS \
        --clients $C \
        --log results/udp_${P}_${C}.json
  done
done

echo "Experiments completed."
echo "Now generating plots..."
python3 plot_results.py