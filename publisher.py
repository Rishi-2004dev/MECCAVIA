import os
import paho.mqtt.client as mqtt
import threading
from mock_producer import generate_reports

# MQTT configuration
PUB_broker_host:str = os.environ["PUB_MQTT_HOST"]
PUB_broker_port: int= int(os.environ["PUB_MQTT_PORT"])
PUB_broker_username: str = os.environ["PUB_MQTT_USERNAME"]
PUB_broker_topic:str= os.environ["PUB_MQTT_TOPIC"] 
PUB_broker_password: str = os.environ["PUB_MQTT_PASSWORD"]
print(PUB_broker_host,PUB_broker_port,PUB_broker_username,PUB_broker_topic)

# Connection signal
connected_event=threading.Event()

# Create MQTT client
Pub_client= mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2 , 
    client_id="python-publisher-test", 
    protocol= mqtt.MQTTv311
)

Pub_client.username_pw_set(
    username=PUB_broker_username, 
    password=PUB_broker_password
)

# Connection callback
def Pub_to_connect(Pub_client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Failed to connect: {reason_code}")
    else:
        print("connected to EMQX successfully!")
        connected_event.set()

Pub_client.on_connect=Pub_to_connect

# Connect and start background network loop
Pub_client.connect(
    host=PUB_broker_host,
    port=PUB_broker_port,
    keepalive=60
)

Pub_client.loop_start()

try:
    # Wait for successful connection
    if not connected_event.wait(timeout=10):
        raise TimeoutError("MQTT connection timed out!")

    # Generate and publish telemetry continuously
    for report in generate_reports():

        payload = report.model_dump_json()

        info = Pub_client.publish(
            PUB_broker_topic,
            payload,
            qos=1
        )

        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            print(f"Publish failed: {mqtt.error_string(info.rc)}")
            continue

        info.wait_for_publish(timeout=5)

        if info.is_published():
            print(f"Published sequence: {report.sequence}")
        else:
            print(f"Publish acknowledgement timed out: {report.sequence}")


except KeyboardInterrupt:
    print("\nStopping publisher...")


finally:
    Pub_client.disconnect()
    Pub_client.loop_stop()
    print("Publisher stopped.")

