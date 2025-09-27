from django.urls import path
from backend.views import hello, doctor_portal, pharmacy_portal, admin_portal,doctor_login,Logout,admin_login, register_doctor, register_patient, otp_validation

from backend.views import pharmacy_login  # Add this import

from backend.views import pharmacy_register  # Add this import
from backend.views import pharmacy_dashboard  # Add this import
from backend.views import add_medicine  # Add this import
# from backend.views import added_medicine  # Add this import

urlpatterns = [
    path('', hello, name='home'),
    path("admin-portal/", admin_portal, name="admin-portal"),
    path("admin-login/", admin_login, name="admin-login"),
    path("register-doctor/", register_doctor, name="register-doctor"),
    path("register-patient/", register_patient, name="register-patient"),
    path("doctor/", doctor_portal, name="doctor-portal"),
    path("doctor-login/", doctor_login, name="doctor-login"),
    path("logout/", Logout, name="logout"),
    path("pharmacy-login/", pharmacy_login, name="pharmacy_login"),
    path('otp-validation/', otp_validation, name="otp-validation"),
    path('pharmacy-register/', pharmacy_register, name='pharmacy-register'),
    path('pharmacy-dashboard/', pharmacy_dashboard, name='pharmacy-dashboard'),
    path('add-medicine/', add_medicine, name='add_medicine'),
    # path('added-medicines/', added_medicine, name='added_medicines'),
]