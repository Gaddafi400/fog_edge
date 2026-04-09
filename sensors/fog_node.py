import json
import os
import threading
import time
from collections import defaultdict
from pathlib import Path
from queue import Queue, Empty

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

FOG_NODE_ID = os.environ.get('FOG_NODE_ID', 'fog-node-01')
DISPATCH_MODE = os.environ.get('DISPATCH_MODE', 'http')
BACKEND_URL = os.environ.get('BACKEND_URL', 'http://127.0.0.1:8000')
SQS_QUEUE_URL = os.environ.get('SQS_QUEUE_URL', '')
BATCH_SIZE = int(os.environ.get('FOG_BATCH_SIZE', '5'))
BATCH_TIMEOUT = int(os.environ.get('FOG_BATCH_TIMEOUT', '10'))


_history = defaultdict(list)
WINDOW_SIZE = 10


def _edge_process(reading: dict) -> dict:
    """Lightweight processing: moving-average smoothing and anomaly re-check."""
    stype = reading['sensor_type']
    _history[stype].append(reading['value'])
    if len(_history[stype]) > WINDOW_SIZE:
        _history[stype].pop(0)

    avg = sum(_history[stype]) / len(_history[stype])
    std = (sum((v - avg) ** 2 for v in _history[stype]) / len(_history[stype])) ** 0.5

    # Flag as anomaly if value deviates more than 2 std from moving average
    if std > 0 and abs(reading['value'] - avg) > 2 * std:
        reading['is_anomaly'] = True

    reading['fog_node_id'] = FOG_NODE_ID
    return reading


def _dispatch_http(batch: list):
    try:
        resp = requests.post(
            f'{BACKEND_URL}/ingest/',
            json=batch,
            headers={'Content-Type': 'application/json'},
            timeout=10,
        )
        print(f'[fog] dispatched {len(batch)} readings -> HTTP {resp.status_code}')
    except requests.RequestException as e:
        print(f'[fog] HTTP dispatch failed: {e}')


def _dispatch_sqs(batch: list):
    try:
        import boto3
        sqs = boto3.client('sqs', region_name=os.environ.get('AWS_REGION', 'eu-west-1'))
        sqs.send_message(
            QueueUrl=SQS_QUEUE_URL,
            MessageBody=json.dumps(batch),
        )
        print(f'[fog] dispatched {len(batch)} readings -> SQS')
    except Exception as e:
        print(f'[fog] SQS dispatch failed: {e}')


def dispatch(batch: list):
    if DISPATCH_MODE == 'sqs' and SQS_QUEUE_URL:
        _dispatch_sqs(batch)
    else:
        _dispatch_http(batch)


def run_fog_node(sensor_queue: Queue, stop_event: threading.Event):
    """Continuously drains the sensor queue, batches, processes, and dispatches."""
    batch = []
    last_dispatch = time.time()

    while not stop_event.is_set():
        try:
            reading = sensor_queue.get(timeout=1)
            processed = _edge_process(reading)
            batch.append(processed)
        except Empty:
            pass

        elapsed = time.time() - last_dispatch
        if len(batch) >= BATCH_SIZE or (batch and elapsed >= BATCH_TIMEOUT):
            dispatch(batch)
            batch = []
            last_dispatch = time.time()

    # Flush remaining readings on shutdown
    if batch:
        dispatch(batch)
