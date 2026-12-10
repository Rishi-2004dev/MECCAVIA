import os
import paho.mqtt.client as mqtt
import json

PUB_broker_host:str = os.environ["PUB_MQTT_HOST"]
PUB_broker_port: int= int(os.environ["PUB_MQTT_PORT"])
PUB_broker_username: str = os.environ["PUB_MQTT_USERNAME"]
PUB_broker_topic:str= os.environ["PUB_MQTT_TOPIC"] 
PUB_broker_password: str = os.environ["PUB_MQTT_PASSWORD"]
print(PUB_broker_host,PUB_broker_port,PUB_broker_username,PUB_broker_topic)

telemetry = {
    "device_id": "esp32-extruder-01",
    "machine_id": "extruder-01",
    "temperature": 65.5,
    "vibration": 2.4,
    "rpm": 1200
}

json_string=json.dumps(telemetry)



Pub_client= mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2 , 
    client_id="python-publisher-test", 
    protocol= mqtt.MQTTv311
)

Pub_client.username_pw_set(
    username=PUB_broker_username, 
    password=PUB_broker_password
)

def Pub_to_connect(Pub_client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Failed to connect: {reason_code}")
    else:
        info = Pub_client.publish(PUB_broker_topic, json_string, qos=1)
        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            print(f"Publish request failed: {mqtt.error_string(info.rc)}")
            Pub_client.disconnect()
        else:
            print("Publisher connected. Message queued for publishing.")

def Pub_to_publish(Pub_client, userdata, mid, reason_code, properties):
    if reason_code.is_failure:
        print(f"Publish failed: {reason_code}")
    else:
        print("Message successfully acknowledged by EMQX!")

    Pub_client.disconnect()

Pub_client.on_connect=Pub_to_connect
Pub_client.on_publish = Pub_to_publish

Pub_client.connect(
    host=PUB_broker_host,
    port=PUB_broker_port,
    keepalive=60
)
Pub_client.loop_forever()