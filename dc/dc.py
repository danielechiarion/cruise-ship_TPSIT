import socket
import json
from time import sleep
import os, sys

# Importo i moduli custom
sys.path.append("..") # aggiungo la directory superiore al path per importare i moduli

from modules.Sensore import Sensore
from modules.Dispositivo import Dispositivo_DC
from modules.Invio import Invio_DC
from modules.Telemetria import Telemetria_istantanea
from misurazione import on_temperatura, on_umidita # module to read data from the DHT11
import wifipico # module to use wifi connection

# Logger
from syslib.Logger import Logger
# determino cartella e percorso dei file
LOG_DIR = "logs"
try:
    os.mkdir(LOG_DIR)
except OSError:
    pass
LOG_FILE = LOG_DIR + "/dc.log"
logger = Logger(LOG_FILE)

# inserimento percorsi per i dati di configurazione
# utili al programma
CONFIG_PATH = "configurazionedc.json"
SERVER_PATH = "da.json"

def load_config():
    """Funzione per caricare i parametri di configurazione del dispositivo
    e delle risorse utili al funzionamento del programma"""

    if not CONFIG_PATH.exists():
        # TODO add log
        raise Exception("Config file doesn't exists. Try create the file and run the script again.")

    # Read the file if it exists
    with open(str(CONFIG_PATH), "r") as file:
        config = json.load(file)
        
    with open(str(SERVER_PATH), "r") as file:
        server = json.load(file)

    return config, server


def main():
    """Funzione principale del programma che gestisce
    l'intero ciclo di vita di un dispositivo DC per la ricezione dati da sensori
    e l'invio di questi ad un gateway GIOT"""

    global logger

    # first connect the device to the wifi, 
    # otherwise it won't be possible to send the data to the GIOT
    wifi_response, wifi_status = wifipico.main()
    if not wifi_response:
        logger.warning(f"Wifi connection failed with exit status {wifi_status}")
        exit(1)

    # load parameters
    params, server = load_config()

    # Create the device and sensor objects
    dispositivo = Dispositivo_DC(params["identita"], params["ponte"], params["cabina"])
    sensore = Sensore.from_json(params["sensore"], params['cablaggio'])
    logger.info(f"Created dispositivo: {dispositivo}")
    logger.info(f"Created sensor: {sensore}")

    # Establish a connection with the GIOT
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    if client_sock is None:
        raise Exception("Could not create the socket.")

    # Try to connect to the server with a timeout mechanism
    # Every time the connection fails the time increase exponentially
    incremental_number = 2
    for i in range(5):
        try: 
            client_sock.connect((server["IP"], server["porta"]))
            break
        except TimeoutError:
            if i >= 4:
                raise TimeoutError("The server took to long to accept the connection.")
            logger.warning("Connection timeout, retrying in two seconds")
            sleep(incremental_number**i)

    # Get the TEMPO_ATTESA from GIOT
    response = client_sock.recv(1024)

    TEMPO_ATTESA = float(response.decode())

    # Start the core loop
    while (True):
        # 1. Get the data from the sensors
        temp = on_temperatura(sensore.pin ,3, sensore.temperatura_minima, sensore.temperatura_massima)
        humidity = on_umidita(sensore.pin, 3, sensore.umidita_minima, sensore.umidita_massima)

        telemetria = Telemetria_istantanea(temperatura=temp, umidita=humidity, rilevazione=None)

        # 2. Send the data to the GIOT
        # 2.1. Create the instance of Invio_DC to prepare the message
        invio_dc = Invio_DC(sensore=sensore, dispositivo=dispositivo, telemetria=telemetria)

        # 2.2. Send the message to the GIOT
        client_sock.sendall(json.dumps(invio_dc.to_json()).encode())

        # 3. Sleep for TEMPO_ATTESA
        sleep(TEMPO_ATTESA)

    client_sock.close()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.error("User interrupted the program.")
        pass
    except TimeoutError:
        logger.error("The server took to long to accept the connection.")
        pass
    except Exception as e:
        logger.error(str(e))
        pass