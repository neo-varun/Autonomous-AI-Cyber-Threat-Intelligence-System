import pandas as pd
import random
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")

dataset_path = os.path.join(DATA_DIR, "cyber_dataset.csv")

rows = 5000

data = []

threats = ["Benign", "DDoS", "Botnet", "Phishing", "Malware"]

for i in range(rows):

    packet_size = random.randint(50, 1500)

    duration = round(random.uniform(0.1, 10), 2)

    failed_logins = random.randint(0, 20)

    unusual_ports = random.randint(0, 1)

    requests = random.randint(1, 1000)

    threat = random.choice(threats)

    if threat == "Benign":
        label = 0
    else:
        label = 1

    data.append(
        [packet_size, duration, failed_logins, unusual_ports, requests, threat, label]
    )

df = pd.DataFrame(
    data,
    columns=[
        "packet_size",
        "duration",
        "failed_logins",
        "unusual_ports",
        "requests",
        "threat",
        "label",
    ],
)

df.to_csv(dataset_path, index=False)
