import socket
import json
import sys
from pathlib import Path

# Determino come percorso di riferimento la root della repository
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

CONFIG_PATH: Path = BASE_DIR / "dc/configurazionedc.conf"

def load_config():
    if not CONFIG_PATH.exists():
        # TODO add log
        raise Exception("Config file doesn't exists. Try create the file and run the script again.")

    # Read the file if it exists
    with open(str(CONFIG_PATH), "r") as file:
        config = json.load(file)

    return config


def test():
    raise NotImplementedError("This func is used only for testing non in production")


def main():
    # load parameters
    params = load_config()

    CABINA = params["cabina"]
    PONTE = params["ponte"]

    T_MIN = params["sensore"]["tmin"]
    T_MAX = params["sensore"]["tmax"]
    U_MIN = params["sensore"]["umin"]
    U_MAX = params["sensore"]["umax"]

    # Establish a connection with the GIOT
    
    # Get the TEMPO_ATTESA from GIOT

    # Start the core loop
    # 1. Get the data from the sensors
    # 2. Send the data to the GIOT
    # 3. Sleep for TEMPO_ATTESA
    

