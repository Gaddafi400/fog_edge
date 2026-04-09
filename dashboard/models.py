from django.db import models


class SensorReading(models.Model):
    SENSOR_TYPES = [
        ('temperature', 'Temperature'),
        ('humidity', 'Humidity'),
        ('air_quality', 'Air Quality (PM2.5)'),
        ('light', 'Light Intensity'),
        ('motion', 'Motion Detection'),
    ]

    sensor_type = models.CharField(max_length=20, choices=SENSOR_TYPES, db_index=True)
    sensor_id = models.CharField(max_length=50)
    value = models.FloatField()
    unit = models.CharField(max_length=20)
    timestamp = models.DateTimeField(db_index=True)
    fog_node_id = models.CharField(max_length=50)
    is_anomaly = models.BooleanField(default=False)
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['sensor_type', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.sensor_type}:{self.sensor_id} = {self.value}{self.unit} @ {self.timestamp}"
