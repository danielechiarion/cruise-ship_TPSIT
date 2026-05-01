from threading import Thread
from logging import Logger
from collections.abc import Callable
import time, json
import socket

from modules.Invio import Invio_DC
from modules.Dispositivo import Dispositivo_DC



class ClientConnection:
    """
    This class handle a connection with a client.
    """
    def __init__(self, logger: Logger, conn: socket.socket, addr, tempo_rilevazione, first_send_data,rilevazioni_per_invio, aggregate_and_send: Callable[[int, float, float, Dispositivo_DC], None]):
        self.logger = logger
        self.conn = conn
        self.addr = addr
        self.tempo_rilevazione = tempo_rilevazione
        self.first_send_data = first_send_data
        self.rilevazioni_per_invio = rilevazioni_per_invio
        self.aggregate_and_send = aggregate_and_send

        self.somma_temperatura = 0.0
        self.somma_umidita = 0.0
        self.cont_rilevazioni = 0
        self.cont_invii = 0
        
        self.thread: Thread
        self.thread_running: bool
        
        self.create_thread()


    def create_thread(self) -> None:
        self.thread_running = True
        self.thread = Thread(
            name="ClientThread",
            target=self.mainloop,
            daemon=False
        )
        self.thread.start()


    def terminate(self) -> None:
        self.thread_running = False
        try:
            self.thread.join()
        except Exception as e:
            print(f"Thread failed to terminate.")
            self.logger.error(f"Thread failed to terminate.")


    def mainloop(self):
        # Invia al DC il TEMPO_RILEVAZIONE
        self.conn.sendall(str(self.tempo_rilevazione).encode())
        # Riceve dal DC la posizione da inviare al database
        posizione_dispositivo = json.loads(self.conn.recv(1024).decode())
        token_dispositivo = posizione_dispositivo.pop("access_token")
        self.first_send_data(token_dispositivo, posizione_dispositivo)
        
        try:
            while self.thread_running:
                # Riceve dati dal DC
                data = self.conn.recv(4096)
                if not data:
                    time.sleep(1)  # thread in pausa se nulla viene ricevuto

                # conto rilevazioni
                self.cont_rilevazioni += 1
                
                # Parsa il JSON ricevuto
                payload = json.loads(data.decode())
                
                # Estrae temperatura e umidità dal payload
                try:
                    invio_dc = Invio_DC.from_json(payload)
                    self.somma_temperatura += invio_dc.telemetria.temperatura
                    self.somma_umidita += invio_dc.telemetria.umidita
                except Exception:
                    # Fallback: estrazione manuale se Invio_DC.from_json non funziona
                    self.somma_temperatura += payload["osservazione"]["temperatura"]
                    self.somma_umidita += payload["osservazione"]["umidita"]
                
                # Stampa il dato ricevuto per debug
                print(f"[DA] Ricevuto da {self.addr}: temp={invio_dc.telemetria.temperatura:.2f}, hum={invio_dc.telemetria.umidita:.2f}")

                # Se è arrivato il limite di rilevazioni per invio,
                # procedere all'invio
                if self.cont_rilevazioni == self.rilevazioni_per_invio:
                    self.cont_invii += 1 # aggiornamento contatore invio
                    self.aggregate_and_send(self.cont_invii, self.somma_temperatura, self.somma_umidita, invio_dc.dispositivo)
                    # azzeramento contatori e somme
                    self.somma_temperatura = 0
                    self.somma_umidita = 0
                    self.cont_rilevazioni = 0

            # una volta terminata la connessione
            # indico quante rilevazioni sono state fatte per dispositivo
            print(f"Dal dispositivo {invio_dc.dispositivo} sono state inviate {self.cont_invii} rilevazioni medie")
            self.logger.info(f"Dal dispositivo {invio_dc.dispositivo} sono state inviate {self.cont_invii} rilevazioni medie")
        except json.JSONDecodeError:
            print(f"[DA] Errore: JSON malformato da {self.addr}")
            self.logger.error(f"[DA] Errore: JSON malformato da {self.addr}")
        except KeyError as e:
            print(f"[DA] Errore: Chiave mancante nel JSON: {e}")
            self.logger.error(f"[DA] Errore: Chiave mancante nel JSON: {e}")
        except Exception as e:
            print(f"[DA] Errore con {self.addr}: {e}")
            self.logger.error(f"[DA] Errore con {self.addr}: {e}")
        finally:
            self.conn.close()
            print(f"[DA] DC disconnesso: {self.addr}")
            self.logger.warning(f"[DA] DC disconnesso: {self.addr}")