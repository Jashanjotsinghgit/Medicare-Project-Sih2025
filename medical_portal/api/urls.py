from django.urls import path
from backend.views import hello
urlpatterns = [
    path('',hello),
]