from django.urls import path
from backend.bot_views import query, predict_diagnosis
from backend.mobileviews import patient_login
urlpatterns = [
    path('bot/', query, name='patient-app'),
    path('predict/', predict_diagnosis, name='predict'),
    path('login/',patient_login,name="patient_login")
]