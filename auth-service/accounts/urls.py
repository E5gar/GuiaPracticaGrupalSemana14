from django.urls import path, re_path

from . import views

urlpatterns = [
    path("api/login/", views.login),
    path("health/", views.health),
    re_path(r"^metrics/?$", views.metrics),
]
