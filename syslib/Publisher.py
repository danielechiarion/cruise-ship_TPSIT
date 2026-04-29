import paho.mqtt.client as mqtt
import json


class Publisher:
    def __init__(self, access_token: str, broker_host: str = "192.168.60.149"):
        self.client = mqtt.Client()

        self.BROKER_HOST = broker_host
        self.PORTA_BROKER = 1883
        self.TOPIC_TELEMETRY = "v1/devices/me/telemetry"
        self.KEEPALIVE = 60
        self.QOS = 1  # ThingsBoard consiglia QoS 1

        # L'access token va come username, password lasciata vuota
        self.client.username_pw_set(username=access_token, password=None)

        self.client.on_connect = self.on_connect

        self.client.connect(self.BROKER_HOST, self.PORTA_BROKER, self.KEEPALIVE)
        self.client.loop_start()  # Avvia il loop in background


    def send(self, payload: dict) -> None:
        """
        Invia dati di telemetria a ThingsBoard.
        payload: dizionario con i dati, es. {"temperatura": 25, "umidita": 60}
        """
        message = json.dumps(payload)
        self.client.publish(self.TOPIC_TELEMETRY, message, self.QOS)


    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()


    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print("Connesso a ThingsBoard:", self.BROKER_HOST, ":", self.PORTA_BROKER)
        else:
            print("Connessione fallita, return code:", rc)
            # rc=4 → access token mancante, rc=5 → access token non valido
