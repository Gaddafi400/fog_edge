import signal
import threading
from queue import Queue

from sensors.mock_sensors import start_all_sensors
from sensors.fog_node import run_fog_node

stop_event = threading.Event()


def shutdown(sig, frame):
    print('\n[main] shutting down...')
    stop_event.set()


signal.signal(signal.SIGINT, shutdown)
signal.signal(signal.SIGTERM, shutdown)

if __name__ == '__main__':
    sensor_queue = Queue()

    print('[main] starting 5 mock sensors...')
    sensor_threads = start_all_sensors(sensor_queue, stop_event)

    print('[main] starting fog node...')
    fog_thread = threading.Thread(
        target=run_fog_node, args=(sensor_queue, stop_event), daemon=True
    )
    fog_thread.start()

    print('[main] system running – press Ctrl+C to stop')
    stop_event.wait()
    print('[main] stopped.')
