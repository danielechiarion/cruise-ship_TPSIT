import time, random, sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
print(f"BASE_DIR: {BASE_DIR}")

from modules.ThingsboardConfig import ThingsboardConfig
from syslib.Publisher import Publisher

if __name__ == "__main__":
    THINGSBOARD_CONFIG = ThingsboardConfig(
        ip="127.0.0.1",
        porta=1883,
        topic_telemetry="v1/devices/me/telemetry",
        keepalive=60,
        qos=1
    )

    # 1. Inserisci il token preso da ThingsBoard
    PUBS = [Publisher("1jeWWegnbVbh6dPEKONB", THINGSBOARD_CONFIG), Publisher("dUUkcpzliRzndoWuVE87", THINGSBOARD_CONFIG), Publisher("uPZ9dNLWHoNzdPZrwDZk", THINGSBOARD_CONFIG),
              Publisher("arWQ9M1qZUJVL5EuAnPs", THINGSBOARD_CONFIG), Publisher("ZzCtm0Os4f3aJz0SK6wy", THINGSBOARD_CONFIG), Publisher("PY4WmweG582dfAVqsfy7", THINGSBOARD_CONFIG),
              Publisher("CsRy8JtVzBlrbTudlX5T", THINGSBOARD_CONFIG), Publisher("X6r7ch0a5aaIklWBMFyy", THINGSBOARD_CONFIG), Publisher("2qx7FPGEZWKgbAksNzSw", THINGSBOARD_CONFIG)] # Questo token lo ha il dc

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
        for pub in PUBS:
            pub.disconnect()
