import json
from datetime import timedelta

from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.db.models import Avg, Max, Min, Count

from .models import SensorReading

SENSOR_UNITS = {
    'temperature': '°C',
    'humidity': '%',
    'air_quality': 'µg/m³',
    'light': 'lux',
    'motion': 'events',
}


@csrf_exempt
@require_POST
def ingest(request):
    """Receives sensor payloads from fog nodes and stores them."""
    try:
        payload = json.loads(request.body)
        readings = payload if isinstance(payload, list) else [payload]

        objects = []
        for r in readings:
            objects.append(SensorReading(
                sensor_type=r['sensor_type'],
                sensor_id=r['sensor_id'],
                value=r['value'],
                unit=r.get('unit', SENSOR_UNITS.get(r['sensor_type'], '')),
                timestamp=r['timestamp'],
                fog_node_id=r.get('fog_node_id', 'unknown'),
                is_anomaly=r.get('is_anomaly', False),
            ))
        SensorReading.objects.bulk_create(objects)
        return JsonResponse({'status': 'ok', 'count': len(objects)})
    except (json.JSONDecodeError, KeyError) as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


def dashboard(request):
    """Main dashboard showing summary cards for each sensor type."""
    since = timezone.now() - timedelta(hours=1)
    summaries = []

    for code, label in SensorReading.SENSOR_TYPES:
        qs = SensorReading.objects.filter(sensor_type=code, timestamp__gte=since)
        stats = qs.aggregate(
            avg=Avg('value'), max_val=Max('value'),
            min_val=Min('value'), count=Count('id'),
        )
        anomaly_count = qs.filter(is_anomaly=True).count()
        latest = qs.first()
        summaries.append({
            'type': code,
            'label': label,
            'unit': SENSOR_UNITS[code],
            'avg': round(stats['avg'], 2) if stats['avg'] else '-',
            'max': round(stats['max_val'], 2) if stats['max_val'] else '-',
            'min': round(stats['min_val'], 2) if stats['min_val'] else '-',
            'count': stats['count'],
            'anomalies': anomaly_count,
            'latest_value': round(latest.value, 2) if latest else '-',
        })

    return render(request, 'dashboard/index.html', {'summaries': summaries})


def sensor_detail(request, sensor_type):
    """Detail view with chart data for a single sensor type."""
    label = dict(SensorReading.SENSOR_TYPES).get(sensor_type, sensor_type)
    unit = SENSOR_UNITS.get(sensor_type, '')
    return render(request, 'dashboard/sensor_detail.html', {
        'sensor_type': sensor_type,
        'label': label,
        'unit': unit,
    })


@require_GET
def chart_data(request, sensor_type):
    """Returns the last 100 readings as JSON for Chart.js."""
    readings = SensorReading.objects.filter(
        sensor_type=sensor_type
    ).order_by('timestamp')[:100]

    data = {
        'labels': [r.timestamp.strftime('%H:%M:%S') for r in readings],
        'values': [round(r.value, 2) for r in readings],
        'anomalies': [r.is_anomaly for r in readings],
    }
    return JsonResponse(data)
