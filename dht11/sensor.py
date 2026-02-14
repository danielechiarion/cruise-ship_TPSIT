import machine
import dht
import time

# Configura il pin
pin = machine.Pin(15)
sensor = dht.DHT11(pin)

while True:
    try:
        sensor.measure()
        temp = sensor.temperature()
        hum = sensor.humidity()
        
        print("Temperatura:", temp, "°C")
        print("Umidità:", hum, "%")
        print("---------------------")
        
    except OSError as e:
        print("Errore lettura sensore:", e)
    
    time.sleep(2)
