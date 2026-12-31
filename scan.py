# Use separately without main.py running and with inputs disconnected.
from machine import Pin, I2C
bus = I2C(0, sda=Pin(4), scl=Pin(5), freq=100000)
print("Expected: 0x40, 0x41")
print([hex(x) for x in bus.scan()])
