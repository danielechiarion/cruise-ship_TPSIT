from misurazione import on_temperatura, on_umidita
import json
import time
import random
from pathlib import Path
import sys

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


def recoverDeviceStatus(path = DEVICESTATUS_PATH):
    """Funzione che legge da un file .json, se esistente,
    i dati dell'ultimo stato di attività del dispositivo, in
    modo da poter ripristinare il dispositivo in modo corretto. 
    Nel caso in cui il file non venga trovato alcuni contatori e variabili
    verranno resettate, come se il programma non fosse mai stato avviato in precedenza."""

    # controllare se il file esiste, 
    # altrimenti uscire dalla funzione e resettare le variabili di programma, se necessario
    if not Path.exists(path):
        return
    
    # se il file esiste aprirlo e leggere alcuni dati per poter settare il programma
    with open(path, "r") as file:
        try:
            params = json.load(file)
            Telemetria.LAST_ID = params['last_id']
        except FileNotFoundError:
            print("Errore: file di configurazione non trovato")
            raise
        except PermissionError:
            print("Errore: permessi insufficienti sul file di configurazione")
            raise
        except json.JSONDecodeError:
            print("Errore: file di configurazione JSON non valido")
            raise
        except Exception as e:
            print(e)

def saveDeviceStatus():
    """Funzione che salva i dati e la configurazione attuale del dispositivo 
    una volta che il programma viene arrestato"""

    global DEVICESTATUS_PATH # uso variabile globale
    # creazione oggetto device status
    device_status = {
        "last_id": Telemetria.LAST_ID
    }

    # salvataggio su file
    with open(DEVICESTATUS_PATH, "w") as file:
        try:
            json.dump(device_status, file)
        except PermissionError:
            print("Errore: permessi insufficienti sul file di configurazione")
            raise
        except json.JSONDecodeError:
            print("Errore: file di configurazione JSON non valido")
            raise
        except Exception as e:
            print(e)

def startSetup(path = CONFIGURATION_PATH):
    """
    Legge i parametri di configurazione dal file JSON
    """
    try:
        with open(path, "r") as file:
            params = json.load(file)
        return params
    except FileNotFoundError:
        print("Errore: file di configurazione non trovato")
        raise
    except PermissionError:
        print("Errore: permessi insufficienti sul file di configurazione")
        raise
    except json.JSONDecodeError:
        print("Errore: file di configurazione JSON non valido")
        raise
    except Exception as e:
        print(e)


def getTelemetryDevice(N_CABINE, N_PONTI, N_DECIMALI=0):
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

    dato_iot = Telemetria(ponte, cabina, temperatura, umidita) # definizione telemetria

    somma_temperatura += temperatura
    somma_umidita += umidita
    numero_misurazioni += 1

    return dato_iot


def saveTelemetry(dato, path = IOTDATA_PATH):
    """
    Salva il DatoIoT su file in append
    """
    try:
        with open(path, "a") as file:
            file.write(json.dumps(dato) + "\n")
    except IOError:
        print("Errore di scrittura sul file dati")


def calculateStats(n_decimali=0):
    """
    Calcola e stampa le statistiche finali
    """
    if numero_misurazioni == 0:
        print("Nessuna misurazione effettuata")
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
            dato = getTelemetryDevice(N_CABINE, N_PONTI, N_DECIMALI) # ottenimento dati da dispositivo
            # restituzione e salvataggio dati
            print(json.dumps(dato.to_json(), indent=4))
            saveTelemetry(dato.to_json())

            time.sleep(TEMPO_RILEVAZIONE) # attesa per nuova misurazione
    except KeyboardInterrupt:
        calculateStats(N_DECIMALI) # calcolo statistiche
        saveDeviceStatus() # salvataggio variabili ultimo stato attivo dispositivo
    except Exception as e: # per segnalare qualsiasi tipo di errore
        print(e)

if __name__ == "__main__":
    main()