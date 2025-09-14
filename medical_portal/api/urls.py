from django.urls import path
from backend.views import hello, doctor_portal, pharmacy_portal, admin_portal,doctor_login,Logout,admin_login, register_doctor, register_patient, otp_validation

urlpatterns = [
    path('',hello, name='home'),
    path("admin-portal/", admin_portal, name="admin-portal"),
    path("admin-login/", admin_login, name="admin-login"),
    path("register-doctor/", register_doctor, name="register-doctor"),
    path("register-patient/", register_patient, name="register-patient"),
    path("doctor/", doctor_portal, name="doctor-portal"),
    path("doctor-login/", doctor_login, name="doctor-login"),
    path("logout/", Logout, name="logout"),
    path("pharmacy/", pharmacy_portal, name="pharmacy-portal"),
    path('otp-validation/',otp_validation,name="otp-validation")
]