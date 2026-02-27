import socket
import json
import threading
import time
import sys
from pathlib import Path

import crypto  # modulo per cifratura simulata

# Logger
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

# Determina il percorso di riferimento come root della repository
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from modules.Invio import Invio_DC, Invio_DA  # per parsare i dati DC
from modules.Dispositivo import Dispositivo_DA, Dispositivo_DC
from modules.Telemetria import Telemetria_media
from syslib.ClientConnection import ClientConnection

# Percorsi file
CONFIG_PATH = BASE_DIR / "da" / "parametri.conf"
DATA_PATH = BASE_DIR / "iotp" / "iotdata.dbt"

# definizione costanti per le funzionalità di programma
# (per certe variabili conterranno già dei valori di default
# che potranno essere modificati al caricamento del file di configurazione)
SERVER_ADDRESS = "127.0.0.1"
SERVER_PORT = 8080
TEMPO_RILEVAZIONE = 5 # secondi
RILEVAZIONI_PER_INVIO = 5
DA_DEVICE = Dispositivo_DA("GIOT")
NUMERO_DECIMALI = 2

# definizione costanti per la gestione dei thread
MAX_THREAD = 10 # numero thread massimo (quindi connessioni) che il dispositivo può supportare

# flag per l'esecuzione dei thread
thread_running = True

def load_config():
    """Carica la configurazione da parametri.conf e le trasferisce
    alle variabili globali"""

    # importo le variabili globali per modificarle
    global TEMPO_RILEVAZIONE, RILEVAZIONI_PER_INVIO, NUMERO_DECIMALI
    global SERVER_ADDRESS, SERVER_PORT, DA_DEVICE

    if not CONFIG_PATH.exists():
        logger.error(f"Config file '{CONFIG_PATH}' non esiste.")
        raise FileNotFoundError(f"Config file '{CONFIG_PATH}' non esiste.")
    
    with open(CONFIG_PATH, "r") as file:
        file_content = json.load(file)

    # estraggo i valori delle seguenti chiavi
    # dal contenuto del file
    try:
        SERVER_ADDRESS = file_content['IP_SERVER']
        SERVER_PORT = file_content['PORTA_SERVER']
        TEMPO_RILEVAZIONE = file_content['TEMPO_RILEVAZIONE']
        NUMERO_DECIMALI = file_content['N_DECIMALI']
        # calcolo già ogni quante rilevazioni effettuare un invio
        RILEVAZIONI_PER_INVIO = int(file_content['TEMPO_INVIO']*60/TEMPO_RILEVAZIONE)
        DA_DEVICE = Dispositivo_DA(file_content['IDENTITA_GIOT'])
    except Exception as e:
        logger.error(f"Errore nel recupero dei parametri di configurazione del server: {e}")
        raise Exception(f"Errore nel recupero dei parametri di configurazione del server: {e}")


def save_to_file(data_criptato:str):
    """Salva il dato cifrato nel file iotdata.dbt"""
    global DATA_PATH
    file_path = Path(DATA_PATH)
    file_path.parent.mkdir(parents=True, exist_ok=True) # crea anche la cartella se non esiste

    with file_path.open("a") as file:
        file.write(data_criptato + "\n")

def aggregate_and_send(numero_invio:int, somma_temperatura:float, somma_umidita:float, dc:Dispositivo_DC):
    """Calcola medie e invia alla IoTPlatform ogni TEMPO_INVIO minuti"""
    
    global NUMERO_DECIMALI, RILEVAZIONI_PER_INVIO
    global DA_DEVICE 
    
    # calcolo temperatura e umidita media e
    # istanziazione oggetto telemetria
    temperatura_media = round(somma_temperatura / RILEVAZIONI_PER_INVIO, NUMERO_DECIMALI)
    umidita_media = round(somma_umidita / RILEVAZIONI_PER_INVIO, NUMERO_DECIMALI)
    telemetria_media = Telemetria_media(temperatura_media, umidita_media)

    # istanziazione oggetto della classe per invio
    dato_iot = Invio_DA(numero_invio, dc, DA_DEVICE, telemetria_media)
    # Converte in stringa JSON
    dato_json = json.dumps(dato_iot.to_json())
    # Cifra il dato (simulazione)
    dato_criptato = crypto.criptazione(dato_json)
    
    # Salva nel file (simula invio a IoTPlatform)
    save_to_file(dato_criptato)
    
    # Stampa i dati inviati per debug
    print(f"\n[DA] Invio #{numero_invio} alla IoTPlatform:")
    print(f"Rilevazioni: {RILEVAZIONI_PER_INVIO}")
    print(f"Medie: temp={temperatura_media}, umid={umidita_media}")
    print(f"Dato cifrato salvato in {DATA_PATH}\n")


def handle_dc_connection(conn:socket.socket, addr:tuple):
    """Gestisce una connessione con un DC per il raccoglimento dati"""
    print(f"[DA] Connessione accettata da DC: {addr}")

    global TEMPO_RILEVAZIONE, RILEVAZIONI_PER_INVIO
    global thread_running

    # inizializzazione variabili per il programma
    somma_temperatura = 0.0
    somma_umidita = 0.0
    cont_rilevazioni = 0
    cont_invii = 0
    
    
    # Invia al DC il TEMPO_RILEVAZIONE
    conn.sendall(str(TEMPO_RILEVAZIONE).encode())
    
    try:
        while thread_running:
            # Riceve dati dal DC
            data = conn.recv(4096)
            if not data:
                time.sleep(1)  # thread in pausa se nulla viene ricevuto

            # conto rilevazioni
            cont_rilevazioni += 1
            
            # Parsa il JSON ricevuto
            payload = json.loads(data.decode())
            
            # Estrae temperatura e umidità dal payload
            try:
                invio_dc = Invio_DC.from_json(payload)
                somma_temperatura += invio_dc.telemetria.temperatura
                somma_umidita += invio_dc.telemetria.umidita
            except Exception:
                # Fallback: estrazione manuale se Invio_DC.from_json non funziona
                somma_temperatura += payload["osservazione"]["temperatura"]
                somma_umidita += payload["osservazione"]["umidita"]
            
            # Stampa il dato ricevuto per debug
            print(f"[DA] Ricevuto da {addr}: temp={invio_dc.telemetria.temperatura:.2f}, hum={invio_dc.telemetria.umidita:.2f}")

            # Se è arrivato il limite di rilevazioni per invio,
            # procedere all'invio
            if cont_rilevazioni == RILEVAZIONI_PER_INVIO:
                cont_invii += 1 # aggiornamento contatore invio
                aggregate_and_send(cont_invii, somma_temperatura, somma_umidita, invio_dc.dispositivo)
                # azzeramento contatori e somme
                somma_temperatura = 0
                somma_umidita = 0
                cont_rilevazioni = 0

        # una volta terminata la connessione
        # indico quante rilevazioni sono state fatte per dispositivo
        print(f"Dal dispositivo {invio_dc.dispositivo} sono state inviate {cont_invii} rilevazioni medie")
        logger.info(f"Dal dispositivo {invio_dc.dispositivo} sono state inviate {cont_invii} rilevazioni medie")
    except json.JSONDecodeError:
        print(f"[DA] Errore: JSON malformato da {addr}")
        logger.error(f"[DA] Errore: JSON malformato da {addr}")
    except KeyError as e:
        print(f"[DA] Errore: Chiave mancante nel JSON: {e}")
        logger.error(f"[DA] Errore: Chiave mancante nel JSON: {e}")
    except Exception as e:
        print(f"[DA] Errore con {addr}: {e}")
        logger.error(f"[DA] Errore con {addr}: {e}")
    finally:
        conn.close()
        print(f"[DA] DC disconnesso: {addr}")
        logger.warning(f"[DA] DC disconnesso: {addr}")

def main():
    """Funzione principale"""
    global MAX_THREAD # importazione variabile globale per numero massimo di thread
    global thread_running

    load_config() # recupero dati di configurazione del server

    # importazioni variabili globali una volta modificate
    global SERVER_ADDRESS, SERVER_PORT, DA_DEVICE
    global NUMERO_DECIMALI, TEMPO_RILEVAZIONE, RILEVAZIONI_PER_INVIO
    
    open_threads: list[ClientConnection] = []

    # Crea socket server
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((SERVER_ADDRESS, SERVER_PORT))
    server.listen(5)  # massimo 5 connessioni in coda
    
    print(f"[DA] Gateway IoT in ascolto su {SERVER_ADDRESS}:{SERVER_PORT}")
    print(f"[DA] TEMPO_RILEVAZIONE: {TEMPO_RILEVAZIONE}s")
    print(f"[DA] RILEVAZIONI PER INVIO: {RILEVAZIONI_PER_INVIO}")
    print(f"[DA] N_DECIMALI: {NUMERO_DECIMALI}")
    print(f"[DA] IDENTITA: {DA_DEVICE.identita}")
    print("[DA] Premere CTRL+C per terminare\n")
    
    try:
        while True:
            # Accetta connessioni in entrata
            conn, addr = server.accept()
            
            # Crea thread per gestire questa connessione
            # controllando che non superi il numero massimo di thread stabilito
            print(f"Active count: {threading.active_count()}")
            if threading.active_count() < MAX_THREAD:
                # client_thread = threading.Thread(
                #     target=handle_dc_connection,
                #     args=(conn, addr),
                #     daemon=False
                # )
                # client_thread.start()
                new_client_connection = ClientConnection(
                    logger=logger,
                    conn=conn,
                    addr=addr,
                    tempo_rilevazione=TEMPO_RILEVAZIONE,
                    rilevazioni_per_invio=RILEVAZIONI_PER_INVIO,
                    aggregate_and_send=aggregate_and_send
                )
                open_threads.append(new_client_connection)
    except KeyboardInterrupt:
        thread_running = False
        print("\n[DA] CTRL+C ricevuto. Terminazione...")
        logger.info("[DA] CTRL+C ricevuto. Terminazione...")
    finally:
        server.close()
        print("[DA] Server chiuso.")
        logger.info("[DA] Server chiuso.")

if __name__ == "__main__":
    main()
