from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('ingest/', views.ingest, name='ingest'),
    path('sensor/<str:sensor_type>/', views.sensor_detail, name='sensor_detail'),
    path('api/chart/<str:sensor_type>/', views.chart_data, name='chart_data'),
]
