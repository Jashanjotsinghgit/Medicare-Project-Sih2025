from django.db import models
from medical_portal.db_connection import get_db
# Create your models here.

db = get_db()
users_collection = db['users']

class Doctor(models.Model):
    """
    A Django model representing a Doctor's profile.
    This model automatically maps to a database table.
    """
    
    # Personal and contact information
    name = models.CharField(max_length=255, help_text="The full name of the doctor.")
    
    # We use a CharField for doctorId as the default UUIDField is not prefixed.
    # The 'DR-' prefix should be handled in a view or a signal before saving.
    doctorId = models.CharField(max_length=255, unique=True, db_index=True, 
                                help_text="A unique ID for the doctor, e.g., DR-xxxx.")
    
    dob = models.DateField(null=True, blank=True, help_text="The doctor's date of birth.")
    
    # Using choices for the gender field is a good practice for data integrity.
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True, blank=True, 
                              help_text="The gender of the doctor.")
    
    mobile = models.CharField(max_length=20, help_text="The doctor's mobile number.")
    mobileVerified = models.BooleanField(default=False, help_text="Whether the mobile number has been verified.")
    email = models.EmailField(unique=True, null=True, blank=True, 
                              help_text="The doctor's email address.")
    
    # Professional details
    medicalLicenseId = models.CharField(max_length=255, unique=True, help_text="The unique medical license ID.")
    photo = models.CharField(max_length=255, null=True, blank=True, help_text="URL or path to the doctor's photo.")
    qualification = models.CharField(max_length=255, null=True, blank=True, help_text="The highest qualification of the doctor.")
    specialty = models.CharField(max_length=255, null=True, blank=True, help_text="The doctor's medical specialty.")
    department = models.CharField(max_length=255, null=True, blank=True, help_text="The department the doctor belongs to.")
    bio = models.TextField(null=True, blank=True, help_text="A short biography or description of the doctor.")
    
    # Timestamps
    createdAt = models.DateTimeField(auto_now_add=True, help_text="The timestamp when the record was created.")
    updatedAt = models.DateTimeField(auto_now=True, help_text="The timestamp when the record was last updated.")

    def __str__(self):
        return self.name