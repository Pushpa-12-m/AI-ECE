import random

def get_sensor_data():
    voltage = random.uniform(210, 240)
    current = random.uniform(5, 15)
    battery = random.uniform(40, 100)
    power = voltage * current

    return {
        "voltage": round(voltage,2),
        "current": round(current,2),
        "battery": round(battery,2),
        "power": round(power,2)
    }
