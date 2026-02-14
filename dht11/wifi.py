import network
import socket
import machine
import dht
import time

# ====== CONFIG WIFI ======
SSID = "NOME_WIFI"
PASSWORD = "PASSWORD_WIFI"

# ====== CONFIG SERVER ======
SERVER_IP = "192.168.1.100"   # IP del PC
SERVER_PORT = 5000

# ====== CONFIG SENSORE ======
pin = machine.Pin(15)
sensor = dht.DHT11(pin)

# ====== SOCKET ======
sock = socket.socket(socket.SOCK_STREAM, socket.AF_INET)
sock.connect((SERVER_IP, SERVER_PORT))

def send():
    ...

print("Connesso al server")

def connect():
    #Connect to WLAN
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(ssid, password)
    while wlan.isconnected() == False:
        print('Waiting for connection...')
        sleep(1)
    ip = wlan.ifconfig()[0]
    print(f'Connected on {ip}')
    return ip

def read_from_sensor():
    global sensor
    sensor.mesure()
    return sensor.temperature(), sensor.humidity()

def main():
    ip = connect()

    while True:
        try:
            temp, hum = read_from_sensor()
            
            message = f"T:{temp},H:{hum}\n"
            sock.send(message.encode())
            
            print("Inviato:", message)
            
        except Exception as e:
            print("Errore:", e)
        
        time.sleep(5)
