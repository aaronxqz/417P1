#!/usr/bin/env python3
import argparse
import socket
import threading
import json
import time

TCP_PORT = 5001
UDP_PORT = 5002

def now():
    return time.monotonic()

def log_event(fp, event):
    fp.write(json.dumps(event) + "\n")
    fp.flush()

def recv_exact(sock, n):
    data = b''
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise ConnectionError("Socket closed early")
        data += chunk
    return data

# ---------------- TCP CLIENT ---------------- #

def tcp_worker(host, payload_bytes, requests, client_id, log_fp):
    payload = bytes(payload_bytes)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Measure connection time
    t0 = now()
    sock.connect((host, TCP_PORT))
    t1 = now()

    log_event(log_fp, {
        "event": "tcp_connect",
        "client_id": client_id,
        "connect_time_sec": t1 - t0
    })

    for i in range(requests):
        start = now()
        sock.sendall(payload)
        recv_exact(sock, payload_bytes)
        end = now()

        log_event(log_fp, {
            "proto": "tcp",
            "client_id": client_id,
            "request_id": i,
            "rtt_sec": end - start
        })

    sock.close()

def run_tcp_client(host, payload_bytes, requests, clients, log_path):
    with open(log_path, "w") as log_fp:
        threads = []
        total_start = now()

        for cid in range(clients):
            t = threading.Thread(
                target=tcp_worker,
                args=(host, payload_bytes, requests, cid, log_fp)
            )
            t.start()
            threads.append(t)

        for t in threads:
            t.join()

        total_end = now()

        total_bytes = clients * requests * payload_bytes * 2
        total_time = total_end - total_start

        log_event(log_fp, {
            "event": "summary",
            "proto": "tcp",
            "payload_bytes": payload_bytes,
            "clients": clients,
            "requests": requests,
            "total_time_sec": total_time,
            "throughput_Bps": total_bytes / total_time
        })

# ---------------- UDP CLIENT ---------------- #

def udp_worker(host, payload_bytes, requests, client_id, log_fp):
    payload = bytes(payload_bytes)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    for i in range(requests):
        start = now()
        sock.sendto(payload, (host, UDP_PORT))
        sock.recvfrom(payload_bytes)
        end = now()

        log_event(log_fp, {
            "proto": "udp",
            "client_id": client_id,
            "request_id": i,
            "rtt_sec": end - start
        })

    sock.close()

def run_udp_client(host, payload_bytes, requests, clients, log_path):
    with open(log_path, "w") as log_fp:
        threads = []
        total_start = now()

        for cid in range(clients):
            t = threading.Thread(
                target=udp_worker,
                args=(host, payload_bytes, requests, cid, log_fp)
            )
            t.start()
            threads.append(t)

        for t in threads:
            t.join()

        total_end = now()

        total_bytes = clients * requests * payload_bytes * 2
        total_time = total_end - total_start

        log_event(log_fp, {
            "event": "summary",
            "proto": "udp",
            "payload_bytes": payload_bytes,
            "clients": clients,
            "requests": requests,
            "total_time_sec": total_time,
            "throughput_Bps": total_bytes / total_time
        })

# ---------------- MAIN ---------------- #

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--proto", choices=["tcp", "udp"], required=True)
    p.add_argument("--host", required=True)
    p.add_argument("--payload-bytes", type=int, required=True)
    p.add_argument("--requests", type=int, default=1)
    p.add_argument("--clients", type=int, default=1)
    p.add_argument("--log", required=True)
    return p.parse_args()

def main():
    args = parse_args()

    if args.proto == "tcp":
        run_tcp_client(args.host, args.payload_bytes,
                       args.requests, args.clients, args.log)
    else:
        run_udp_client(args.host, args.payload_bytes,
                       args.requests, args.clients, args.log)

if __name__ == "__main__":
    main()