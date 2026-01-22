# DC - Data collector

## A cosa serve

Il codice serve a simulare un DC iot.

## Cosa fa

Il codice dc.py simula il comportamento di un DC IoT.
Genera dati casuali di temperatura e umidità tramite il modulo misurazione.py.
Per generare i dati usa dei parametri inseriti nel file di configurazione configurazionedc.conf.

Successivamente spedisce i dati al gateway iot tramite una socket TCP.
Tutti i parametri per la connessione tramite la socket sono presenti nel file di configurazione configurazionedc.conf.

## File di configurazione

Il file di configurazione contiene le informazioni che permettono il corretto funzionamento del DC.

Il contenuto del file di configurazione è questo:

```json
{
  "cabina": 1,
  "ponte": 1,
  "sensore": 
  {
    "nome": "DHT11",
    "tmin": 0,
    "tmax": 50,
    "umin": 20,
    "umax": 90,
    "erroret": 2,
    "erroreu": 4
  },
  "identita": "DC001-01",
  "IPserver": "127.0.0.1",
  "porta": "8080"
}
```

## Flow operativo dello script

In questa sezione si descrivono le fasi che permettono il corretto funzionamento dello script dc.py.

### 1. Caricare il file di configurazione

Come primo passaggio lo script deve leggere il file di configurazione avere le informazioni che permettono:

- una corretta connessione con il GIOT
- il corretto setup e funzionamento dei sensori
- il corretto riconoscimento della posizione all'interno della nave del DC

### 2. Stabilire una connessione con il gateway IoT

Il DC aprira una connessione al GIOT per l'invio dei dati.
Appena la connessione viene stabilita il GIOT manderà il tempo di attesa tra ogni rilevazione.

### 3. Eseguire rilevazioni

Dopo aver salvato il tempo di attesa il DC:

1. Il DC eseguirà una rilevazione
2. La manderà al GIOT
3. Aspetta un tempo pari al tempo di attesa
4. Ripete il ciclo
