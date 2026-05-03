

class ThingsboardConfig:
    def __init__(self, ip: str, porta: int, topic_telemetry: str, keepalive: int, qos: int):
        self.ip = ip
        self.porta = porta
        self.topic_telemetry = topic_telemetry
        self.keepalive = keepalive
        self.qos = qos


    def to_json(self):
        return {
            "ip": self.ip,
            "porta": self.porta,
            "topic_telemetry": self.topic_telemetry,
            "keepalive": self.keepalive,
            "qos": self.qos
        }


    @classmethod
    def from_json(cls, j: dict):
        return ThingsboardConfig(ip=j["ip"], porta=j["porta"], topic_telemetry=j["topic_telemetry"], keepalive=j["keepalive"], qos=j["qos"])


    def __hash__(self) -> int:
        return hash((self.ip, self.porta, self.topic_telemetry, self.keepalive, self.qos))


    def __eq__(self, other: object) -> bool:
        return isinstance(other, ThingsboardConfig) and self.ip == other.ip and self.porta == other.porta and self.topic_telemetry == other.topic_telemetry and self.keepalive == other.keepalive and self.qos == other.qos
