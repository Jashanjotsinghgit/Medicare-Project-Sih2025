from django.shortcuts import render, HttpResponse
from .models import users_collection
# Create your views here.

def hello(request):
    users_collection.insert_one({"name": "jashan","age":18})
    users = users_collection.find()
    return HttpResponse(users)

def doctor_portal(request):
    print("Doctor portal accesed")
    return render(request,'doctor-portal/index.html')

def admin_portal(request):
    print("Admin portal accesed")
    return render(request,'admin-portal/index.html')

def pharmacy_portal(request):
    print("Pharmacy portal accesed")
    return render(request,'pharmacy-portal/index.html')