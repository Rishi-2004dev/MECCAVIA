import os
import json
from schemas import TelemetryReport
from pydantic import ValidationError
import paho.mqtt.client as mqtt

broker_host:str = os.environ["SUB_MQTT_HOST"]
broker_port: int= int(os.environ["SUB_MQTT_PORT"])
broker_username: str = os.environ["SUB_MQTT_USERNAME"]
broker_topic:str= os.environ["SUB_MQTT_TOPIC"] 
broker_password: str = os.environ["SUB_MQTT_PASSWORD"]
print(broker_host,broker_port,broker_username,broker_topic)

client= mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2 , 
                    client_id="python-backend-test", 
                    protocol= mqtt.MQTTv311 )

client.username_pw_set(username=broker_username, password=broker_password)

#client.user_data_set([])

def to_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Failed to connect: {reason_code}")
    else:
        # we should always subscribe from on_connect callback to be sure
        # our subscribed is persisted across reconnections.
        client.subscribe(broker_topic, qos=1) 
        print("Connected to EMQX successfully!")


def to_message(client, userdata, message):

    # Step 1: Decode bytes into string
    try:
        payload = message.payload.decode("utf-8")
    except UnicodeDecodeError:
        print("Payload is not valid UTF-8")
        return

    # Step 2: Parse JSON string into dictionary
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        print("Payload contains invalid JSON")
        return

    # Step 3: Validate dictionary using Pydantic
    try:
        report = TelemetryReport.model_validate(data)
    except ValidationError as e:
        print(f"Pydantic validation failed: {e}")
        return

    print(f"Valid telemetry received: {report.device_id}")
    print(f"Sequence: {report.sequence}")


client.on_connect=to_connect
client.on_message=to_message

client.connect(
    host=broker_host,
    port=broker_port,
    keepalive=60
)
client.loop_forever()