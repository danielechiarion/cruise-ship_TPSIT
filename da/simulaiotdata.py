from misurazione import on_temperatura, on_umidita
import json
import time
import random
from pathlib import Path
import sys

# determino il logging per il file
import logging
from logging.handlers import TimedRotatingFileHandler
# determino cartella e percorso dei file
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True) # creo la cartella se non esistente
LOG_FILE = LOG_DIR / "giot.log"
# configurazione logger
logger = logging.getLogger("GIOT_logger")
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


# determino come percorso di riferimento la root della repository
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from modules.Telemetria import Telemetria

# configurazione percorsi di file utili al programma
CONFIGURATION_PATH = BASE_DIR / "da/parametri.conf"
IOTDATA_PATH = BASE_DIR / "iotp/iotdata.dbt"
DEVICESTATUS_PATH = BASE_DIR / "da/device-status.json"

# definizione contatori per statistiche programma
somma_temperatura = 0.0
somma_umidita = 0.0
numero_misurazioni = 0


def recoverDeviceStatus(path:str|Path = DEVICESTATUS_PATH):
    """Funzione che legge da un file .json, se esistente,
    i dati dell'ultimo stato di attività del dispositivo, in
    modo da poter ripristinare il dispositivo in modo corretto. 
    Nel caso in cui il file non venga trovato alcuni contatori e variabili
    verranno resettate, come se il programma non fosse mai 
    stato avviato in precedenza."""

    # controllare se il file esiste, 
    # altrimenti uscire dalla funzione 
    # e resettare le variabili di programma, se necessario
    if not Path.exists(path):
        logger.warning("Restarting GIOT with default variables")
        return
    
    # se il file esiste aprirlo e leggere alcuni dati 
    # per poter settare il programma
    with open(path, "r") as file:
        try:
            params = json.load(file)
            Telemetria.LAST_ID = params['last_id']
        except FileNotFoundError:
            print(f"Errore: file {path} non trovato")
            logger.error(f"Configuration file {path} not found")
            raise
        except PermissionError:
            print(f"Errore: permessi insufficienti sul file {path}")
            logger.error(f"Unsufficient permission on the file {path}")
            raise
        except json.JSONDecodeError:
            print("Errore: file {path} JSON non valido")
            logger.error(f"Invalid JSON format on the file {path}")
            raise
        except Exception as e:
            print(e)
            logger.error(e)

def saveDeviceStatus(path:str|Path = DEVICESTATUS_PATH):
    """Funzione che salva i dati e la configurazione attuale del dispositivo 
    una volta che il programma viene arrestato"""

    # creazione oggetto device status
    device_status = {
        "last_id": Telemetria.LAST_ID
    }

    # salvataggio su file
    with open(DEVICESTATUS_PATH, "w") as file:
        try:
            json.dump(device_status, file)
        except PermissionError:
            print(f"Errore: permessi insufficienti sul file {path}")
            logger.error(f"Unsufficient permission on the file {path}")
            raise
        except json.JSONDecodeError:
            print("Errore: file {path} JSON non valido")
            logger.error(f"Invalid JSON format on the file {path}")
            raise
        except Exception as e:
            print(e)
            logger.error(e)

def startSetup(path:str|Path = CONFIGURATION_PATH):
    """
    Legge i parametri di configurazione dal file JSON
    """
    try:
        with open(path, "r") as file:
            params = json.load(file)
        return params
    except FileNotFoundError:
        print("Errore: file di configurazione non trovato")
        logger.error(f"Configuration file {path} not found")
        raise
    except PermissionError:
        print("Errore: permessi insufficienti sul file di configurazione")
        logger.error(f"Unsufficient permission on the file {path}")
        raise
    except json.JSONDecodeError:
        print("Errore: file di configurazione JSON non valido")
        logger.error(f"Invalid JSON format on the file {path}")
        raise
    except Exception as e:
        print(e)
        logger.error(e)

def getTelemetryDevice(N_CABINE:int, N_PONTI:int, N_DECIMALI:int = 0):
    """
    Genera un DatoIoT simulation
    """
    global somma_temperatura, somma_umidita, numero_misurazioni

    # ascolto temperatura e umidità dal dispositivo
    temperatura = on_temperatura(N_DECIMALI)
    umidita = on_umidita(N_DECIMALI)
    # selezione cabina e ponte (casuale in questo caso),
    # altrimenti verrebbe comunicato in fase di comunicazione con i sensori
    cabina = random.randint(1, N_CABINE)
    ponte = random.randint(1, N_PONTI)

    # definizione telemetria
    dato_iot = Telemetria(ponte, cabina, temperatura, umidita)

    somma_temperatura += temperatura
    somma_umidita += umidita
    numero_misurazioni += 1

    return dato_iot


def saveTelemetry(dato:dict, path:str|Path = IOTDATA_PATH):
    """
    Salva il DatoIoT su file in append
    """
    try:
        with open(path, "a") as file:
            file.write(json.dumps(dato) + "\n")
    except IOError:
        print("Errore di scrittura sul file dati")
        logger.error(f"Writing error on data file {path}")


def calculateStats(n_decimali:int = 0):
    """
    Calcola e stampa le statistiche finali
    """
    if numero_misurazioni == 0:
        print("Nessuna misurazione effettuata")
        logger.warning("No measure gathered")
        return

    media_temp = round(somma_temperatura / numero_misurazioni, n_decimali)
    media_umid = round(somma_umidita / numero_misurazioni, n_decimali)

    print("Numero rilevazioni:", numero_misurazioni)
    print("Temperatura media:", media_temp, "°C")
    print("Umidità media:", media_umid, "%")


def main():
    """
    Avvia la simulazione IoT e gestisce il ciclo di rilevazione
    """
    params = startSetup() # lettura setup dispositivo
    recoverDeviceStatus() # recupero ultimo stato di attività del dispositivo

    # utilizzo di costanti per il setup del programma
    TEMPO_RILEVAZIONE = params["TEMPO_RILEVAZIONE"]
    N_CABINE = params["N_CABINE"]
    N_PONTI = params["N_PONTI"]
    N_DECIMALI = params["N_DECIMALI"]

    try:
        while True:
            # ottenimento dati da dispositivo
            dato = getTelemetryDevice(N_CABINE, N_PONTI, N_DECIMALI)
            # restituzione e salvataggio dati
            print(json.dumps(dato.to_json(), indent=4))
            saveTelemetry(dato.to_json())

            time.sleep(TEMPO_RILEVAZIONE) # attesa per nuova misurazione
    except KeyboardInterrupt:
        calculateStats(N_DECIMALI) # calcolo statistiche
        # salvataggio variabili ultimo stato attivo dispositivo
        saveDeviceStatus()
    except Exception as e: # per segnalare qualsiasi tipo di errore
        print(e)

if __name__ == "__main__":
    main()