from django.urls import path
from core import views

app_name = 'core'

urlpatterns = [
    path('service-worker.js', views.ServiceWorkerServeView.as_view(), name='service_worker'),
    path('manifest.json', views.ManifestServeView.as_view(), name='manifest'),
    path('pwa/offline/', views.OfflineView.as_view(), name='pwa_offline'),
    path('pwa/version/', views.PwaVersionApiView.as_view(), name='pwa_version'),
    path('search/', views.GlobalSearchView.as_view(), name='search'),
]
