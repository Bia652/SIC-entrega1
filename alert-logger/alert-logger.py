#### Complete the code accordingly ####


import paho.mqtt.client as mqtt
import os
import json
import mysql.connector
import time
from datetime import datetime

# --- Environment Variables ---
MARIADB_USER = "root"
MARIADB_PASSWORD = "my-secret-pw"
MARIADB_DATABASE = "sic"

# --- Database Connection ---
def get_db_connection():
    while True:
        try:
            # Add connector code
            conn = mysql.connector.connect(
                host = "mariadb",
                user =  MARIADB_USER,
                password = MARIADB_PASSWORD,
                database = MARIADB_DATABASE
            )
            print("\nAlert Logger connected to MariaDB.")
            return conn
        except mysql.connector.Error as err:
            print(f"\nFailed to connect to DB: {err}. Retrying in 5 seconds...")
            time.sleep(5)

def create_alerts_table(cursor):
    try:
        # Complete connector execute
        cursor.execute (
            "CREATE TABLE IF NOT EXISTS alerts ("
            " id INT(11) NOT NULL AUTO_INCREMENT,"
            " timestamp TIMESTAMP NOT NULL,"
            " device_id VARCHAR(64) NOT NULL,"
            " alert_message VARCHAR(64) NOT NULL,"
            " value FLOAT(11) NOT NULL,"
            " PRIMARY KEY (id)"
            ") ENGINE = InnoDB"
        )
        print("\n'alerts' table ensured to exist.")
    except mysql.connector.Error as err:
        print(f"\nFailed to create 'alerts' table: {err}")

# --- MQTT Callbacks ---
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        # Complete code
        print("\nAlert Logger connected to RabbitMQ.")
        client.subscribe("/sic/alerts")
        print("\nSubscribed to /sic/alerts")
    else:
        print(f"\nFailed to connect, return code {reason_code}\n")

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        print(f"\nAlert received: {payload}")
        
        # Convert ISO string to a datetime object ---
        timestamp = datetime.fromisoformat(payload["timestamp"])
        device_id = payload["device_id"]
        alert_messages = payload["alert_message"]
        value = payload["value"]
        
        # Store the alert in the database
        cursor = db_connection.cursor()
        sql = """ INSERT INTO alerts (timestamp, device_id, alert_message, value)
                  VALUES (%s, %s, %s, %s) """
        
        # Use the new datetime object in the query
        val = (timestamp, device_id, alert_messages, value)
        
        cursor.execute(sql, val)
        db_connection.commit()
        print(f"\nAlert from {payload['device_id']} stored in the database.")
        cursor.close()

    except Exception as e:
        print(f"\nAn error occurred: {e}")

# --- Main Logic ---
if __name__ == '__main__':
    print("\nStarting Alert Logger...")
    db_connection = get_db_connection()
    db_cursor = db_connection.cursor()
    create_alerts_table(db_cursor)
    db_cursor.close()

    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    
    client.connect("rabbitmq", 1883)
    client.loop_forever()
