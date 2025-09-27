from pymongo import MongoClient, ReturnDocument
import os

db_url = os.getenv("DATABASE_URL")
print(db_url)
client = MongoClient(db_url)
db = client.MedicareDB
print("Connected Successfully")
    
def get_db():
    return db
    
def get_next_dr_id():
    counter = db.counters.find_one_and_update(
        {"_id": "doctorId"},
        {"$inc": {"seq": 1}},
        return_document=ReturnDocument.AFTER
    )
    doctor_seq = counter["seq"]
    doctorId = f"DOC{doctor_seq:03d}"   # DOC001, DOC002...
    return doctorId

def get_next_patient_id():
    counter = db.counters.find_one_and_update(
        {"_id": "patientId"},
        {"$inc": {"seq": 1}},
        return_document=ReturnDocument.AFTER
    )
    patient_seq = counter["seq"]
    patient_Id = f"PAT{patient_seq:03d}"   # PAT001, PAT002...
    return patient_Id

def get_next_pharmacist_id():
    counter = db.counters.find_one_and_update(
        {"_id": "pharmacistId"},
        {"$inc": {"seq": 1}},
        return_document=ReturnDocument.AFTER
    )
    phr_seq = counter["seq"]
    phr_Id = f"PHR{phr_seq:03d}"   # PHR001, PHR002...
    return phr_Id

def get_next_appt_id():
    counter = db.counters.find_one_and_update(
        {"_id": "appointmentId"},
        {"$inc": {"seq": 1}},
        return_document=ReturnDocument.AFTER
    )
    appt_seq = counter["seq"]
    appt_Id = f"APP{appt_seq:03d}"   # APP001, APP002...
    return appt_Id