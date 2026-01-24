# Classi
La gestione delle classi risulta importante all'interno del progetto per gestire meglio i set di dati da inviare e la loro manipolazione (conversione json, lettura, confronti...). 
Tali classi personalizzate sono state aggiunte in un package `modules/` e sono state raggruppate in file in base alle funzionalità e al contesto di utilizzo. 

I principali metodi implementati all'interno di quasi ogni classe sono:
- **__eq__()** e **__hash__()** per il confronto tra istanze della stessa classe. Tali metodi potrebbero essere utilizzati in fase di valutazione o all'interno di strutture dati come i set.
- **to_json()** metodo per la conversione di ogni istanza nel formato previste dalle specifiche di progetto.
- **static from_json()** metodo per la conversione da un oggetto json a un'istanza della classe richiesta

L'utilizzo di tali metodi permette inoltre un margine di errore più ridotto, in quanto nella realizzazione dello script sarà richiesta solo l'implementazione della classe, evitando di occuparsi direttamente del formato dati e del loro controllo.


## Sensore.py
Il sensore ha il compito di effettuare le rilevazioni utili per il controllo dell'ambiente all'interno di una nave da crociera.
Durante l'esecuzione i dati devono essere corredate con le specifiche del sensore, come il nome, i valori massimi e minimi di temperatura rilevabile ed eventuali errori assoluti per ogni grandezza misurata. 

Le classi presenti per il sensore sono:

### Sensore
La classe contiene i seguenti attributi:
- *nome* si intende il tipo di dispositivo (DHT11, DHT22 ecc.)
- *temperatura_massima*
- *temperatura_minima*
- *umidita_massima*
- *umidita_minima*
- *errore_temperatura* si intende l'errore assoluto
- *errore_umidita* si intende l'errore assoluto


## Dispositivo.py
Il dispositivo contiene al suo interno i sensori ed è quello che si occupa dell'invio e della gestione dei dati. 
Tale entità contiene quindi un identificativo univoco ed eventualmente il suo posizionamento. 
La classe risulta utile per il rintracciamento di tali misurazioni e per la costruzione di una mappa logica dello stato ambientale della crociera.

Le classi per la gestione di dispositivi sono:

### Dispositivo
Classe genitore astratta che implementa i seguenti attributi:
- *identita* identificativo univoco del dispositivo e della sua tipologia

Il metodo **__eq__()** si basa sul confronto appunto dell'identificativo, che verrà utilizzato anche nelle classi figlie.

### Dispositivo_DA
Classe figlia del Dispositivo che contiene le informazioni del gateway che raccoglie i dati delle varie cabine. 
La classe non aggiunge alcun tipo di attributo alla classe genitore, ma è stata comunque creata per una maggiore flessibilità, specialmente in caso di futuri aggiornamenti. 

### Dispositivo_DC
Classe figlia del Dispositivo che contiene le informazioni del dispositivo direttamente collegato ai sensori. 
Alla semplice identificazione viene aggiunto anche il posizionamento dell'instanza all'interno della nave da crociera. 
La classe implementa, in aggiunta a quelli della classe genitore, i seguenti attributi:
- *ponte* ponte della nave
- *cabina* identificativo univoco della cabina all'interno del ponte


## Telemetria.py
La telemetria permette di gestire le rilevazioni effettuate dai sensori ed eventuali calcoli (come media ecc.) e i momenti in cui sono stati effettuati.
Tale classe non verrà quindi solo implementata dal DC, ma anche dai dispositivi incaricati della valutazione dei dati, oltre che il gateway IOT. 

Le classi per la gestione delle telemetrie sono:

### Telemetria
Classe genitore astratta che implementa solo gli attributi specifici della rilevazione, quindi:
- *umidita*
- *temperatura*
L'implementazioni dei metodi equals e di conversione JSON verranno implementati all'interno delle classi figlie. 

### Telemetria_istantanea
Classe che estende Telemetria pensata specificatamente per il dispositivo di gestione sensori (DC). 
Gli attributi aggiuntivi alla classe genitore sono:
- *rilevazione* ID univoco all'interno del dispositivo per la rilevazione
- *static LAST_ID* attributo statico che funge da contatore per l'ultimo ID utilizzato.

Il metodo **__eq__()** si basa quindi il confronto sull'attributo corrispondente all'identificativo della rilevazione. 

### Telemetria_media
Classe che estende Telemetria pensata per il controllo e il calcolo della media dei valori, quindi adatto per il DA/GIOT.
Gli attributi aggiuntivi alla classe genitore sono:
- *dataeora* al momento dell'invio in formato timestamp


## Invio.py
L'invio varia in base al dispositivo mittente, che ogni volta aggiorna le informazioni con dati relativi al suo dispositivo e valutazioni.
Le classi implementeranno quindi, oltre ai propri attributi, istanze delle classi elencate precedentemente, secondo le informazioni fornite dalle specifiche di progetto. 

Le classi in cui si articola l'invio sono:

### Invio_DC
Classe che gestice l'invio di informazioni effettuato dal dispositivo DC connesso ai sensori. 
Vengono implementati i seguenti attributi:
- *sensore* oggetto della classe Sensore
- *dispositivo* oggetto della classe Dispositivo_DC
- *telemetria* oggetto della classe Telemetria_istantanea

Il metodo **__eq__()** si basa quindi sull'identificazione univoca di dispositivo e telemetria. 
I metodi **to_json()** e **static from_json()** sono frutto della combinazione dei vari oggetti JSON generati dai metodi degli oggetti contenuti. 

### Invio_DA
Classe che gestisce l'invio di informazioni da parte del DA/GIOT. 
Vengono implementati i seguenti attributi:
- *numero_invio* progessivo per ogni dispositivo che indica il numero dell'invio
- *dispositivo_dc* oggetto della classe Dispositivo_DC (dispositivo da cui ha ricevuto le telemetrie)
- *disposotivo_da* oggetto della classe Dispositivo_DA (dispositivo attuale)
- *telemetria* oggetto della classe Telemetria_media

Il metodo **__eq__()** si basa sul confronto tra telemetria e dispositivo DC da cui sono stati ricevuti i dati.
I metodi **to_json()** e **static from_json()** sono frutto della combinazione dei vari oggetti JSON generati dai metodi degli oggetti contenuti. 