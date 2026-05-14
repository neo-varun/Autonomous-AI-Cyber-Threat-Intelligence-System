from kafka import KafkaProducer
import json
import random
import time

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

threats = ["Benign", "DDoS", "Botnet", "Phishing", "Malware"]

while True:

    event = {
        "packet_size": random.randint(50, 1500),
        "duration": round(random.uniform(0.1, 10), 2),
        "failed_logins": random.randint(0, 20),
        "unusual_ports": random.randint(0, 1),
        "requests": random.randint(1, 1000),
        "threat_type": random.choice(threats),
    }

    producer.send("cyber-threats", value=event)

    print("STREAMED:", event)

    time.sleep(2)
