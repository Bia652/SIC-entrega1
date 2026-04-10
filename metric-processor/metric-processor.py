#### Complete the code accordingly ####


import paho.mqtt.client as mqtt
import os
import json
import mysql.connector
from mysql.connector import errorcode
import time
from datetime import datetime

# --- Environment Variables ---
MARIADB_USER = "root"
MARIADB_PASSWORD = "my-secret-pw"
MARIADB_DATABASE = "sic"
TEMP_THRESHOLD_LOW = os.getenv("TEMP_THRESHOLD_LOW")
TEMP_THRESHOLD_HIGH = os.getenv("TEMP_THRESHOLD_HIGH")


# --- Database Connection ---
def get_db_connection():
    while True:
        try:
            conn = mysql.connector.connect(
                host = "mariadb",
                user = MARIADB_USER,
                password = MARIADB_PASSWORD,
                database = MARIADB_DATABASE
            )
            print("\nMetric Processor connected to MariaDB.")
            return conn
        except mysql.connector.Error as err:
            print(f"\nFailed to connect to DB: {err}. Retrying in 5 seconds...")
            time.sleep(5)

def create_metrics_table(cursor):
    try:
        # Complete connector execute
        cursor.execute (
            "CREATE TABLE IF NOT EXISTS metrics ("
            " id INT(11) NOT NULL AUTO_INCREMENT,"
            " timestamp TIMESTAMP NOT NULL,"
            " device_id VARCHAR(64) NOT NULL,"
            " metric_type VARCHAR(64) NOT NULL,"
            " value FLOAT(11) NOT NULL,"
            " PRIMARY KEY (id)"
            ") ENGINE=InnoDB"
        )
        print("\n'metrics' table ensured to exist.")

    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_TABLE_EXISTS_ERROR:
            print("Table already exists")
        else:
            print("Error creating table")

# --- MQTT Callbacks ---
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("\nMetric Processor connected to RabbitMQ.")
        client.subscribe("/sic/metrics/#")
        print("\nSubscribed to all metrics!")
    else:
        print(f"\nFailed to connect, return code {reason_code}\n")

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        print(f"\nMessage received on topic {msg.topic}: {payload}")
        
        # Convert ISO string to datetime object ---
        timestamp = datetime.fromisoformat(payload["timestamp"])
        device_id = payload["device_id"]
        metric_type = payload["metric_type"]
        value = payload["value"]

        # Store every metric in the database
        cursor = db_connection.cursor()
        sql = """ INSERT INTO metrics (timestamp, device_id, metric_type, value)
                  VALUES (%s, %s, %s, %s) """
        
        # Use the new datetime object in the query
        val = (timestamp, device_id, metric_type, value)
        cursor.execute(sql, val)
        db_connection.commit()
        print(f"\nMetric from {payload['device_id']} stored in the database.")
        cursor.close()

        # Anomaly Detection Logic
        if payload['metric_type'] == 'temperature' and payload['value'] > TEMP_THRESHOLD_HIGH:
            topic = "/sic/alerts"
            payload = {
                "timestamp": timestamp,
                "device_id": device_id,
                "alert_message": "Temperature exceeded threshold",
                "value": value
            }
            payload = json.dumps(payload)
            client.publish(payload = payload, topic = topic)
        
        if payload['metric_type'] == 'temperature' and payload['value'] < TEMP_THRESHOLD_LOW:
            topic = "/sic/alerts"
            payload = {
                "timestamp": timestamp,
                "device_id": device_id,
                "alert_message": "Temperature is under threshold",
                "value": value
            }
            payload = payload.dumps(payload)
            client.publish(payload = payload, topic = topic)

            
    except Exception as e:
        print(f"\nAn error occurred: {e}")

# --- Main Logic ---
if __name__ == '__main__':
    print("\nStarting Metric Processor...")
    db_connection = get_db_connection()
    db_cursor = db_connection.cursor()
    create_metrics_table(db_cursor)
    db_cursor.close()

    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect("rabbitmq", 1883)
    client.loop_forever()
