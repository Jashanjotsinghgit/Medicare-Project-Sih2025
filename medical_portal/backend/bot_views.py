from django.shortcuts import render, HttpResponse
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import requests
from django.conf import settings
import os

# Create your views here.
aiApiKey = os.getenv("AI_API_KEY")

@csrf_exempt
def query(request):
    """
    Handles two cases:
    - GET -> Render the index.html page
    - POST -> Process AJAX request and return AI response
    """
    if request.method == "GET":
        return render(request, "index.html")

    if request.method == 'POST':
        try:
            # Decode the JSON payload from the request body
            data = json.loads(request.body)
            symptoms = data.get('symptoms', '')

            if not symptoms:
                return JsonResponse({"answer": "Please provide your symptoms."}, status=400)

            # Construct the payload for the Gemini API call
            # The 'contents' and 'parts' structure is crucial for the API to work.
            system_prompt = (
                 "You are a helpful assistant for general health information. "
            "Please provide general information, some home remedies, and instant relief methods based on the user's symptoms. "
            "Always include a strong disclaimer at the beginning and end of your response, "
            "advising the user to consult a healthcare professional. "
            "Your response should be concise, breif and easy to understand."
            )

            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": f"{system_prompt}\n\nUser Symptoms: {symptoms}"}
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.5,
                    "maxOutputTokens": 1024,
                }
            }
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={aiApiKey}"
            
            # Make the API call to Gemini
            response = requests.post(url, headers={'Content-Type': 'application/json'}, json=payload, timeout=20)
            response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)

            gemini_data = response.json()
            # Extract the text from the Gemini response
             # Check for safety ratings or block reasons from the API
            if 'promptFeedback' in gemini_data and 'blockReason' in gemini_data['promptFeedback']:
                # The model was blocked by safety settings
                answer = "Sorry, I am unable to provide information for that query due to safety policies. Please rephrase your request or consult a medical professional."
            elif gemini_data.get('candidates'):
                # Extract the text from the Gemini response if candidates exist
                answer = gemini_data['candidates'][0].get('content', {}).get('parts', [{}])[0].get('text', 'No response from AI.')
            else:
                # Handle cases where the response is unexpectedly empty
                answer = 'No response from AI.'

            return JsonResponse({"answer": answer})

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        except requests.exceptions.RequestException as e:
            return JsonResponse({"error": f"API request failed: {e}"}, status=500)
        except Exception as e:
            return JsonResponse({"error": f"An unexpected error occurred: {e}"}, status=500)
        
from django.http import JsonResponse
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import tensorflow as tf
import numpy as np
import json
import torch

def predict_diagnosis(request):
    if request.method == "POST": 
# Model name
        try: 
            sym = request.POST.get('symptoms')
            model_name = "OzzeY72/biobert-symptom2disease"

            # Manual mapping of indices to disease names
            id2disease = {
                0: "Allergy",
                1: "Asthma",
                2: "Bronchitis",
                3: "Chickenpox",
                4: "Common Cold",
                5: "COVID-19",
                6: "Dengue",
                7: "Diabetes",
                8: "Flu",
                9: "Hypertension",
                10: "Influenza",
                11: "Malaria",
                12: "Migraine",
                13: "Pneumonia",
                14: "Sinusitis",
                15: "Tuberculosis",
                16: "Typhoid",
                17: "Urinary Tract Infection",
                18: "Hepatitis",
                19: "Gastroenteritis",
                20: "Heart Disease",
                21: "Arthritis",
                22: "Anemia",
                23: "Epilepsy",
                24: "Depression"
            }

            # Load tokenizer and model
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForSequenceClassification.from_pretrained(model_name)

            inputs = tokenizer(sym, return_tensors="pt")

                # Predict
            with torch.no_grad():
                outputs = model(**inputs)

                # Get predicted class index
            predicted_class_idx = torch.argmax(outputs.logits, dim=1).item()

                # Get predicted disease
            predicted_diagnosis = id2disease.get(predicted_class_idx, str(predicted_class_idx))

            return JsonResponse({"success":True, 'symptoms': predict_diagnosis})
        except Exception as e:
            return JsonResponse({"success":False, 'error': "Something Went Wrong"})
            # Output the single decision
    return render(request,"index2.html")

