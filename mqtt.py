import os
import json
from paho.mqtt.client import Client, CallbackAPIVersion
from dotenv import load_dotenv

load_dotenv()

MQTT_BROKER = os.getenv("MQTT_BROKER")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASS = os.getenv("MQTT_PASS")

client = None


def publish(topic, content):
    global client
    client.publish(topic, json.dumps(content), retain=True)


def init():
    global client
    print("init")
    client = Client(CallbackAPIVersion.VERSION2)
    client.username_pw_set(MQTT_USER, MQTT_PASS)
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
