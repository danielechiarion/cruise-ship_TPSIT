import socket
import json
import threading
import time
from datetime import datetime
import sys
from pathlib import Path
import crypto  # modulo per cifratura simulata

# Determina il percorso di riferimento come root della repository
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from modules.Invio import Invio_DC  # per parsare i dati DC

# Percorsi file
CONFIG_PATH = BASE_DIR / "da" / "parametri.conf"
DATA_PATH = BASE_DIR / "iotdata.dbt"

# Accumulatori per le medie
temperatures = []  # lista di temperature ricevute
humidities = []    # lista di umidità ricevute

# Lock per evitare race condition quando più thread DC
# aggiornano simultaneamente le liste temperatures e humidities
accumulator_lock = threading.Lock()

send_counter = 1  # contatore per invionumero

def load_config():
    """Carica la configurazione da parametri.conf"""
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Config file '{CONFIG_PATH}' non esiste.")
    
    with open(CONFIG_PATH, "r") as file:
        return json.load(file)

def save_to_file(data_criptato):
    """Salva il dato cifrato nel file iotdata.dbt"""
    with open(DATA_PATH, "a") as file:
        file.write(data_criptato + "\n")

def aggregate_and_send(config):
    """Calcola medie e invia alla IoTPlatform ogni TEMPO_INVIO minuti"""
    global send_counter, temperatures, humidities
    
    while True:
        # Aspetta TEMPO_INVIO minuti (convertito in secondi)
        time.sleep(config["TEMPO_INVIO"] * 60)
        
        with accumulator_lock:
            if not temperatures:  # se non ci sono dati
                continue
            
            # Calcola medie
            n_decimali = config["N_DECIMALI"]
            temp_avg = round(sum(temperatures) / len(temperatures), n_decimali)
            hum_avg = round(sum(humidities) / len(humidities), n_decimali)
            num_rilevazioni = len(temperatures)
            
            # Costruisco manualmente il JSON perchè il modulo del daniel non è compatibile con più dc,da discutere
            dato_iot = {
                "identita": config["IDENTITA_GIOT"],
                "invionumero": send_counter,
                "dataelaborazione": datetime.now().isoformat(),
                "numero_rilevazioni": num_rilevazioni,
                "media_temperatura": temp_avg,
                "media_umidita": hum_avg
            }
            
            # Converte in stringa JSON
            dato_json = json.dumps(dato_iot)
            
            # Cifra il dato (simulazione)
            dato_criptato = crypto.criptazione(dato_json)
            
            # Salva nel file (simula invio a IoTPlatform)
            save_to_file(dato_criptato)
            
            # Stampa i dati inviati per debug
            print(f"\n[DA] Invio #{send_counter} alla IoTPlatform:")
            print(f"Rilevazioni: {num_rilevazioni}")
            print(f"Medie: temp={temp_avg}, umid={hum_avg}")
            print(f"Dato cifrato salvato in {DATA_PATH}\n")
            
            # Resetta gli accumulatori per il prossimo periodo
            temperatures.clear()
            humidities.clear()
            send_counter += 1

def handle_dc_connection(conn, addr, tempo_rilevazione):
    """Gestisce una connessione da un DC"""
    print(f"[DA] Connessione accettata da DC: {addr}")
    
    # Invia al DC il TEMPO_RILEVAZIONE
    conn.sendall(str(tempo_rilevazione).encode())
    
    try:
        while True:
            # Riceve dati dal DC
            data = conn.recv(4096)
            if not data:
                break  # connessione chiusa
            
            # Parsa il JSON ricevuto
            payload = json.loads(data.decode())
            
            # Estrae temperatura e umidità dal payload
            try:
                invio_dc = Invio_DC.from_json(payload)
                temp = invio_dc.telemetria.temperatura
                hum = invio_dc.telemetria.umidita
            except:
                # Fallback: estrazione manuale se Invio_DC.from_json non funziona
                temp = payload["osservazione"]["temperatura"]
                hum = payload["osservazione"]["umidita"]
            
            # Aggiunge agli accumulatori (protetto da lock)
            with accumulator_lock:
                temperatures.append(temp)
                humidities.append(hum)
            
            # Stampa il dato ricevuto per debug
            print(f"[DA] Ricevuto da {addr}: temp={temp:.2f}, hum={hum:.2f}")
            
    except json.JSONDecodeError:
        print(f"[DA] Errore: JSON malformato da {addr}")
    except KeyError as e:
        print(f"[DA] Errore: Chiave mancante nel JSON: {e}")
    except Exception as e:
        print(f"[DA] Errore con {addr}: {e}")
    finally:
        conn.close()
        print(f"[DA] DC disconnesso: {addr}")

def main():
    """Funzione principale"""
    # Carica configurazione
    config = load_config()
    
    # Estrae parametri
    host = config["IP_SERVER"]
    port = config["PORTA_SERVER"]
    tempo_rilevazione = config["TEMPO_RILEVAZIONE"]
    
    # Avvia thread per l'invio periodico
    sender_thread = threading.Thread(
        target=aggregate_and_send, 
        args=(config,), 
        daemon=True
    )
    sender_thread.start()
    
    # Crea socket server
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(5)  # massimo 5 connessioni in coda
    
    print(f"[DA] Gateway IoT in ascolto su {host}:{port}")
    print(f"[DA] TEMPO_RILEVAZIONE: {tempo_rilevazione}s")
    print(f"[DA] TEMPO_INVIO: {config['TEMPO_INVIO']}min")
    print(f"[DA] N_DECIMALI: {config['N_DECIMALI']}")
    print(f"[DA] IDENTITA: {config['IDENTITA_GIOT']}")
    print("[DA] Premere CTRL+C per terminare\n")
    
    try:
        while True:
            # Accetta connessioni in entrata
            conn, addr = server.accept()
            
            # Crea thread per gestire questa connessione
            client_thread = threading.Thread(
                target=handle_dc_connection,
                args=(conn, addr, tempo_rilevazione),
                daemon=True
            )
            client_thread.start()
            
    except KeyboardInterrupt:
        print("\n[DA] CTRL+C ricevuto. Terminazione...")
    finally:
        server.close()
        print("[DA] Server chiuso.")

if __name__ == "__main__":
    main()