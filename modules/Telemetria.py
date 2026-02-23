import sys

if sys.implementation.name != 'micropython':
    import datetime
    import abc # modulo per le classi astratte

    class Telemetria(abc.ABC):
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
        @abc.abstractmethod
        def __eq__():
            """Equals per confrontare due telemetrie"""
            pass

        @abc.abstractmethod
        def __hash__():
            """Hash per confrontare due telemetrie. 
            Assieme all'equals vengono utilizzati in tipi di dato come
            il set. """
            pass

        @abc.abstractmethod
        def to_json():
            """Metodo per la conversione dell'oggetto in un dizionario
            pronto per essere salvato in json"""
            pass

        @staticmethod
        @abc.abstractmethod
        def from_json(object:dict):
            """Metodo per la conversione del dizionario a elemento della classe corrente"""
            pass
    
    # la classe Telemetria_media contiene anche la data in timestamp
    # che non è utilizzabile da micropython mediante la libreria datetime
    # inoltre la classe contiene la media di telemetrie, operazione che viene fatta da dispositivi
    # che non hanno implementato micropython
    class Telemetria_media(Telemetria):
        """Classe per la telemetria media che estende la classe
        della telemetria generica"""

        # definizione attributo statico per conteggiare
        # gli ID delle rilevazioni
        LAST_ID = 0

        def __init__(self, temperatura:float, umidita:float, dataeora:float = datetime.datetime.now().timestamp()):
            """
            Costruttore della classe Telemetria media che riceve i parametri e principali
            e controlla che il tipo sia quello corrispondente. 
            """

            # controllo se i tipi sono corretti
            if not isinstance(dataeora, float):
                raise TypeError("'dataeora' attribute must be a timestamp")
            
            # assegnazione attributi
            super().__init__(temperatura, umidita)
            self.dataeora = dataeora

        def __eq__(self, other:"Telemetria_media"):
            """Metodo equals che confronta le telemetrie
            medie in base a data e ora"""
            
            # se other non è istanza della classe return false
            if not isinstance(other, Telemetria_media):
                return False
            
            return self.dataeora == other.dataeora
        
        def __hash__(self):
            """Metodo hash della classe"""
            return hash(self.dataeora)
        
        def to_json(self):
            """Metodo per la conversione della telemetria media in un dizionario 
            per la conversione in json"""

            return {
                "dataeora":self.dataeora,
                "temperaturam":self.temperatura,
                "umididitam":self.umidita
            }
        
        @staticmethod
        def from_json(object:dict):
            """Metodo per la conversione del dizionario in un oggetto utile alla telemetria"""
            if not isinstance(object, dict):
                raise TypeError("'object' attribute must be a dictionairre for the conversion from JSON")
            
            return Telemetria_istantanea(object["temperatura"], object["umidita"], object["dataeora"])

else:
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


class Telemetria_istantanea(Telemetria):
    """Classe per la telemetria istantanea che estende la classe
    della telemetria generica"""

    # definizione attributo statico per conteggiare
    # gli ID delle rilevazioni
    LAST_ID = 0

    def __init__(self, temperatura:float, umidita:float, rilevazione:None):
        """
        Costruttore della classe Telemetria istantanea che riceve i parametri e principali
        e controlla che il tipo sia quello corrispondente. 
        La rilevazione corrisponde all'ID che la identifica univocamente
        """

        # controllo correttezza attributi
        if (rilevazione is not None) and not isinstance(rilevazione, int):
            raise TypeError("'rilevazione' attribute must be an integer")
        
        # se rilevazione non è stato settato 
        # viene assegnato automaticamente con un contatore progressivo
        rilevazione = Telemetria_istantanea.get_ID()
        
        # assegnazione attributi
        super().__init__(temperatura, umidita)
        self.rilevazione = rilevazione

    def __eq__(self, other:"Telemetria_istantanea"):
        """Metodo equals che confronta le telemetrie
        istantanee in base alla rilevazione"""
        
        # se other non è istanza della classe return false
        if not isinstance(other, Telemetria_istantanea):
            return False
        
        return self.rilevazione == other.rilevazione
    
    def __hash__(self):
        """Metodo hash della classe"""
        return hash(self.rilevazione)
    
    def to_json(self):
        """Metodo per la conversione della telemetria istantanea in un dizionario 
        per la conversione in json"""

        return {
            "rilevazione":self.rilevazione,
            "temperatura":self.temperatura,
            "umidita":self.umidita
        }
    
    @staticmethod
    def from_json(object:dict):
        """Metodo per la conversione del dizionario in un oggetto utile alla telemetria"""
        if not isinstance(object, dict):
            raise TypeError("'object' attribute must be a dictionairre for the conversion from JSON")
        
        return Telemetria_istantanea(object["temperatura"], object["umidita"], object["rilevazione"])

    @staticmethod
    def get_ID():
        """Metodo statico per l'ottenimento di un ID automatico
        aggiornando il contatore interno alla classe"""

        Telemetria_istantanea.LAST_ID += 1
        return Telemetria_istantanea.LAST_ID