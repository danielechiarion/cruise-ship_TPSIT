"""
# TODO Aggiungere qui la descrizione del modulo Telemetria.
"""

import datetime
import ast

class Telemetria:
    """Classe per la gestione la telemetria di temperatura e umidità e la sua 
    gestione all'interno dei vari dispositivi IoT. 
    
    La classe quindi viene definita più genericamente possibile per essere
    utilizzata in vari contesti."""

    # ID univoco per la rilevazione. Se non impostato in precedenza parte da 0
    LAST_ID = 0

    def __init__(
        self, 
        ponte: int, 
        cabina: int, 
        temperatura: float, 
        umidita: float, 
        rilevazione: int = None, 
        dataeora: float = datetime.datetime.now().timestamp()
    ):
        """
        Costruttore della classe Telemetria che riceve i parametri e principali
        e controlla che il tipo sia quello corrispondente
        """

        # controllo se i tipi sono corretti
        if not isinstance(ponte, int):
            raise TypeError("'ponte' attribute must be an integer")
        if not isinstance(cabina, int):
            raise TypeError("'cabina' attribute must be an integer")
        if not isinstance(temperatura, float):
            raise TypeError("'temperatura' attribute must be a float value")
        if not isinstance(umidita, float):
            raise TypeError("'umidita' attribute must be a float value")
        if not(rilevazione is None) and not isinstance(rilevazione, int):
            raise TypeError("'rilevazione' attribute must be an integer")
        if not isinstance(dataeora, float):
            raise TypeError("'dataeora' attribute must be a timestamp")
        
        # cambio attributi impostati a None di default
        if rilevazione is None:
            rilevazione = Telemetria.get_ID()
        
        # assegnazione attributi
        self.ponte = ponte
        self.cabina = cabina
        self.temperatura = temperatura
        self.umidita = umidita
        self.rilevazione = rilevazione
        self.dataeora = dataeora

    # I metodi __eq__ e __hash__ potrebbero essere utili per evitare duplicati
    # dello stesso oggetto all'interno di un set
    def __eq__(self, other):
        """
        Metodo di uguaglianza tra due oggetti Telemetria
        """

        # se i due oggetti non sono della stessa classe 
        # l'uguaglianza non è verificata, quindi ritorno False
        if not isinstance(other, Telemetria):
            return False
        
        # altrimenti confronto l'identificativo univoco della cabina
        # e il numero di rilevazione
        return self.pone == other.ponte \
        and self.cabina == other.cabina \
        and self.rilevazione == other.rilevazione
    
    def __hash__(self):
        """
        Metodo per determinare l'hash di una telemetria
        basandolo sui suoi elementi univoci
        """
        return hash(self.ponte, self.cabina, self.rilevazione)
    
    def to_json(self):
        """
        Metodo per convertire l'oggetto in un dizionario per la
        successiva serializzazione in JSON
        """
        return {
            "cabina": self.cabina,
            "ponte": self.ponte,
            "rilevazione": self.rilevazione,
            "dataeora": self.dataeora,
            "temperatura": self.temperatura,
            "umidita": self.umidita
        }
    
    @staticmethod
    def from_json(data):
        """
        Metodo statico per tradurre un dizionario JSON in
        un oggetto della Telemetria
        """

        # se l'oggetto è una stringa controllo la coversione in un dizionario
        if isinstance(data, str):
            try:
                data = ast.literal_eval(data)
            except TypeError:
                raise TypeError("The string given as an input cannot be translated to a dictionary")
            
        # altrimenti se l'oggetto non era in principio nè una stringa nè un dizionario
        # ritorno un errore
        if not isinstance(data, dict):
            raise TypeError("The param given in input is not a dictionary")
        
        return Telemetria(
            data['ponte'],
            data['cabina'],
            data['temperatura'],
            data['umidita'],
            data['rilevazione'],
            data['dataeora']
        )

    @staticmethod
    def get_ID():
        """Metodo statico per aggiornare ID e restituirlo
        per l'identificativo univoco della rilevazione"""

        Telemetria.LAST_ID += 1
        return Telemetria.LAST_ID