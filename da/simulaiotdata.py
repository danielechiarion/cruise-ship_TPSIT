from misurazione import on_temperatura, on_umidita
import json
import time
import random
from pathlib import Path

# determino come percorso di riferimento la root della repository
BASE_DIR = Path(__file__).resolve().parent

from modules import Telemetria

CONFIGURATION_PATH = BASE_DIR / "da/parametri.conf"
IOTDATA_PATH = BASE_DIR / "iotp/iotdata.dbt"
DEVICESTATUS_PATH = BASE_DIR / "da/device-status.json"
N_DECIMALI = 2


somma_temperatura = 0.0
somma_umidita = 0.0
numero_misurazioni = 0
rilevazione_id = 0


def startSetup(path):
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


def getTelemetryDevice(N_CABINE, N_PONTI):
    """
    Genera un DatoIoT simulato
    """
    global somma_temperatura, somma_umidita, numero_misurazioni, rilevazione_id

    temperatura = on_temperatura(N_DECIMALI)
    umidita = on_umidita(N_DECIMALI)

    cabina = random.randint(1, N_CABINE)
    ponte = random.randint(1, N_PONTI)

    rilevazione_id += 1

    dato_iot = {
        "cabina": cabina,
        "ponte": ponte,
        "rilevazione": rilevazione_id,
        "dataeora": time.time(),
        "temperatura": temperatura,
        "umidita": umidita
    }

    somma_temperatura += temperatura
    somma_umidita += umidita
    numero_misurazioni += 1

    return dato_iot


def saveTelemetry(path, dato):
    """
    Salva il DatoIoT su file in append
    """
    try:
        with open(path, "a") as file:
            file.write(json.dumps(dato) + "\n")
    except IOError:
        print("Errore di scrittura sul file dati")


def calculateStats():
    """
    Calcola e stampa le statistiche finali
    """
    if numero_misurazioni == 0:
        print("Nessuna misurazione effettuata")
        return

    media_temp = round(somma_temperatura / numero_misurazioni, N_DECIMALI)
    media_umid = round(somma_umidita / numero_misurazioni, N_DECIMALI)

    print("Numero rilevazioni:", numero_misurazioni)
    print("Temperatura media:", media_temp)
    print("Umidità media:", media_umid)


def main():
    """
    Avvia la simulazione IoT e gestisce il ciclo di rilevazione
    """
    params = startSetup(CONFIGURATION_PATH)

    TEMPO_RILEVAZIONE = params["TEMPO_RILEVAZIONE"]
    N_CABINE = params["N_CABINE"]
    N_PONTI = params["N_PONTI"]

    try:
        while True:
            dato = getTelemetryDevice(N_CABINE, N_PONTI)
            print(json.dumps(dato, indent=4))
            saveTelemetry(IOTDATA_PATH, dato)
            time.sleep(TEMPO_RILEVAZIONE)

    except KeyboardInterrupt:
        calculateStats()


if __name__ == "__main__":
    main()