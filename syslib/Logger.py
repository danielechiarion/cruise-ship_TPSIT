import os
import time

class Logger:
    """Classe personalizzata per la gestione dei Logger. 
    Questa classe, a differenza del modulo di logging, non gestisce la rotazione dei log
    ed è consigliato per quei dispositivi che non supportano la libreria logging,
    come ad esempio il Raspberry Pi Pico. 
    
    ATTENZIONE! Le istruzioni sono studiate per poter performare all'interno di Raspberry Pi Pico, 
    quindi potrebbero non essere ottimizzate o adatte per altri dispositivi"""

    __START_MILLIS = None

    def __init__(self, file_path:str):
        """Costruttore della classe Logger
        Crea il file di log se non è già presente"""

        self.__path = file_path # salva il percorso

        # se il file non esiste viene creato
        try:
            os.stat(file_path)
        except OSError:
            with open(file_path, "w") as file:
                pass
            
        # inizio del counter in millisecondi se non è stato già avviato
        if Logger.__START_MILLIS is None:
            Logger.__START_MILLIS = time.time() / 1000

    @property
    def path(self):
        """Getter del percorso del file di log"""
        return self.__path

    def __log(self, level:str, message:str):
        """Funzione che scrive il log nel file, seguendo uno specifico formato 
        predefinito"""

        try:
            # calcolo del tempo trascorso in millisecondi dell'inizio del programma
            # e poi creazione del messaggio formattato da salvare
            if Logger.__START_MILLIS != None:
                datetime = time.time() / 1000 - Logger.__START_MILLIS
            else:
                raise Exception("Logger.__START_MILLIS is None")
            
            log_message = f"[{datetime} ms]\t[{level.upper()}]\t{message}\n"

            # scrittura del messaggio nel file di log
            with open(self.__path, "a") as file:
                file.write(log_message)
        except (FileNotFoundError, IOError, PermissionError, Exception) as e:
            # se c'è un errore durante la scrittura del log, viene stampato
            # un messaggio di errore, ma non viene sollevata un'eccezione che altrimenti
            # comprometterebbe l'intera esecuzione del programma
            print(f"Errore durante la scrittura del log: {e}")

    def info(self, message:str):
        """Scrive un messaggio di livello INFO nel file di log"""
        self.__log("INFO", message)
    
    def warning(self, message:str):
        """Scrive un messaggio di livello WARNING nel file di log"""
        self.__log("WARNING", message)

    def error(self, message:str):
        """Scrive un messaggio di livello ERROR nel file di log"""
        self.__log("ERROR", message)
