import socket
import json
import sys
from time import sleep
from pathlib import Path

# Logger
import logging
from logging.handlers import TimedRotatingFileHandler
# determino cartella e percorso dei file
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True) # creo la cartella se non esistente
LOG_FILE = LOG_DIR / "dc.log"
# configurazione logger
logger = logging.getLogger("DC_logger")
logger.setLevel(logging.DEBUG) # ammette tutti i livelli di logging
# configuro handler in modo tale che crei un file diverso
# per ogni giorno e che dopo N giorni (7) questi vengano eliminati
# così è possibile vedere l'operatività di un dispositivo ogni singola giornata
# senza evitare accumuli di log all'infinito
handler = TimedRotatingFileHandler(
    filename=LOG_FILE,
    when="midnight", # cambio file a mezzanotte
    interval=1, # intervallo di un giorno
    backupCount=7, # tieni traccia degli ultimi sette log
    encoding='utf-8'
)
# configurazione formatter per il logger
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

# Determino come percorso di riferimento la root della repository
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

# Importo i moduli custom
from misurazione import on_temperatura, on_umidita
import wifipico # module to use wifi connection
from modules.Sensore import Sensore
from modules.Dispositivo import Dispositivo_DC
from modules.Invio import Invio_DC
from modules.Telemetria import Telemetria_istantanea

CONFIG_PATH: Path = BASE_DIR / "dc/configurazionedc.json"
SERVER_PATH: Path = BASE_DIR / "dc/da.json"

def load_config():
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
    # load parameters
    params, server = load_config()

    # Create the device and sensor objects
    dispositivo = Dispositivo_DC(params["identita"], params["ponte"], params["cabina"])
    sensore = Sensore.from_json(params["sensore"])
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
    logger.info(f"Get TEMPO_ATTESA: {TEMPO_ATTESA}")

    # Start the core loop
    while (True):
        # 1. Get the data from the sensors
        temp = on_temperatura(sensore.pin ,3, sensore.temperatura_minima, sensore.temperatura_massima)
        humidity = on_umidita(sensore.pin, 3, sensore.umidita_minima, sensore.umidita_massima)

        telemetria = Telemetria_istantanea(temperatura=temp, umidita=humidity, rilevazione=None)
        logger.info(f"Get telemetria: {telemetria.to_json()}")

        # 2. Send the data to the GIOT
        # 2.1. Create the instance of Invio_DC to prepare the message
        invio_dc = Invio_DC(sensore=sensore, dispositivo=dispositivo, telemetria=telemetria)
        logger.info(f"Create the message: {invio_dc.to_json()}")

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
    except TimeoutError:
        logger.error("The server took to long to accept the connection.")
    except Exception as e:
        logger.error(str(e))
