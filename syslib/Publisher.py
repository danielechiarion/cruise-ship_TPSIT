import paho.mqtt.client as mqtt


class Publisher:
    def __init__(self):
        self.client = mqtt.Client()
        self.client.connect()

        self.client.on_connect = Publisher.on_connect

        self.TOPIC = ""
        self.QOS = 0


    def send(self, message):
        self.client.publish(self.TOPIC, message, self.QOS)


    @classmethod
    def on_connect(cls, client, userdata, flags, rc):
        # Nel caso della versione paho-mqtt 2.0.0 si deve utilizzare    
        # def on_connect(client, userdata, flags, reason_code, properties):
        if rc == 0:
            print ("debug")
            print("Topic subscriber:",TOPIC,"- con QOS:", QOS)
            print("Connesso a MQTT Broker", BROKER_HOST,":",PORTA_BROKER)
            print()
        else:
            print("Connessione fallita, return code %d\n", rc)