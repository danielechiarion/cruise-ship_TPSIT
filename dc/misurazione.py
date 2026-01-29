# Simulation
# Temperature and Humidity Sensor Simulation
import random


MIN_TEMP = 10
MAX_TEMP = 40

MIN_UMID = 20
MAX_UMID = 90


def on_temperatura(N, tmin, tmax):
    """
    Simulazione sensore temperatura, da min a max gradi
    cifre decimali pari a N
    """
    TEMP = round(random.uniform(MIN_TEMP, MAX_TEMP), N)
    return TEMP


def on_umidita(N, umin, umax):
    """
    Simulazione sensore umidità, da min a max percentuale di umidità
    cifre decimali pari a N
    """
    UMID = round(random.uniform(MIN_UMID, MAX_UMID), N)
    return UMID
