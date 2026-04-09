import random
import threading
import time
from datetime import datetime, timezone
from queue import Queue

SENSOR_CONFIGS = {
    'temperature': {
        'unit': '°C', 'base': 22.0, 'drift': 3.0,
        'anomaly_chance': 0.05, 'anomaly_spike': 15.0,
        'interval': 2,
    },
    'humidity': {
        'unit': '%', 'base': 55.0, 'drift': 10.0,
        'anomaly_chance': 0.04, 'anomaly_spike': 30.0,
        'interval': 3,
    },
    'air_quality': {
        'unit': 'µg/m³', 'base': 35.0, 'drift': 15.0,
        'anomaly_chance': 0.06, 'anomaly_spike': 80.0,
        'interval': 5,
    },
    'light': {
        'unit': 'lux', 'base': 400.0, 'drift': 150.0,
        'anomaly_chance': 0.03, 'anomaly_spike': 500.0,
        'interval': 2,
    },
    'motion': {
        'unit': 'events', 'base': 0.0, 'drift': 1.0,
        'anomaly_chance': 0.07, 'anomaly_spike': 10.0,
        'interval': 4,
    },
}


def _generate_reading(sensor_type: str, cfg: dict) -> dict:
    is_anomaly = random.random() < cfg['anomaly_chance']
    if is_anomaly:
        value = cfg['base'] + cfg['anomaly_spike'] * random.choice([-1, 1])
    else:
        value = cfg['base'] + random.uniform(-cfg['drift'], cfg['drift'])

    return {
        'sensor_type': sensor_type,
        'sensor_id': f'{sensor_type}_01',
        'value': round(max(0, value), 2),
        'unit': cfg['unit'],
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'is_anomaly': is_anomaly,
    }


def run_sensor(sensor_type: str, queue: Queue, stop_event: threading.Event):
    """Continuously generates readings until stop_event is set."""
    cfg = SENSOR_CONFIGS[sensor_type]
    while not stop_event.is_set():
        reading = _generate_reading(sensor_type, cfg)
        queue.put(reading)
        time.sleep(cfg['interval'])


def start_all_sensors(queue: Queue, stop_event: threading.Event) -> list:
    """Spawns a thread per sensor type, returns the thread list."""
    threads = []
    for stype in SENSOR_CONFIGS:
        t = threading.Thread(target=run_sensor, args=(stype, queue, stop_event), daemon=True)
        t.start()
        threads.append(t)
    return threads
