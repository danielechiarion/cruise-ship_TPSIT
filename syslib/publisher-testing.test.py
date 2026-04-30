import time, random
from Publisher import Publisher

if __name__ == "__main__":
    # 1. Inserisci il token preso da ThingsBoard
    TOKEN = "2qx7FPGEZWKgbAksNzSw" # Questo token lo ha il dc

    # 2. Inizializza il publisher
    pub = Publisher(access_token=TOKEN, broker_host="localhost")

    # Diamo al client in background una frazione di secondo per stabilire la connessione
    time.sleep(1)

    try:
        while True:
            # 3. Prepara il payload come dizionario Python (verrà convertito in JSON in automatico)
            dati_telemetria = {
                "ts": float(str(time.time() * 1000)),
                "values": {
                    "temperature": random.randint(10, 40),
                    "humidity": random.randint(10, 80),
                }
            }

            # 4. Invia i dati
            response = pub.send(dati_telemetria)
            print(f"Response: {response}")
            # Aspettiamo un attimo per assicurarci che il messaggio parta prima di chiudere
            time.sleep(1)
    except KeyboardInterrupt as e:
        # 5. Chiudi la connessione
        pub.disconnect()
