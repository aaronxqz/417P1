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

# ---------------- TCP SERVER ---------------- #

def handle_tcp_client(conn, payload_bytes, requests):
    try:
        while True:
            data = conn.recv(65536)
            if not data:
                break
            conn.sendall(data)
    finally:
        conn.close()

def run_tcp_server(bind, payload_bytes, requests):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((bind, TCP_PORT))
    sock.listen()

    print(f"TCP server listening on port {TCP_PORT}")

    while True:
        conn, addr = sock.accept()
        t = threading.Thread(
            target=handle_tcp_client,
            args=(conn, payload_bytes, requests),
            daemon=True
        )
        t.start()

# ---------------- UDP SERVER ---------------- #

def run_udp_server(bind, payload_bytes):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((bind, UDP_PORT))

    print(f"UDP server listening on port {UDP_PORT}")

    while True:
        data, addr = sock.recvfrom(payload_bytes)
        sock.sendto(data, addr)

# ---------------- MAIN ---------------- #

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--proto", choices=["tcp", "udp"], required=True)
    p.add_argument("--bind", default="0.0.0.0")
    p.add_argument("--payload-bytes", type=int, required=True)
    p.add_argument("--requests", type=int, default=1)
    p.add_argument("--clients", type=int, default=1)
    p.add_argument("--log", required=True)
    return p.parse_args()

def main():
    args = parse_args()

    if args.proto == "tcp":
        run_tcp_server(args.bind, args.payload_bytes, args.requests)
    else:
        run_udp_server(args.bind, args.payload_bytes)

if __name__ == "__main__":
    main()