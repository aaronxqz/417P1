import os
import json
import matplotlib.pyplot as plt
from collections import defaultdict

RESULTS_DIR = "results"
PLOTS_DIR = "plots"

os.makedirs(PLOTS_DIR, exist_ok=True)

def load_summaries():
    data = []
    for file in os.listdir(RESULTS_DIR):
        if not file.endswith(".json"):
            continue
        with open(os.path.join(RESULTS_DIR, file)) as f:
            for line in f:
                event = json.loads(line)
                if event.get("event") == "summary":
                    data.append(event)
    return data


def group_by_clients(data):
    grouped = defaultdict(list)
    for d in data:
        if "clients" in d and "payload_bytes" in d:
            grouped[d["clients"]].append(d)
    return grouped


def plot_throughput(data):
    grouped = group_by_clients(data)

    for clients, experiments in grouped.items():
        plt.figure()

        for proto in ["tcp", "udp"]:
            proto_data = [d for d in experiments if d["proto"] == proto]
            proto_data.sort(key=lambda x: x["payload_bytes"])

            x = [d["payload_bytes"] for d in proto_data]
            y = [d["throughput_Bps"] for d in proto_data]

            plt.plot(x, y, marker='o', label=proto.upper())

        plt.xlabel("Payload Size (Bytes)")
        plt.ylabel("Throughput (Bytes/sec)")
        plt.title(f"Throughput vs Payload Size (Clients={clients})")
        plt.legend()
        plt.grid(True)

        plt.savefig(os.path.join(PLOTS_DIR,
                     f"throughput_clients_{clients}.png"))
        plt.close()


def plot_time(data):
    grouped = group_by_clients(data)

    for clients, experiments in grouped.items():
        plt.figure()

        for proto in ["tcp", "udp"]:
            proto_data = [d for d in experiments if d["proto"] == proto]
            proto_data.sort(key=lambda x: x["payload_bytes"])

            x = [d["payload_bytes"] for d in proto_data]
            y = [d["total_time_sec"] for d in proto_data]

            plt.plot(x, y, marker='o', label=proto.upper())

        plt.xlabel("Payload Size (Bytes)")
        plt.ylabel("Total Time (sec)")
        plt.title(f"Completion Time vs Payload Size (Clients={clients})")
        plt.legend()
        plt.grid(True)

        plt.savefig(os.path.join(PLOTS_DIR,
                     f"time_clients_{clients}.png"))
        plt.close()


def plot_latency(data):
    grouped = group_by_clients(data)

    for clients in grouped:
        tcp_rtts = []
        udp_rtts = []

        for file in os.listdir(RESULTS_DIR):
            if not file.endswith(".json"):
                continue

            if f"_{clients}.json" not in file:
                continue

            with open(os.path.join(RESULTS_DIR, file)) as f:
                for line in f:
                    event = json.loads(line)
                    if event.get("rtt_sec") is not None:
                        if event["proto"] == "tcp":
                            tcp_rtts.append(event["rtt_sec"])
                        else:
                            udp_rtts.append(event["rtt_sec"])

        if not tcp_rtts or not udp_rtts:
            continue

        plt.figure()
        plt.bar(
            ["TCP", "UDP"],
            [sum(tcp_rtts)/len(tcp_rtts),
             sum(udp_rtts)/len(udp_rtts)]
        )

        plt.ylabel("Average RTT (sec)")
        plt.title(f"Average Latency (Clients={clients})")
        plt.grid(True)

        plt.savefig(os.path.join(PLOTS_DIR,
                     f"latency_clients_{clients}.png"))
        plt.close()


if __name__ == "__main__":
    data = load_summaries()

    if not data:
        print("No summary data found.")
        exit(1)

    plot_throughput(data)
    plot_time(data)
    plot_latency(data)

    print("Plots saved in plots/")