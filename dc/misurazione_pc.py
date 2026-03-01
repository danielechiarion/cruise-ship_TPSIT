import random

MAX_TEMPERATURA = 40
MIN_TEMPERATURA = 10

MAX_UMIDITA = 80
MIN_UMIDITA = 20

def on_temperatura(pin, N, tmin, tmax):
    """
    Metodo per la misurazione della temperatura su 
    scheda con mycropython
    """

    return random.randint(MAX_TEMPERATURA, MIN_TEMPERATURA)


def on_umidita(pin, N, umin, umax):
    """
    Metodo per la misurazione dell'umidità su 
    scheda con mycropython
    """

    return random.randint(MAX_UMIDITA, MIN_UMIDITA)
