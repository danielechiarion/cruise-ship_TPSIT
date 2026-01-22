"""
Questo file rappresenta un dc che rileva la temperatura e umidità
ogni TEMPO_RILEVAZIONE.

Per iniviare i dati al server sarà aperta una connessione socket TCP.

I dati devono essere inviati in formato JSON con la seguente struttura:
{
  "cabina": 1,
  "ponte": 1,
  "sensore":
  {
    "nome": "DHT11",
    "tmin": 0,
    "tmax": 40,
    "umin": 20,
    "umax": 90,
    "erroret": 2,
    "erroreu": 4
  },
  "identita": "DC001-01",
  "osservazione":
  {
    "rilevazione": 1234,
    "temperatura": 21.20,
    "umidita": 60.25
  },
}
"""