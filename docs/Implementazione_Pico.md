# Implementazione PiCo
Tale sezione è dedicata alle modifiche apportate agli script relativi al DC una volta implementati nel Raspberry Pi Pico.

In questa fase infatti si passa da un sistema operativo completo ad un ambiente in Micropython, che contiene alcune librerie specifiche e alcune restrizioni volte a massimizzare la performance del dispositivo. 

Ecco quindi le varie modifiche apportate. 


## Librerie specifiche micropython
Per il Raspberry Pi Pico 2W sono presenti le seguenti librerie specifiche:
- ***network*** libreria specifica per il dispositivo dotato di chip per la connessione Wi-Fi. Per questo occorre installare la corretta versione del firmware, altrimenti è possibile che tale funzionalità non venga gestita. 
- ***machine*** libreria per la gestione del dispositivo, come l'accesso in lettura e scrittura ai PIN.
- ***rp2*** libreria specifica per la scheda RP2040 del Raspberry Pi Pico. ù


## Adattamenti in fase di programmazione
Nel passaggio dalla programmazione da PC a Raspberry Pi Pico occorre effettuare alcune modifiche riguardo ad alcuni costrutti e metodi di librerie presenti. 
Di seguito vengono riportati gli adattamenti da effettuare:

### Gestione del tempo e dei timestamp
Il Raspberry Pi Pico non permette di ottenere automaticamente data e ora corrente in timestamp. Questo è possibile farlo con alcuni metodi dopo aver stabilito una connessione Internet, altrimenti il timestamp ritornato corrisponde ai millisecondi dall'accessione della scheda. 

Tale aspetto dovrebbe interessare solo la scrittura su log, dal momento che il timestamp viene assegnato in fase di calcolo della telemetria media (quindi nel DA), ma è un aspetto da tenere in considerazione in caso di eventuali futuri cambiamenti. 

### Gestione dei file
Nonostante nel micropython siano supportate librerie come **os** e **sys**, alcuni comandi per la gestione dei file utilizzabili all'interno di un PC non sono ugualmente disponibili in micropython. 

In particolare occorre prestare attenzione a:
- **Esistenza file** nel caso in cui un file non sia presente, non è possibile ricorrere a metodi come *.exists()* o altre funzioni di della libreria **os**. 
Per vedere se esiste un file occorre utilizzare il metodo *stat()* della libreria OS e, in caso il file non esista, intercettare l'eccezione, come illustrato di seguito:
```python
import os

file_path = "file.txt"
try:
    os.stat(file_path)
except OSError: # eccezione della libreria utilizzata
    with open(file_path, "w") as file:
        pass
```
- **Gestione percorsi** come è possibile intuire anche dalle indicazioni precedenti, **pathlib** non è disponibile su micropython, quindi i percorsi devono essere inseriti mediante stringa. 
- **Working directory dello script** lavorando su PC era possibile impostare la directory di lavoro in modo preciso affidandosi alla libreria **pathlib**. Ora invece occorre, se si desidera cambiare working directory, utilizzare la funzione *path.append()* della libreria sys, come illustrato di seguito:
```python
# vecchio metodo su PC
import sys, path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
```

```python
# nuovo metodo con Raspberry Pi Pico
import sys

sys.path.append("..")
```


### Librerie mancanti
Di seguito vengono riportate anche le librerie non integrate in micropython che hanno portato ad un cambiamento significativo dei moduli e delle funzionalità:
- **abc** l'assenza della libreria per la gestione delle classi astratte ha portato a creare classi speficiche per micropython da implementare. Esse non hanno veri e propri metodi astratti, ma solo eccezioni di istanziazione se poi i metodi non vengono implementati nelle classi figlie. 
```python
import sys

if sys.implementation.name == "mycropython":
    # classi specifiche per micropython
    class Telemetria():
        """Classe genitore per la gestione dei dati misurati 
        all'interno di una telemetria"""

        def __init__(
            self, 
            temperatura: float, 
            umidita: float, 
        ):
            """
            Costruttore della classe Telemetria che riceve i parametri e principali
            e controlla che il tipo sia quello corrispondente
            """

            # controllo se i tipi sono corretti
            if not isinstance(temperatura, float):
                raise TypeError("'temperatura' attribute must be a float value")
            if not isinstance(umidita, float):
                raise TypeError("'umidita' attribute must be a float value")
            
            # assegnazione attributi
            self.temperatura = temperatura
            self.umidita = umidita

        # definizione metodi astratti che
        # verranno obbligatoriamente implementati nelle classi figlie
        def __eq__():
            """Equals per confrontare due telemetrie"""
            # niente più metodi astratti, 
            # solo eventuali NotImplementedError che vengono sollevati
            raise NotImplementedError('__eq__ method of class Telemetria needs to be implemented')

        def __hash__():
            """Hash per confrontare due telemetrie. 
            Assieme all'equals vengono utilizzati in tipi di dato come
            il set. """
            raise NotImplementedError('__hash__ method of class Telemetria needs to be implemented')

        def to_json():
            """Metodo per la conversione dell'oggetto in un dizionario
            pronto per essere salvato in json"""
            raise NotImplementedError('to_json method of class Telemetria needs to be implemented')

        @staticmethod
        def from_json(object:dict):
            """Metodo per la conversione del dizionario a elemento della classe corrente"""
            raise NotImplementedError('from_json method of class Telemetria needs to be implemented')
else:
    # classi adatte per altri ambienti...
```

- **logging** la mancanza della libreria di logging ha portato a creare solo per il micropython una classe personalizzata chiamata **Logger**. Questa classe gestisce tre livelli di messaggio (info, warning, error) e permette di creare un oggetto che supporta le operazioni basiche del logger. Non è possibile quindi gestire in questo caso il rotation handling come sul DA e potrebbe non avere la stessa efficienza della libreria di logging in Python. Per questo si consiglia di utilizzare le istanze e i metodi di tali classi solo per evidenziare problemi o allarmi.
E' stato scelto di non scartare il logging all'interno del DC in quanto costituisce un importante strumento di debugging durante l'esecuzione del codice e, soprattutto, nelle fasi iniziali, per capire gli errori correlati ad un errata esecuzione.