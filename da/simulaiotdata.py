# Simulazione
# gateway IOT
# boh aiuto

from misurazione import on_temperatura, on_umidita

def loadParams(path):
    """
    load the params from path
    """
    
    with open(path, "r") as file:
        params = json.load(file)

    return params


CONFIGURATION_PATH: str = "./parametri.conf"
DESTINATION_PATH: str = "./iotp/iodata.dbt"
DECIMALS: int = 2

def main():
    """
    The function reads some values from a json file, 
    then it stamps a formacted version of the values
    """    

    params = loadParams(CONFIGURATION_PATH)

    temp = on_temperatura(DECIMALS)
    umudita = on_umidita(DECIMALS)

# da sistemare
    misuration = {
    ‘‘cabina’‘: 125,
    ‘‘ponte’‘: 2,
    ‘‘rilevazione’‘: 1234,
    ‘‘dataeora’‘: 1727283213.159432,
    ‘‘temperatura’‘: 21.22,
    ‘‘umidita’‘: 60.25
    }

    # scrivilo su json

    

    


    pass