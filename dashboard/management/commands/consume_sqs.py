import json
import time

import boto3
from django.conf import settings
from django.core.management.base import BaseCommand

from dashboard.models import SensorReading


class Command(BaseCommand):
    help = 'Polls SQS for fog-node payloads and ingests them into the database'

    def handle(self, *args, **options):
        if not settings.SQS_QUEUE_URL:
            self.stderr.write('SQS_QUEUE_URL not configured – exiting.')
            return

        sqs = boto3.client('sqs', region_name=settings.AWS_REGION)
        self.stdout.write(f'Polling {settings.SQS_QUEUE_URL} ...')

        while True:
            resp = sqs.receive_message(
                QueueUrl=settings.SQS_QUEUE_URL,
                MaxNumberOfMessages=10,
                WaitTimeSeconds=20,
            )

            for msg in resp.get('Messages', []):
                try:
                    batch = json.loads(msg['Body'])
                    objects = [
                        SensorReading(
                            sensor_type=r['sensor_type'],
                            sensor_id=r['sensor_id'],
                            value=r['value'],
                            unit=r.get('unit', ''),
                            timestamp=r['timestamp'],
                            fog_node_id=r.get('fog_node_id', 'unknown'),
                            is_anomaly=r.get('is_anomaly', False),
                        )
                        for r in batch
                    ]
                    SensorReading.objects.bulk_create(objects)
                    self.stdout.write(f'Ingested {len(objects)} readings from SQS')
                except (json.JSONDecodeError, KeyError) as e:
                    self.stderr.write(f'Bad message: {e}')

                sqs.delete_message(
                    QueueUrl=settings.SQS_QUEUE_URL,
                    ReceiptHandle=msg['ReceiptHandle'],
                )

            time.sleep(1)
