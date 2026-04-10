#### Complete the code accordingly ####

import paho.mqtt.client as mqtt
import os
import time
import json
import random
from datetime import datetime, timezone

# --- Configuration ---
NUM_MESSAGES =  os.getenv("NUM_MESSAGES")
N_TEMP_HIGH = os.getenv("N_TEMP_HIGH")
N_TEMP_LOW = os.getenv("N_TEMP_LOW")
A_TEMP_HIGH = os.getenv("A_TEMP_HIGH")
A_TEMP_LOW = os.getenv("A_TEMP_LOW")
A_PROBA = os.getenv("A_PROBA")
DEVICE_ID = "device_01"

# --- MQTT Callbacks ---
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("\nMetric Simulator connected to RabbitMQ")
    else:
        print(f"\nFailed to connect, return code {reason_code}\n")

def on_publish(client, userdata, mid, reason_code, properties):
    print(f"\nMessage {mid} published.")

def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print(f"\nDisconnected with result code: {reason_code}")

# --- Main Logic ---
if __name__ == '__main__':
    client = mqtt.Client("rabbitmq", 1883)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_publish = on_publish

    print("Starting Metric Simulator...")
    
    connected = False
    while not connected:
        try:
            print("\nTrying to connect to the broker...")
            client.connect()
            connected = True
        except ConnectionRefusedError:
            print("\nConnection refused. Retrying in 5 seconds...")
            time.sleep(5)
            
    client.loop_start()

    for i in range(NUM_MESSAGES):
        # Generate a temperature reading
        if random.random() < A_PROBA: # Simulate anomaly with probability A_PROBA
            if random.random():
                temperature = random.uniform(A_TEMP_LOW, N_TEMP_LOW)
            else:
                temperature = random.uniform(N_TEMP_HIGH, A_TEMP_HIGH)
        else:
            temperature = random.uniform(N_TEMP_LOW, N_TEMP_HIGH)
        
        payload = {
            "device_id": DEVICE_ID,
            "metric_type": "temperature",
            "value": temperature,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        topic = "/sic/metrics/temperature"
        payload = json.dumps(payload)
        print(f"\nPublishing to {topic}: {payload}")
        
        # Publish the message
        client.publish(payload = payload, topic = topic)
        
        # Wait for 2 seconds before sending the next message
        time.sleep(2)

    print("\nMetric Simulator finished publishing.")
    client.loop_stop()
    client.disconnect()
