from kafka import KafkaConsumer
import json
import pandas as pd
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ROOT_DIR = os.path.dirname(BASE_DIR)

DATA_DIR = os.path.join(ROOT_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

dataset_file = os.path.join(DATA_DIR, "cyber_dataset.csv")

dashboard_file = os.path.join(DATA_DIR, "dashboard_data.csv")

pd.DataFrame(
    columns=[
        "packet_size",
        "duration",
        "failed_logins",
        "unusual_ports",
        "requests",
        "threat_type",
        "prediction",
        "risk_score",
    ]
).to_csv(dashboard_file, index=False)

df_train = pd.read_csv(dataset_file)

X = df_train[["packet_size", "duration", "failed_logins", "unusual_ports", "requests"]]

y = df_train["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(n_estimators=100, random_state=42)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nMODEL ACCURACY:", round(accuracy * 100, 2), "%")

consumer = KafkaConsumer(
    "cyber-threats",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="latest",
    value_deserializer=lambda x: json.loads(x.decode("utf-8")),
)

print("\nListening for threats...\n")

for message in consumer:

    data = message.value

    features = pd.DataFrame(
        [
            [
                data["packet_size"],
                data["duration"],
                data["failed_logins"],
                data["unusual_ports"],
                data["requests"],
            ]
        ],
        columns=[
            "packet_size",
            "duration",
            "failed_logins",
            "unusual_ports",
            "requests",
        ],
    )

    prediction = model.predict(features)[0]

    risk_score = data["failed_logins"] * 2 + data["requests"] * 0.05

    output = {
        "packet_size": data["packet_size"],
        "duration": data["duration"],
        "failed_logins": data["failed_logins"],
        "unusual_ports": data["unusual_ports"],
        "requests": data["requests"],
        "threat_type": data["threat_type"],
        "prediction": int(prediction),
        "risk_score": round(risk_score, 2),
    }

    print("PREDICTION:", output)

    try:

        df = pd.read_csv(dashboard_file)

    except:

        df = pd.DataFrame()

    df = pd.concat([pd.DataFrame([output]), df])

    df.to_csv(dashboard_file, index=False)
