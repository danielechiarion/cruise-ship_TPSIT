# Simulazione
# Sensore di temperatura e umidità
#
# Script misurazione.py
# Parametro ingresso da main: N numero di decimali arrotondamento
#
# Simulazione sensore temperatura, da 10 a 40 gradi
# cifre decimali pari a N
#
# Simulazione sensore temperatura, da 20 a 90 percentuale di umidità
# cifre decimali pari a N
import random


def on_temperatura(N, min, max):
    """
    Simulazione sensore temperatura, da min a max gradi
    cifre decimali pari a N
    """
    TEMP = round(random.uniform(min, max), N)
    return TEMP


def on_umidita(N, min, max):
    """
    Simulazione sensore umidità, da min a max percentuale di umidità
    cifre decimali pari a N
    """
    UMID = round(random.uniform(min, max), N)
    return UMID
