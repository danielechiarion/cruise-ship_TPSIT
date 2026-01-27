import socket
import json
import sys
from pathlib import Path
from .modules.Sensore import Sensore
from .modules.Dispositivo import Dispositivo_DC
from .modules.Invio import Invio_DC
from .modules.Telemetria import Telemetria_istantanea

# Determino come percorso di riferimento la root della repository
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

CONFIG_PATH: Path = BASE_DIR / "dc/configurazionedc.conf"

def load_config():
    if not CONFIG_PATH.exists():
        # TODO add log
        raise Exception("Config file doesn't exists. Try create the file and run the script again.")

    # Read the file if it exists
    with open(str(CONFIG_PATH), "r") as file:
        config = json.load(file)

    return config


def test():
    raise NotImplementedError("This func is used only for testing non in production")


SERVER_IP = "192.168.1.10"  # IP del PC server
PORT = 67420


def main():
    # load parameters
    params = load_config()

    # Create the device and sensor objects
    dispositivo = Dispositivo_DC(params["identita"], params["ponte"], params["cabina"])
    sensore = Sensore.from_json(params["sensore"])

    # Establish a connection with the GIOT
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    client_socket.connect((SERVER_IP, PORT))

    # Get the TEMPO_ATTESA from GIOT
    response = client_socket.recv(1024)

    TEMPO_ATTESA = int(response.decode())


    # Start the core loop
    # 1. Get the data from the sensors
    # 2. Send the data to the GIOT
    # 3. Sleep for TEMPO_ATTESA

    # Create the obj to send data
    invio_dc = Invio_DC()



    print("Risposta dal server:", response.decode())

    client_socket.close()




