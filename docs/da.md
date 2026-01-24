# DA - Data Aggregator (Gateway IoT)

## A cosa serve

Il codice serve a simulare un DA (Data Aggregator) IoT, ovvero il gateway del sistema.

## Cosa fa

Il codice iotgwda.py simula il comportamento di un gateway IoT.
Il suo compito principale è ricevere i dati inviati dai dispositivi DC tramite una socket TCP.

I dati ricevuti sono cifrati: il DA si occupa quindi di decifrarli,
convertirli da formato JSON e ricostruire correttamente le informazioni
utilizzando le classi del dominio definite nel modulo `modules`.

Il DA rappresenta il punto centrale del sistema, in quanto gestisce
le comunicazioni provenienti dai dispositivi di raccolta dati.

## File di configurazione

Il file di configurazione del DA contiene i parametri necessari
per il corretto funzionamento del gateway, come ad esempio:

- indirizzo IP su cui mettersi in ascolto
- porta TCP utilizzata per la comunicazione
- eventuali parametri di gestione del sistema

Il file di configurazione permette di modificare il comportamento
del gateway senza intervenire direttamente sul codice.

## Flow operativo dello script

In questa sezione si descrivono le fasi che permettono il corretto
funzionamento dello script iotgwda.py.

### 1. Avvio del gateway

All’avvio dello script il DA:
- legge i parametri di configurazione
- inizializza la socket TCP
- si mette in ascolto su una porta specifica

### 2. Ricezione dei dati dal DC

Quando un dispositivo DC si connette:
- il DA accetta la connessione
- riceve i dati cifrati tramite socket

### 3. Decifratura e gestione dei dati

Dopo aver ricevuto i dati il DA:
1. decifra il messaggio ricevuto
2. converte i dati dal formato JSON
3. ricostruisce gli oggetti del dominio (dispositivo, sensore, telemetria)
4. rende disponibili i dati per eventuali elaborazioni successive

