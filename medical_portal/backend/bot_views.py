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
        


# from django.http import JsonResponse
# from transformers import TFAutoModelForSequenceClassification, AutoTokenizer
# import tensorflow as tf
# import numpy as np
# import json

# # Load model at startup
# MODEL_NAME = "Zabihin/Symptom_to_Diagnosis"
# tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
# model = TFAutoModelForSequenceClassification.from_pretrained(MODEL_NAME)

# # Sample labels - replace with actual from the model
# LABELS = [
#     "Flu", "Migraine", "Heart Disease", "Common Cold",
#     "Diabetes", "Hypertension", "COVID-19", "Asthma",
#     "Pneumonia", "Gastritis", "Anxiety"
# ]

# def predict_diagnosis(request):
#     if request.method == "POST":
#         data = json.loads(request.body)
#         symptom_text = data.get("symptoms", "")

#         if not symptom_text:
#             return JsonResponse({"error": "No symptoms provided"}, status=400)

#         # Tokenize and predict
#         inputs = tokenizer(symptom_text, return_tensors="tf", truncation=True, padding=True)
#         outputs = model(inputs)
#         predictions = tf.nn.softmax(outputs.logits, axis=-1)

#         # Extract top 3 probable conditions
#         top_indices = np.argsort(predictions.numpy()[0])[::-1][:3]
#         top_conditions = [
#             {"condition": LABELS[i], "probability": float(predictions[0][i])}
#             for i in top_indices
#         ]

#         return JsonResponse({
#             "symptoms": symptom_text,
#             "predictions": top_conditions
#         })

#     return render(request,"index2.html")
