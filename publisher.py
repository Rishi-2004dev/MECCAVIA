import os
import paho.mqtt.client as mqtt

PUB_broker_host:str = os.environ["PUB_MQTT_HOST"]
PUB_broker_port: int= int(os.environ["PUB_MQTT_PORT"])
PUB_broker_username: str = os.environ["PUB_MQTT_USERNAME"]
PUB_broker_topic:str= os.environ["PUB_MQTT_TOPIC"] 
PUB_broker_password: str = os.environ["PUB_MQTT_PASSWORD"]
print(PUB_broker_host,PUB_broker_port,PUB_broker_username,PUB_broker_topic)

Pub_client= mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2 , 
    client_id="python-publisher-test", 
    protocol= mqtt.MQTTv311
)

Pub_client.username_pw_set(
    username=PUB_broker_username, 
    password=PUB_broker_password
)

def Pub_to_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Failed to connect: {reason_code}")
    else:
        # we should always subscribe from on_connect callback to be sure
        # our subscribed is persisted across reconnections.
        #client.subscribe(PUB_broker_topic, qos=1) 
        print("Publisher connected to EMQX successfully!")

Pub_client.on_connect=Pub_to_connect


Pub_client.connect(
    host=PUB_broker_host,
    port=PUB_broker_port,
    keepalive=60
)
Pub_client.loop_forever()