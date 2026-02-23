class Sensore:
    """Classe per la gestione di un sensore e di tutte le
    relative configurazioni"""

    def __init__(self, nome:str, 
                 pin:int|str,
                 temperatura_minima:float, 
                 temperatura_massima:float, 
                 umidita_minima:float, 
                 umidita_massima:float, 
                 errore_temperatura:float, 
                 errore_umidita:float):
        """Costruttore che richiede il nome del dispositivo e tutte
        le sue specifiche e indicazioni di attività 
        come range di valori nelle misurazioni ed errori"""

        # controllo se i tipi sono corretti
        if not isinstance(nome, str):
            raise TypeError("'nome' must be a string")
        if not isinstance(temperatura_minima, float):
            raise TypeError("'temperatura_minima' must be a float value")
        if not isinstance(temperatura_massima, float):
            raise TypeError("'temperatura_massima' must be a float value")
        if not isinstance(umidita_minima, float):
            raise TypeError("'umidita_minima' must be a float value")
        if not isinstance(umidita_massima, float):
            raise TypeError("'umidita_massima' must be a float value")
        if not isinstance(errore_temperatura, float):
            raise TypeError("'errore_temperatura' must be a float value")
        if not isinstance(errore_umidita, float):
            raise TypeError("'errore_umidita' must be a float value")
        if not isinstance(pin, (int, str)):
            raise TypeError("'pin' must be either an integer or a string value")
        
        # assegnazione valori
        self.nome = nome
        self.temperatura_minima = temperatura_minima
        self.temperatura_massima = temperatura_massima
        self.umidita_minima = umidita_minima
        self.umidita_massima = umidita_massima
        self.errore_umidita = errore_umidita
        self.errore_temperatura = errore_temperatura
        self.pin = pin

    def to_json(self):
        """Metodo per la trasformazione di un oggetto Sensore
        in un oggetto json (dict) adatto al salvataggio su file"""

        return {
            "nome":self.nome,
            "tmin":self.temperatura_minima,
            "tmax":self.temperatura_massima,
            "umin":self.umidita_minima,
            "umax":self.umidita_massima,
            "erroret":self.errore_temperatura,
            "erroreu":self.errore_umidita
        }
    
    @staticmethod
    def from_json(device_definition:dict, device_pinout:dict = None):
        """Metodo per la conversione da oggetto json (dict)
        ad un'istanza della classe sensore"""

        if not isinstance(device_definition, dict):
            raise TypeError("'device_definition' must a be a dictionnaire to convert it from json")
        if device_pinout is not None and not isinstance(device_pinout, dict):
            raise TypeError("'device_pinout' must a be a dictionnaire to convert it from json")
        
        # controllo se è presente il PIN
        # altrimenti lo setto su "undefined" se non è necessario
        if device_pinout is not None and not 'cablaggio' in device_pinout:
            return Sensore(device_definition["nome"], 
                        "undefined",
                        device_definition["tmin"], 
                        device_definition["tmax"], 
                        device_definition["umin"], 
                        device_definition["umax"], 
                        device_definition["erroret"], 
                        device_definition["erroreu"])
        else:
            return Sensore(device_definition["nome"], 
                        device_pinout["segnale"],
                        device_definition["tmin"], 
                        device_definition["tmax"], 
                        device_definition["umin"], 
                        device_definition["umax"], 
                        device_definition["erroret"], 
                        device_definition["erroreu"])