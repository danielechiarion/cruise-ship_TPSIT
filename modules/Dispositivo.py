import sys

# se il dispositivo contiene micropython
# non è possibile utilizzare le classi astratte
if sys.implementation.name != "micropython":
    import abc # libreria per classi astratte

    class Dispositivo(abc.ABC):
        """Classe per la gestione di un dispositivo"""

        def __init__(self, identita:str):
            """Costruttore di un dispositivo che per ora
            necessita solo dell'identità"""

            # controllo se i tipi sono corretti
            if not isinstance(identita, str):
                raise TypeError("'identita' attribute must be a string")
            
            # assegnazione attributi
            self.identita = identita

        def __eq__(self, other:"Dispositivo"):
            """Metodo equals per il confronto tra dispositivi con l'identità"""

            # se other non è istanza della return false
            if not isinstance(other, Dispositivo):
                return False
            
            return self.identita == other.identita
        
        def __hash__(self):
            """Metodo hash per l'istanza"""
            return hash(self.identita)
        
        @abc.abstractmethod
        def to_json(self):
            """Metodo per la conversione di un dispositivo ad un oggetto JSON, 
            quindi ad un dizionario"""
            pass

        @staticmethod
        @abc.abstractmethod
        def from_json(object:dict):
            """Metodo per la conversione da un oggetto JSON ad un dispositivo"""
            pass
else:
    class Dispositivo():
        """Classe per la gestione di un dispositivo"""

        def __init__(self, identita:str):
            """Costruttore di un dispositivo che per ora
            necessita solo dell'identità"""

            # controllo se i tipi sono corretti
            if not isinstance(identita, str):
                raise TypeError("'identita' attribute must be a string")
            
            # assegnazione attributi
            self.identita = identita

        def __eq__(self, other:"Dispositivo"):
            """Metodo equals per il confronto tra dispositivi con l'identità"""

            # se other non è istanza della return false
            if not isinstance(other, Dispositivo):
                return False
            
            return self.identita == other.identita
        
        def __hash__(self):
            """Metodo hash per l'istanza"""
            return hash(self.identita)
        
        def to_json(self):
            """Metodo per la conversione di un dispositivo ad un oggetto JSON, 
            quindi ad un dizionario"""
            raise NotImplementedError('Method to_json of Dispositivo class needs to be implemented')

        @staticmethod
        def from_json(object:dict):
            """Metodo per la conversione da un oggetto JSON ad un dispositivo"""
            raise NotImplementedError('Method from_json of Dispositivo class needs to be implemented')


class Dispositivo_DA(Dispositivo):
    """Classe per il gateway del sistema"""

    def __init__(self, identita):
        """Costruttore per il DA. 
        In questo caso il dispositivo non necessita di attributi aggiuntivi
        rispetto alla classe genitore"""

        super().__init__(identita)

    def to_json(self):
        """Metodo per la conversione da un dispositivo ad un oggetto JSON"""
        return {
            "identita": self.identita
        }
    
    @staticmethod
    def from_json(other:dict):
        """Metodo per la conversione di un oggetto json ad un dispositivo"""

        if not isinstance(other, dict):
            raise TypeError("'object' must be a dictionnaire for the conversion from JSON")
        
        return Dispositivo_DA(other["identita"])

    
class Dispositivo_DC(Dispositivo):
    """Classe per il dispositivo che gestisce i sensori"""

    def __init__(self, identita:int, ponte:int, cabina:int, tok: str):
        """Costruttore del dispositivo DC che implementa
        anche ponte e cabina"""

        # controllo se i tipi sono corretti
        if not isinstance(ponte, int):
            raise TypeError("'ponte' attribute must be an integer")
        if not isinstance(cabina, int):
            raise TypeError("'cabina' attribute must be an integer")
        if not isinstance(tok, str):
            raise TypeError("'tok' attribute must be string")
        
        # assegnazione valori
        super().__init__(identita)
        self.ponte = ponte
        self.cabina = cabina
        self.tok = tok

    def to_json(self):
        """Metodo per la conversione da un dispositivo ad un oggetto JSON"""
        return {
            "identita": self.identita,
            "cabina": self.cabina,
            "ponte": self.ponte,
            "tok": self.tok
        }
    
    @staticmethod
    def from_json(other:dict):
        """Metodo per la conversione di un oggetto json ad un dispositivo"""

        if not isinstance(other, dict):
            raise TypeError("'object' must be a dictionarie for the conversion from JSON")
        
        return Dispositivo_DC(other["identita"], other["ponte"], other["cabina"], other["tok"])
    
    def get_posizione(self):
        """Metodo per ottenere la posizione del dispositivo DC,
        in formato json"""
        return {
            "access_token": self.tok,
            "deck": self.ponte,
            "cabin": self.cabina
        }