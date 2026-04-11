import paho.mqtt.client as mqtt_client
import time
from pathlib import Path
import json

from crypto import decriptazione

# definizione variabili globali
# nome del file di configurazioner
CONFIG_PATH = "iotp.json"
# dati del broker MQTT
BROKER_HOSTNAME = ""
BROKER_PORT = ""
TOPIC = ""
QOS = 0 # (Quality of Service) con 0 il messaggio non ha garanzie di ricezione
KEEPALIVE = 60 # intervallo massimo di comunicazione con il broker
# informazioni del file di salvataggio delle telemetrie
FILE_NAME = "iotdata.json"
FILE_MODE = "a"

# Logger
import logging
from logging.handlers import TimedRotatingFileHandler
# determino cartella e percorso dei file
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True) # creo la cartella se non esistente
LOG_FILE = LOG_DIR / "archive.log"
# configurazione logger
logger = logging.getLogger("archive_logger")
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


def load_config():
    """Carica la configurazione da parametri.conf e le trasferisce
    alle variabili globali"""

    # importo le variabili globali per modificarle
    global BROKER_HOSTNAME, BROKER_PORT, TOPIC
    global FILE_NAME, FILE_MODE

    if not Path(CONFIG_PATH).exists():
        logger.error(f"Config file '{CONFIG_PATH}' non esiste.")
        raise FileNotFoundError(f"Config file '{CONFIG_PATH}' non esiste.")
    
    with open(CONFIG_PATH, "r") as file:
        file_content = json.load(file)

    # estraggo i valori delle seguenti chiavi
    # dal contenuto del file
    try:
        BROKER_HOSTNAME = file_content['broker']['host']
        BROKER_PORT = file_content['broker']['port']
        TOPIC = file_content['topic']
        FILE_NAME = file_content['dbfile']['file']
        FILE_MODE = file_content['dbfile']['modo']
    except Exception as e:
        logger.error(f"Errore nel recupero dei parametri di configurazione del server: {e}")
        raise Exception(f"Errore nel recupero dei parametri di configurazione del server: {e}")
    
    
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print ("debug")
        print("Topic subscriber:",TOPIC,"- con QOS:", QOS)
        print("Connesso a MQTT Broker", BROKER_HOSTNAME,":",BROKER_PORT)
        print()
        client.subscribe(TOPIC,QOS)
    else:
        print("Connessione fallita, return code %d\n", reason_code)
    
def on_message(client, userdata, msg):
    """Funzione che gestisce le azioni da compiere
    nel momento della ricezione del messaggio"""

    # ricezione dati e decrittografia
    print(f"Dato ricevuto: {decriptazione(msg.payload)}\n") 
    data = json.loads(decriptazione(msg.payload))
    
    # salvataggio dati nel file
    file_path = Path(FILE_NAME)
    file_path.parent.mkdir(parents=True, exist_ok=True) # crea anche la cartella se non esiste
    with file_path.open(FILE_MODE) as file:
        file.write(json.dumps(data))
        file.write("\n") # add newline after each record for better readability

def on_subscribe(client, userdata, mid, reason_code_list, properties):
    if reason_code_list[0].is_failure:
        print(f"Sottoscrizione fallita: {reason_code_list[0]}")
        logger.error(f"Sottoscrizione fallita: {reason_code_list[0]}")
    else:
        print(f"Sottoscritto con successo! QOS: {reason_code_list[0]}")
        logger.info(f"Sottoscritto con successo!")


def main():
    """Funzione principale per l'esecuzione
    del subscriber al broker MQTT che salva i dati sul database"""
    
    load_config() # load configuration
    print("Avvio subscriber...\n")

    # create the subscriber instance suitable for this version
    subscriber = mqtt_client.Client(callback_api_version=mqtt_client.CallbackAPIVersion.VERSION2)
    # passaggio delle funzioni di connessione e 
    # ricezione dei messaggi
    subscriber.on_connect = on_connect
    subscriber.on_message = on_message
    subscriber.on_subscribe = on_subscribe

    subscriber.connect(BROKER_HOSTNAME, BROKER_PORT, KEEPALIVE) # connessione al server MQTT
    print(f"Connesso al server  {BROKER_HOSTNAME}:{BROKER_PORT}")
    logger.info(f"Connesso al server  {BROKER_HOSTNAME}:{BROKER_PORT}")

    try:
        subscriber.loop_forever() # avvio del loop di ricezione
    except KeyboardInterrupt:
        logger.info("Stop subscriber manually")
        print("Stop subscriber")
        subscriber.disconnect() # disconnessione
    except Exception as e:
        print(f"Errore durante il loop del subscriber: {e}")
        logger.fatal(f"Errore durante il loop del subscriber: {e}")

if __name__ == "__main__":
    main()