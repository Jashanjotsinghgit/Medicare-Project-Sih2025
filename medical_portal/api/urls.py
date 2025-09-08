from django.urls import path
from backend.views import hello, doctor_portal, pharmacy_portal, admin_portal

urlpatterns = [
    path('',hello),
    path("admin-portal/", admin_portal, name="admin-portal"),
    path("doctor/", doctor_portal, name="doctor-portal"),
    path("pharmacy/", pharmacy_portal, name="pharmacy-portal"),
]