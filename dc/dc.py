import socket
import json
from time import sleep
import os, sys

from machine import Pin
import time

# Importo i moduli custom
sys.path.append("..") # aggiungo la directory superiore al path per importare i moduli

from modules.Sensore import Sensore
from modules.Dispositivo import Dispositivo_DC
from modules.Invio import Invio_DC
from modules.Telemetria import Telemetria_istantanea
from dc.misurazione import on_temperatura, on_umidita # module to read data from the DHT11
import dc.wifipico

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
CONFIG_PATH = "dc/configurazionedc.json"
SERVER_PATH = "dc/da.json"

def load_config():
    """Funzione per caricare i parametri di configurazione del dispositivo
    e delle risorse utili al funzionamento del programma"""

    try:
        os.stat(CONFIG_PATH)
    except OSError:
        logger.error("Config file doesn't exists. Try create the file and run the script again")
        raise Exception("Config file doesn't exists. Try create the file and run the script again.")

    # Read the file if it exists
    with open(str(CONFIG_PATH), "r") as file:
        config = json.load(file)
        
    with open(str(SERVER_PATH), "r") as file:
        server = json.load(file)

    return config, server

def server_connection_blink():
    """Funzione per eseguire il blink per indicare la connessione
    con il server.
    In questo caso fa tre blink ogni comunicazione"""
    led = Pin("LED", Pin.OUT)
    
    for i in range(3):
        led.on()
        time.sleep(.2)
        led.off()
        time.sleep(.2)

def main():
    """Funzione principale del programma che gestisce
    l'intero ciclo di vita di un dispositivo DC per la ricezione dati da sensori
    e l'invio di questi ad un gateway GIOT"""

    global logger

    # first connect the device to the wifi, 
    # otherwise it won't be possible to send the data to the GIOT
    wifi_response, wifi_status = dc.wifipico.main()
    if not wifi_response:
        logger.warning(f"Wifi connection failed with exit status {wifi_status}")
        exit(1)

    # load parameters
    params, server = load_config()

    # Create the device and sensor objects
    dispositivo = Dispositivo_DC(params["identita"], params["ponte"], params["cabina"], params["tok"])
    sensore = Sensore.from_json(params["sensore"], params['cablaggio'])
    logger.info(f"Created dispositivo: {dispositivo}")
    logger.info(f"Created sensor: {sensore}")

    # Try to connect to the server with a timeout mechanism
    # Every time the connection fails the time increase exponentially
    incremental_number = 2
    for i in range(5):
        try:
            # Establish a connection with the GIOT
            client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            if client_sock is None:
                raise Exception("Could not create the socket.")
            
            client_sock.connect((server["IP"], server["porta"]))
            break
        except Exception as e:
            if i >= 4:
                raise Exception(e)
            logger.warning("Connection timeout, retrying in two seconds")
            sleep(incremental_number**i)

    # Get the TEMPO_ATTESA from GIOT
    response = client_sock.recv(1024)
    TEMPO_ATTESA = float(response.decode())

    # then send the position to the DA, 
    # in order to save it into the database
    client_sock.sendall(json.dumps(dispositivo.get_posizione()).encode())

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
        server_connection_blink()

        # 3. Sleep for TEMPO_ATTESA
        sleep(TEMPO_ATTESA)

    client_sock.close()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.error("User interrupted the program.")
        pass
    except Exception as e:
        print(e)
        logger.error(str(e))
        pass
