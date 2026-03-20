import paho.mqtt.client as mqtt # type: ignore


class Publisher:
    def __init__(self):
        self.client = mqtt.Client()
        
        self.BROKER_HOST = ""
        self.PORTA_BROKER = ""
        self.KEEPALIVE = 60
        self.TOPIC = ""
        self.QOS = 0

        self.client.connect(self.BROKER_HOST, self.PORTA_BROKER, self.KEEPALIVE)

        self.client.on_connect = Publisher.__on_connect


    def send(self, message: str) -> None:
        self.client.publish(self.TOPIC, message, self.QOS)


    def __on_connect(self, client, userdata, flags, rc):
        # Nel caso della versione paho-mqtt 2.0.0 si deve utilizzare    
        # def on_connect(client, userdata, flags, reason_code, properties):
        if rc == 0:
            print ("debug")
            print("Topic subscriber:", self.TOPIC,"- con QOS:", self.QOS)
            print("Connesso a MQTT Broker", self.BROKER_HOST,":", self.PORTA_BROKER)
            print()
        else:
            print("Connessione fallita, return code %d\n", rc)
