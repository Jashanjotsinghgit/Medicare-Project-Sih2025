from django.urls import path
from backend.bot_views import query

urlpatterns = [
    path('bot/', query, name='patient-app'),
]