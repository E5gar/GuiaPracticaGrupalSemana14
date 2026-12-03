from django.urls import path, re_path

from . import views

urlpatterns = [
    path("api/vulnerabilidades/", views.lista),
    path("api/vulnerabilidades/<int:pk>/", views.detalle),
    path("health/", views.health),
    re_path(r"^metrics/?$", views.metrics),
]
