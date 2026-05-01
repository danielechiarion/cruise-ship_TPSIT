import paho.mqtt.client as mqtt
import json
import subprocess

class RPC_Agent_HTTP:
    """Classe per gestire le richieste RPC da ThinsgBoard
    usando il protocollo MQTT"""

    def __init__(self, access_token: str, server_host: str = "localhost", server_port:int = 8080, online:bool = False):
        """Inizializzazione dell'agente RPC basato
        su MQTT con i parametri di connessione e topic.
        Cambia protocollo da HTTP ad HTTPS se il server è online """

        # configure parameters for MQTT connection
        self._server_host = server_host
        self._server_port = server_port
        self._access_token = access_token
        self._online = online

    def send(self, method: str, params: dict):
        """Funzione per inviare una richiesta RPC a ThingsBoard"""
        payload = {
            "method": method,
            "params": params
        }

        url = (f"https://{self._server_host}:{self._server_port}/api/v1/{self._access_token}/rpc" 
               if self._online 
               else f"http://{self._server_host}:{self._server_port}/api/v1/{self._access_token}/rpc")

        command = ["curl", "-v", "-X", "POST", "--data", json.dumps(payload), 
                   url,
                   "--header", "Content-Type:application/json"
                   ]
        
        result = subprocess.run(command, capture_output=True, text=True)
        return result