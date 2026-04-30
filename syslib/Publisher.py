import paho.mqtt.client as mqtt
import json, time
from modules.ThingsboardConfig import ThingsboardConfig

class Publisher:
    # Corretto il default: rimosso ":8080" perché la porta viene passata a parte
    def __init__(self, access_token: str, thingsboard_config: ThingsboardConfig):
        # NOTA: se usi paho-mqtt v2.0+, potresti dover specificare l'API version
        # mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client = mqtt.Client()

        self.BROKER_HOST = thingsboard_config.ip
        self.PORTA_BROKER = thingsboard_config.porta
        self.TOPIC_TELEMETRY = thingsboard_config.topic_telemetry
        self.KEEPALIVE = thingsboard_config.keepalive
        self.QOS = thingsboard_config.qos  # ThingsBoard consiglia QoS 1

        # L'access token va come username, password lasciata vuota
        self.client.username_pw_set(username=access_token, password=None)

        self.client.on_connect = self.on_connect

        # La connessione usa self.BROKER_HOST ("localhost") e self.PORTA_BROKER (1883)
        self.client.connect(self.BROKER_HOST, self.PORTA_BROKER, self.KEEPALIVE)
        self.client.loop_start()  # Avvia il loop in background

    def send(self, payload):
        """
        Invia dati di telemetria a ThingsBoard.
        payload: dizionario con i dati, es. {"temperature": 25, "humidity": 60}
        """
        message = json.dumps(payload)
        print(f"Inviato: {payload} sul topic {self.TOPIC_TELEMETRY}")
        return self.client.publish(topic=self.TOPIC_TELEMETRY, payload=message, qos=self.QOS)

    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()
        print("Disconnesso dal broker.")

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print(f"Connesso a ThingsBoard: {self.BROKER_HOST}:{self.PORTA_BROKER}")
        else:
            print(f"Connessione fallita, return code: {rc}")
            # rc=4 → access token mancante, rc=5 → access token non valido
