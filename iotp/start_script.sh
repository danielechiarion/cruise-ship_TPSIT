#!/bin/bash

# Controlla se paho-mqtt è installato
if ! pip show paho-mqtt > /dev/null 2>&1; then
    pip install paho-mqtt
fi

python3 archivia_iotp.py