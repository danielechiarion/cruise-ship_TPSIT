import sys
from modules.Sensore import Sensore
from modules.Dispositivo import Dispositivo_DA, Dispositivo_DC

from modules.Telemetria import Telemetria_istantanea

class Invio_DC:
    """Classe che si occupa della gestione di dati che vengono inviati
    dal dispositivo di gestione sensori (DC), preoccupandosi della correttezza
    dei dati e la loro conversione per l'invio attraverso socket"""

    def __init__(self, sensore:Sensore, dispositivo:Dispositivo_DC, telemetria:Telemetria_istantanea):
        """Costruttore che importa altri oggetti definiti
        dallo sviluppatore. L'insieme di questi dati sarà poi essenziale per l'invio
        di informazioni"""

        # controllo dei tipi di dato
        if not isinstance(sensore, Sensore):
            raise TypeError("'sensore' must be an instance of Sensore")
        if not isinstance(dispositivo, Dispositivo_DC):
            raise TypeError("'dispositivo' must be an instance of Dispositivo_DC")
        if not isinstance(telemetria, Telemetria_istantanea):
            raise TypeError("'telemetria' must be an instance of Telemetria_istantanea")
        
        # assegnazione dei dati
        self.sensore = sensore
        self.dispositivo = dispositivo
        self.telemetria = telemetria

    def __eq__(self, other:"Invio_DC"):
        """Metodo per identificare la presenza di cloni dell'invio
        basati sullo stesso dispositivo e sullo stesso ID di rilevazione"""
        
        if not isinstance(other, Invio_DC):
            return False
        
        return self.dispositivo.__eq__(other.dispositivo) and self.telemetria.__eq__(other.telemetria)
    
    def __hash__(self):
        """Metodo per generare un hash basato sugli attributi
        che vengono utilizzati anche nella verifica dell'equals"""
        return hash(self.dispositivo.__hash__(), self.telemetria.__hash__())
    
    def to_json(self):
        """Metodo per la conversione da un'oggetto invio ad un oggetto json (dict)
        utile per l'invio mediante socket o per il salvataggio su file"""

        output = {} # dichiarazione dizionario
        # aggiunta chiavi-valori
        output["sensore"] = self.sensore.to_json()
        output["osservazione"] = self.telemetria.to_json()
        # concatenazione al dizionario creato di altri
        output.update(self.dispositivo.to_json())

        return output
    
    @staticmethod
    def from_json(object:dict):
        """Metodo per la conversione di un oggetto json (dict)
        in un'istanza della classe di invio"""

        if not isinstance(object, dict):
            raise TypeError("'object' must be a dictionary to convert from json")

        sensore_part = object.pop("sensore") # estraggo il dato e lo elimino dal dizionario
        telemetria_part = object.pop("osservazione")

        return Invio_DC(Sensore.from_json(sensore_part), 
                        Dispositivo_DC.from_json(object), 
                        Telemetria_istantanea.from_json(telemetria_part))
    
if sys.implementation.name != "micropython":
    from modules.Telemetria import Telemetria_media
    
    class Invio_DA:
        """Classe che si gestisce i dati inviati dal gateway (DA). 
        I dati richiesti non sono gli stessi di quelli inviati del DC
        e ne vengono aggiunti alcuni del gateway stesso"""

        def __init__(self, 
                     numero_invio:int, 
                     dispositivo_dc:Dispositivo_DC, 
                     dispositivo_da:Dispositivo_DA, 
                     telemetria: Telemetria_media):
            """Costruttore della classe per l'invio da DA"""

            # controllo tipi di dato
            if not isinstance(numero_invio, int):
                raise TypeError("'numero_invio' must be an integer")
            # un attributo di un dispositivo non può essere istanza di un'altra classe
            # figlia del dispositivo (es. dispositivo_dc non può essere istanza di Dispositivo_DA)
            if not isinstance(dispositivo_dc, Dispositivo_DC):
                raise TypeError("'dispositivo_dc' must be an instance of Dispositivo_DC")
            if not isinstance(dispositivo_da, Dispositivo_DA):
                raise TypeError("'dispositivo_da' must be an instance of Dispositivo_DA")
            if not isinstance(telemetria, Telemetria_media):
                raise TypeError("'telemetria' must be an instance of Telemetria_media")
            
            # assegnazione valori
            self.numero_invio = numero_invio
            self.dispositivo_dc = dispositivo_dc
            self.dispositivo_da = dispositivo_da
            self.telemetria = telemetria

        def __eq__(self, other:"Invio_DA"):
            """Metodo equals che controlla la telemetria e il dispositivo
            da cui viene effettuata""" 

            if not isinstance(other, Invio_DA):
                return False

            return self.telemetria.__eq__(other.telemetria) and self.dispositivo_dc.__eq__(other.dispositivo_dc)

        def __hash__(self):
            """Metodo hash che genera hash con valori utilizzati per 
            il confronto nel metodo equals"""

            return hash(self.telemetria.__hash__(), self.dispositivo_dc.__hash__())   
        
        def to_json(self):
            """Metodo che genera un oggetto json (dict) a partire dall'istanza
            di un Invio_DA, in modo da essere salvato su file"""

            output = {}

            output["ts"] = self.telemetria.to_json()["ts"]
            output["values"]["temperature"] = self.telemetria.to_json()["temperature"]
            output["values"]["humidity"] = self.telemetria.to_json()["humidity"]

            # aggiunta chiavi e valori
            # output["invionumero"] = self.numero_invio
            # concatenazioni altri dizionari
            # output.update(self.telemetria.to_json())
            # output.update(self.dispositivo_dc.to_json())
            # output["dispositivo_dc"] = output.pop("identita") # aggiornamento nome chiave
            # output.update(self.dispositivo_da.to_json())
            # output["dispositivo_da"] = output.pop("identita")

            return output
        
        @staticmethod
        def from_json(object:dict):
            """Metodo json per la conversione da oggetto dict a 
            un'istanza della classe per l'invio dati da DA"""

            # ottenimento chiavi di misurazione
            invio_numero = object.pop("invionumero")
            dispositivo_da = Dispositivo_DA(object.pop("dispositivo_da"))
            # scelta chiavi da dizionario
            chiavi_telemetria = ["temeperatura_m", "umidita_m", "dataeora"]
            telemetria_dict = {k:object.pop(k) for k in chiavi_telemetria if k in object}

            return Invio_DA(invio_numero, Dispositivo_DC.from_json(object), dispositivo_da, Telemetria_media.from_json(telemetria_dict))
