import time, random
from Publisher import Publisher

if __name__ == "__main__":
    # 1. Inserisci il token preso da ThingsBoard
    PUBS = [Publisher("1jeWWegnbVbh6dPEKONB"), Publisher("dUUkcpzliRzndoWuVE87"), Publisher("uPZ9dNLWHoNzdPZrwDZk"),
              Publisher("arWQ9M1qZUJVL5EuAnPs"), Publisher("ZzCtm0Os4f3aJz0SK6wy"), Publisher("PY4WmweG582dfAVqsfy7"),
              Publisher("CsRy8JtVzBlrbTudlX5T"), Publisher("X6r7ch0a5aaIklWBMFyy"), Publisher("2qx7FPGEZWKgbAksNzSw")] # Questo token lo ha il dc

    # Diamo al client in background una frazione di secondo per stabilire la connessione
    time.sleep(3)

    try:
        while True:
            for pub in PUBS:
                dati_telemetria = {
                    "ts": float(str(time.time() * 1000)),
                    "values": {
                        "temperature": random.randint(10, 40),
                        "humidity": random.randint(10, 80),
                    }
                }

                response = pub.send(dati_telemetria)
                print(f"Response: {response}")

            time.sleep(1)
    except KeyboardInterrupt as e:
        # 5. Chiudi la connessione
        pub.disconnect()
