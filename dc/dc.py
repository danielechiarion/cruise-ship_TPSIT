import socket
import json
import sys
from time import sleep
from pathlib import Path

# Determino come percorso di riferimento la root della repository
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from misurazione import on_temperatura, on_umidita
from modules.Sensore import Sensore
from modules.Dispositivo import Dispositivo_DC
from modules.Invio import Invio_DC
from modules.Telemetria import Telemetria_istantanea

CONFIG_PATH: Path = BASE_DIR / "dc/configurazionedc.conf"

def load_config():
    if not CONFIG_PATH.exists():
        # TODO add log
        raise Exception("Config file doesn't exists. Try create the file and run the script again.")

    # Read the file if it exists
    with open(str(CONFIG_PATH), "r") as file:
        config = json.load(file)

    return config


def main():
    # load parameters
    params = load_config()

    # Create the device and sensor objects
    dispositivo = Dispositivo_DC(params["identita"], params["ponte"], params["cabina"])
    sensore = Sensore.from_json(params["sensore"])

    # Establish a connection with the GIOT
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    if client_sock is None:
        raise Exception("Could not create the socket.")

    # Try to connect to the server with a timeout mechanism
    for i in range(5):
        try: 
            client_sock.connect((params["IPserver"], params["porta"]))
            break
        except TimeoutError:
            if i >= 4:
                raise TimeoutError("The server took to long to accept the connection.")
            print("Connection timeout, retrying...")
            sleep(2)

    # Get the TEMPO_ATTESA from GIOT
    response = client_sock.recv(1024)

    TEMPO_ATTESA = float(response.decode())

    # Start the core loop
    while (True):
        # 1. Get the data from the sensors
        temp = on_temperatura(3, sensore.temperatura_min, sensore.temperatura_max)
        humidity = on_umidita(3, sensore.umidita_min, sensore.umidita_max)

        telemetria = Telemetria_istantanea(temperatura=temp, umidita=humidity, rilevazione=None)

        # 2. Send the data to the GIOT
        # 2.1. Create the instance of Invio_DC to prepare the message
        invio_dc = Invio_DC(sensore=sensore, dispositivo=dispositivo, telemetria=telemetria)

        # 2.2. Send the message to the GIOT
        client_sock.sendall(str(invio_dc.to_json()).encode())

        # 3. Sleep for TEMPO_ATTESA
        sleep(TEMPO_ATTESA)

    client_sock.close()

if __name == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("User interrupted the program.")
    except TimeoutError:
        print("The server took to long to accept the connection.")
    except Exception as e:
        print(e)
