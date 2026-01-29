import socket
import json
from pathlib import Path
import sys

import crypto
from modules.Invio import Invio_DC

# Determino come percorso di riferimento la root della repository
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
CONFIG_PATH = BASE_DIR / "parametri.conf"

def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Config file '{CONFIG_PATH}' does not exist.")

    with open(CONFIG_PATH, "r") as file:
        config = json.load(file)
    return config

def main():
    config = load_config()

    host = config["IP_SERVER"]
    port = config["PORTA_SERVER"]

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen()
    print(f"Server listening on {host}:{port}...")

    #crea thread per ogni connessione 
    
    conn, addr = server.accept()
    print(f"Connection from {addr}")

    data = conn.recv(4096)
    payload = json.loads(data)

    invio = Invio_DC.from_json(payload)
    print(invio.to_json())

    conn.close()

if __name__ == "__main__":
    main()