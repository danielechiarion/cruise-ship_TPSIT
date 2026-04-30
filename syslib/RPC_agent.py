import paho.mqtt.client as mqtt
import json

class RPC_Agent_MQTT:
    """Classe per gestire le richieste RPC da ThinsgBoard
    usando il protocollo MQTT"""

    def __init__(self, access_token: str, broker_host: str = "localhost", broker_port:int = 8080, 
                 topic: str = "v1/devices/me/rpc/request/", identifier: str|int = "localhost"):
        """Inizializzazione dell'agente RPC basato
        su MQTT con i parametri di connessione e topic"""

        self.client = mqtt.Client() 

        # configure parameters for MQTT connection
        self._broker_host = broker_host
        self._broker_port = broker_port
        self._topic = topic + str(identifier) # topic completo con identificatore univoco per la richiesta
        self._keepalive = 60
        self._qos = 1

        # imposta funzioni di callback per la connessione
        self.client.on_connect = self.on_connect

        # avvio connessione al broker MQTT
        self.client.connect(self._broker_host, self._broker_port, self._keepalive)
        self.client.loop_start()

    def on_connect(self, client, userdata, flags, rc):
        """Funzione che ritorna un messaggio con esito positivo
        in caso di avvenuta connessione al broker MQTT """

        if rc == 0:
            print(f"Connesso a ThingsBoard: {self.BROKER_HOST}:{self.PORTA_BROKER}")
        else:
            print(f"Connessione fallita, return code: {rc}")
            # rc=4 → access token mancante, rc=5 → access token non valido

    def send(self, method: str, params: dict):
        """Funzione per inviare una richiesta RPC a ThingsBoard"""
        payload = {
            "method": method,
            "params": params
        }

        message = json.dumps(payload)
        print(f"Inviato: {payload} sul topic {self._topic}")
        return self.client.publish(topic=self._topic, payload=message, qos=self._qos)
    
    

    def disconnect(self):
        """Funzione per disconnettersi dal broker MQTT 
        e fermare il loop di ascolto"""
        self.client.loop_stop()
        self.client.disconnect()
        print(f"RPC Agent disconnesso dal broker {self._broker_host}:{self._broker_port}")