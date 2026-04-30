

class ThingsboardConfig:
    def __init__(self):
        pass


    def to_json(self):
        return {}


    def __hash__(self) -> int:
        return 0


    def __eq__(self, value: object) -> bool:
        return False
