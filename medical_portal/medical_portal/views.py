from django.shortcuts import render
from django.http import HttpResponse
# Create your views here.
# Portal Views

def home(request):
    return HttpResponse("Welcome, you are in Admin Portal")