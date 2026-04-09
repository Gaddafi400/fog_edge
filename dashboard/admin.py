from django.contrib import admin
from .models import SensorReading


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ('sensor_type', 'sensor_id', 'value', 'unit', 'is_anomaly', 'timestamp')
    list_filter = ('sensor_type', 'is_anomaly', 'fog_node_id')
    search_fields = ('sensor_id',)
