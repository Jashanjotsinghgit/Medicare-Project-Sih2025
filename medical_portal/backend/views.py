from django.shortcuts import render, HttpResponse
from .models import users_collection, doctors_collection
from medical_portal.db_connection import get_next_dr_id, get_next_appt_id, get_next_patient_id, get_next_pharmacist_id
import datetime
# Create your views here.

def hello(request):
    users_collection.insert_one({"name": "jashan","age":18})
    users = users_collection.find()
    return HttpResponse(users)

def doctor_portal(request):
    print("Doctor portal accesed")
    new_doctor = {
    "name": "Dr. Aris Rodriguez",
    "password": "hashed_password_1",
    "mobile": "9182736450",
    "qualification": "M.D., F.A.C.S.",
    "specialty": "Cardiology",
    "department": "Internal Medicine",
    "bio": "Dr. Rodriguez is a board-certified cardiologist with over 15 years of experience specializing in interventional cardiology and cardiac rhythm disorders. He is dedicated to patient education and believes in a holistic approach to heart health.",
    "photo": "https://example.com/photos/aris_rodriguez.jpg",
    "dob": datetime.datetime(1978, 5, 20),
    "gender": "male",
    "email": "aris.rodriguez@example.com",
    "medicalLicenseId": "MD12345",
    "createdAt": datetime.datetime.utcnow(),
    "updatedAt": datetime.datetime.utcnow()
  }
    doctors_collection.insert_one(new_doctor)
    doctors_collection.update_one({"name" : new_doctor["name"]}, {"$set": { "doctorId" : get_next_dr_id()}})
    return render(request,'doctor-portal/index.html',{'doctor': new_doctor})

def admin_portal(request):
    print("Admin portal accesed")
    return render(request,'admin-portal/index.html')

def pharmacy_portal(request):
    print("Pharmacy portal accesed")
    return render(request,'pharmacy-portal/index.html')