

class ThingsboardConfig:
    def __init__(self, ip: str, porta: int, topic_telemetry: str, keepalive: int, qos: int):
        self.ip = ip
        self.porta = porta
        self.topic_telemetry = topic_telemetry
        self.keepalive = keepalive
        self.qos = qos


    def to_json(self):
        return {
            "ip": "192.168.60.149",
            "porta": 1883,
            "topic_telemetry": "v1/devices/me/telemetry",
            "keepalive": 60,
            "qos": 1
        }


    @classmethod
    def from_json(cls, j):
        return ThingsboardConfig(ip=j["ip"], porta=j["porta"], topic_telemetry=j["topic_telemetry"], keepalive=j["keepalive"], qos=j["qos"])


    def __hash__(self) -> int:
        return 0


    def __eq__(self, value: object) -> bool:
        return False
