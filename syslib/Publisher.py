import paho.mqtt.client as mqtt # type: ignore


class Publisher:
    def __init__(self):
        self.client = mqtt.Client()
        
        self.BROKER_HOST = "192.168.60.110"
        self.PORTA_BROKER = 1883
        self.TOPIC = f"iotnavi/{0}/misure"
        self.KEEPALIVE = 60
        self.QOS = 0

        self.client.on_connect = self.on_connect

        self.client.connect(self.BROKER_HOST, self.PORTA_BROKER, self.KEEPALIVE)


    def send(self, id_dispositivo: str, message: str) -> None:
        topic = self.TOPIC.format(id_dispositivo)
        self.client.publish(topic, message, self.QOS)


    def on_connect(self, client, userdata, flags, rc):
        # Nel caso della versione paho-mqtt 2.0.0 si deve utilizzare    
        # def on_connect(client, userdata, flags, reason_code, properties):
        if rc == 0:
            print ("debug")
            print("Topic subscriber:", self.TOPIC,"- con QOS:", self.QOS)
            print("Connesso a MQTT Broker", self.BROKER_HOST,":", self.PORTA_BROKER)
        else:
            print("Connessione fallita, return code %d\n", rc)
