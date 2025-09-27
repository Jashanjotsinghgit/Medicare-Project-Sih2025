from django.db import models
from medical_portal.db_connection import get_db
# Create your models here.

db = get_db()
users_collection = db.users
doctors_collection = db.doctors
patients_collection = db.patients  
admin_collection = db.admin
pharmacists_collection = db.pharmacists
medicines_collection = db.medicines