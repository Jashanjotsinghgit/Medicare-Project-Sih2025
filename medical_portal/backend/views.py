from django.shortcuts import render, HttpResponse, redirect
from .models import users_collection, doctors_collection, admin_collection, patients_collection,medicines_collection
from medical_portal.db_connection import get_next_dr_id, get_next_appt_id, get_next_patient_id, get_next_pharmacist_id
import datetime
from django.http import JsonResponse, HttpResponseRedirect
import json
from django.contrib.auth import logout
from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import now
from .utils import otp_forward
from .models import pharmacists_collection
# Create your views here.

def hello(request):
    # users_collection.insert_one({"name": "Manya","age":18})
    # users = users_collection.find()
    return render(request,'home/index.html')

def doctor_login(request):
    # new_doctor = {
    #         "name": "Jashan",
    #         "doctorId" : "DOC012",
    #         "password": "123",
    #         "mobile": "9182736450",
    #         "qualification": "M.D., F.A.C.S.",
    #         "specialty": "Cardiology",
    #         "department": "Internal Medicine",
    #         "bio": "Dr. Rodriguez is a board-certified cardiologist with over 15 years of experience specializing in interventional cardiology and cardiac rhythm disorders. He is dedicated to patient education and believes in a holistic approach to heart health.",
    #         "photo": "https://example.com/photos/aris_rodriguez.jpg",
    #         "dob": datetime.datetime(1978, 5, 20),
    #         "gender": "male",
    #         "email": "a@exp.com",
    #         "medicalLicenseId": "MD12345",
    #         "createdAt": datetime.datetime.utcnow(),
    #         "updatedAt": datetime.datetime.utcnow()
    #     }
    # doctors_collection.insert_one(new_doctor)
    if request.method == "POST":
        try:
            # Decode the JSON data from the request body
            data = json.loads(request.body.decode('utf-8'))
            doctor_email = data.get('email')
            doctor_pass = data.get('password')
            
            # Search the database for a matching doctor
            doctor_doc = doctors_collection.find_one({
                "email": doctor_email,
                "password": doctor_pass
            })

            if doctor_doc:
                # Doctor found, return a success JSON response
                # You can also store session data here if needed
                request.session['user_id'] = str(doctor_doc['doctorId'])
               
                print(request.session.get('user_id'))
                return JsonResponse({"success": True, "message": "Login successful!"})
            else:
                # No matching doctor, return a failure JSON response
                return JsonResponse({"success": False, "message": "Invalid email or password."}, status=401)
        
        except json.JSONDecodeError:
            return JsonResponse({"success": False, "message": "Invalid JSON format."}, status=400)
    
    return render(request,'doctor-portal/doctor_login.html')

def doctor_portal(request):
    user_id_str = request.session.get('user_id')
    if not user_id_str:
        print("reached here but not redirecting")
        # If the user ID isn't in the session, they are not logged in
        return redirect('doctor-login')

    doctor_doc = doctors_collection.find_one({"doctorId": user_id_str})
    doctor = {
        "name": doctor_doc['name'],
        "specialty": doctor_doc['specialty'],
        "qualification": doctor_doc['qualification'],
        "bio": doctor_doc['bio'],
        "dept" : doctor_doc['department'],
        "email": doctor_doc['email'],
        "mobile": doctor_doc['mobile']
    }
    appointments = [
        {"patientName": "Rohit Sharma", "symptoms": "Chest pain", "date": "2025-09-04 10:00", "status": "pending"},
        {"patientName": "Anita Devi", "symptoms": "High BP", "date": "2025-09-05 11:00", "status": "completed"},
    ]

    return render(request, "doctor-portal/doctor_dashboard.html", {
        "doctor": doctor,
        "appointments": appointments,
        "total_appointments": len(appointments),
        "pending_appointments": sum(1 for a in appointments if a["status"] == "pending"),
    })

# def doctor_logout(request):
#     # This clears session data
#     logout(request)  
#     return redirect("doctor-login") 

def admin_login(request):
    if request.method == "POST":
        try:
            # Decode the JSON data from the request body
            data = json.loads(request.body.decode('utf-8'))
            admin_id = data.get('adminId')
            admin_pass = data.get('password')

            # Search the database for a matching doctor
            admin_doc = admin_collection.find_one({
                "id": admin_id,
                "password": admin_pass
            })
            
            if admin_doc:
                # Doctor found, return a success JSON response
                # You can also store session data here if needed
                request.session['admin_id'] = str(admin_doc['id'])
                print(request.session.get('admin_id'))
                return JsonResponse({"success": True, "message": "Login successful!"})
            else:
                # No matching doctor, return a failure JSON response
                return JsonResponse({"success": False, "message": "Invalid email or password."}, status=401)
        
        except json.JSONDecodeError:
            return JsonResponse({"success": False, "message": "Invalid JSON format."}, status=400)
   
    return render(request,'admin-portal/admin_login.html')

def admin_portal(request):
    admin_id_str = request.session.get('admin_id')
    if not admin_id_str:
        # If the user ID isn't in the session, they are not logged in
        return redirect('admin-login')
    return render(request,'admin-portal/admin_dashboard.html')


@csrf_exempt
def register_doctor(request):
    if request.method == "POST":
            data = request.POST  # form fields
            file = request.FILES.get("photo")  # if doctor uploads photo
            doctor_email = data.get('email')
            doctor_phone = data.get('phone')
            # Search the database for a matching doctor
            doctor_doc = doctors_collection.find_one({
                "email": doctor_email,
                "mobile": doctor_phone
            })
         
            if not doctor_doc: 
                try: 
                    doctor = {
                        "name": data.get("name"),
                        "doctorId": get_next_dr_id(),   # simple auto ID
                        "gender" : data.get("gender"),
                        "password": data.get("password"),
                        "dob" : data.get("dateOfBirth"),
                        "mobile": data.get("phone"),
                        "email" : data.get("email"),
                        "qualification": data.get("qualification"),
                        "specialty": data.get("specialty"),
                        "department": data.get("department"),
                        "bio": data.get("bio"),
                        # "photo": file.name if file else None,
                        "medicalLicenseId": data.get("medicalLicenseId") if data.get("medicalLicenseId") else None,
                    }
                    # Generate OTP
                    otp_response = otp_forward(doctor_phone)
                    if otp_response[0] == True:
                        otp = otp_response[2]
                        # Save patient data + otp in session
                        request.session['pending_data'] = doctor
                        request.session['otp'] = otp
                        # Call SMS API here (Twilio, MSG91, etc.)
                        print(f"OTP for {doctor_phone}: {otp}")  # replace with actual SMS send
                        return JsonResponse({"success": True, "message": "OTP sent to phone. Please verify."})
                    else:
                        return JsonResponse({"success": False, "message":  otp_response[1]})
                except Exception as e:
                    return JsonResponse({"success": False, "message": str(e)}, status=500)
            else: 
                return JsonResponse({"success": False, "message": "Doctor already Existed with same email or phone"})
    return JsonResponse({"error": "Invalid request"}, status=400)


@csrf_exempt
def register_patient(request):
    if request.method == "POST":
        data = request.POST
        file = request.FILES.get("photo")  # if patient uploads photo
        dob = data.get('dateOfBirth')
        phone = data.get('phone')
        # Search the database for a matching doctor
        patient_doc = patients_collection.find_one({
            "dob": dob,
            "mobile": phone
        })    
        if not patient_doc: 
            try:
                patient = {
                    "name": data.get("name"),
                    "patientId": get_next_patient_id(),
                    "password": data.get("password"),
                    "dob": data.get("dateOfBirth"),
                    "gender": data.get("gender"),
                    "phone": data.get("phone"),
                    "email": data.get("email") if data.get("email") else None,
                    "address": data.get("address"),
                    "photo": file.name if file else None,
                }
                # Generate OTP
                otp_response = otp_forward(phone)
                if otp_response[0] == True:
                        otp = otp_response[2]
                        # Save patient data + otp in session
                        request.session['pending_data'] = patient
                        request.session['otp'] = otp
                        # Call SMS API here (Twilio, MSG91, etc.)
                        print(f"OTP for {phone}: {otp}")  # replace with actual SMS send
                        return JsonResponse({"success": True, "message": "OTP sent to phone. Please verify."})
                else:
                    return JsonResponse({"success": False, "message":  otp_response[1]})
            except Exception as e:
                print(e)
                return JsonResponse({"success": False, "error": str(e)}, status=500)
        else:
            print(patient_doc)
            return JsonResponse({"success": False, "message": "Patient Already Exits !!"})
    return JsonResponse({"error": "Invalid request"}, status=400)


def otp_validation(request):
    stored_otp = request.session.get("otp")
    pending_data = request.session.get("pending_data")
    if not stored_otp or not pending_data:
        return redirect('admin-portal')
    
    if request.method == "POST":
            entered_otp = request.POST.get("otp")
            print(entered_otp,stored_otp)
            if entered_otp == str(stored_otp):
                returnPage = ""
                # Save to DB
                print("hello")
                try:
                    if "pharmacistId" in pending_data:
                        print("world")
                        returnPage = "pharmacy"
                        pending_data["createdAt"] = datetime.datetime.utcnow() 
                        pharmacists_collection.insert_one(pending_data)
                    else:
                        print("HI")
                        dob_string = pending_data['dob']
                        dob_date_object = datetime.datetime.strptime(dob_string, '%Y-%m-%d')
                        pending_data['dob'] = dob_date_object
                        pending_data["createdAt"] = datetime.datetime.utcnow() 
                        if pending_data["patientId"]:
                            returnPage = "patient"
                            patients_collection.insert_one(pending_data)
                        elif pending_data["doctorId"]:
                            returnPage = "doctor"
                            doctors_collection.insert_one(pending_data)

                except Exception as e:
                    print("jashan")
                    print(e)
                    return JsonResponse({"success": False, "error": str(e)}, status=500)
                # Clear session
                del request.session['pending_data']
                del request.session['otp']

                return JsonResponse({"success": True, "message": "Registered Successfully", "forward": returnPage})
            else:
                return JsonResponse({"success": False, "message": "Invalid OTP, try again."})

    return render(request, "home/otp_validation.html")


def pharmacy_portal(request):
    print("Pharmacy portal accesed")
    return render(request,'pharmacy-portal/pharmacy-portal.html')


def pharmacy_login(request):
    # Example: Insert a sample pharmacist (for testing/demo purposes)
    # pharmacists_collection.insert_one({
    #     "name": "Ananya Gupta",
    #     "email": "ananya@example.com",
    #     "password": "ananyapass",
    #     "phone": "9876500006",
    #     "gender": "female",
    #     "shopName": "Ananya Medicals",
    #     "address": "45 City Plaza, Pune, MH",
    #     "aadhar": "123456789006",
    #     "photo": "https://example.com/photos/ananya_gupta.jpg",
    #     "createdAt": datetime.datetime(2025, 9, 13, 10, 25, 0),
    #     "updatedAt": datetime.datetime(2025, 9, 13, 10, 25, 0)
    # })

    if request.method == "POST":
        try:
            data = json.loads(request.body.decode('utf-8'))
            shop_name = data.get("shop_name")
            email = data.get("email")
            password = data.get("password")

            pharmacy_doc = pharmacists_collection.find_one({
                "shopName": shop_name,
                "email": email,
                "password": password
            })
            if pharmacy_doc:
                request.session['pharmacist_id'] = str(pharmacy_doc.get('_id'))
                return JsonResponse({"success": True, "message": "Login successful"})
            else:
                return JsonResponse({"success": False, "message": "Invalid credentials"}, status=401)
        except Exception as e:
            return JsonResponse({"success": False, "message": "Error: " + str(e)}, status=500)
    return render(request, "pharmacy-portal/pharmacy_login.html")
    

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            shop_name = data.get("shop_name")
            email = data.get("email")
            password = data.get("password")

            try:
                # Replace Pharmacy.objects.get with your actual pharmacy collection query
                pharmacy_doc = pharmacists_collection.find_one({
                    "shop_name": shop_name,
                    "email": email,
                    "password": password
                })
                if not pharmacy_doc:
                    raise Exception("Invalid credentials")
                return JsonResponse({"success": True, "message": "Login successful"})
            except Exception:
                return JsonResponse({"success": False, "message": "Invalid credentials"}, status=400)
                return JsonResponse({"success": False, "message": "Invalid credentials"}, status=400)
        except Exception as e:
            return JsonResponse({"success": False, "message": "Error: " + str(e)}, status=500)
    return render(request, "pharmacy-portal/pharmacy_login.html")

@csrf_exempt
def pharmacy_register(request):
    if request.method == "POST":

        print("outside try")
        try:
            print("Hello world")
            name = request.POST.get("name")
            email = request.POST.get("email")
            password = request.POST.get("password")
            phone = request.POST.get("phone")
            gender = request.POST.get("gender")
            shop_name = request.POST.get("shop_name")
            address = request.POST.get("address")
            aadhar = request.POST.get("aadhar")
            photo = request.FILES.get("photo")

            # Check if pharmacist with same email or aadhar already exists in MongoDB
            if pharmacists_collection.find_one({"email": email, "aadhar": aadhar}):
                return JsonResponse({"success": False, "message": "User already exists with this email or aadhar"}, status=400)
            print("Hello world xxxxx")

            pharmacist = {
                "name": name,
                "pharmacistId": get_next_pharmacist_id(),
                "email": email,
                "password": password,
                "phone": phone,
                "gender": gender,
                "shopName": shop_name,
                "address": address,
                "aadhar": aadhar,
                "photo": photo.name if photo else "",
          
            }
            # No need to call pharmacy.save() since we're using MongoDB's insert_one above
            # pharmacists_collection.insert_one(pharmacist) already saves the data
             # Generate OTP
            otp_response = otp_forward(phone)
            if otp_response[0] == True:
                        otp = otp_response[2]
                        # Save patient data + otp in session
                        request.session['pending_data'] = pharmacist
                        request.session['otp'] = otp
                        # Call SMS API here (Twilio, MSG91, etc.)
                        print(f"OTP for {phone}: {otp}")  # replace with actual SMS send
                        return JsonResponse({"success": True, "message": "OTP sent to phone. Please verify."})
            else:
                    return JsonResponse({"success": False, "message":  otp_response[1]})
        except Exception as e:
            print(e)
            return JsonResponse({"success": False, "message": "Error: " + str(e)}, status=500)
    return render(request, "pharmacy-portal/pharmacy_register.html")

def pharmacy_dashboard(request):
    return render(request, "pharmacy-portal/pharmacy_dashboard.html")

def add_medicine(request):
    medicines_collection.insert_one({"name": "Saridon"})
    if request.method == "POST":
        name = request.POST["name"]
        packs = int(request.POST["packs"])
        individual = int(request.POST["individual"])
        # Save medicine to MongoDB 'medicines' collection
        pharmacists_collection.database['medicines'].insert_one({
            "name": name,
            "packs": packs,
            "individual": individual
        })
        return redirect("/pharmacy/added/")
    return render(request, "pharmacy-portal/add_medicine.html")

def added_medicines(request):
    # Replace Medicine.objects.all() with your MongoDB query
    medicines = list(pharmacists_collection.database['medicines'].find())
    return render(request, "pharmacy-portal/added_medicines.html", {"medicines": medicines})


def Logout(request):
    # This clears session data
    logout(request)  
    return redirect("home") 