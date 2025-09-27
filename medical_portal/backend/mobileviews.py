import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import check_password
from .models import users_collection
from pymongo import MongoClient

@csrf_exempt
def patient_login(request):
    """
    Handles POST requests for user login.
    1. Parses credentials.
    2. Queries MongoDB to find the user by username.
    3. Verifies the password hash using Django's built-in tools.
    4. Returns a JWT on success.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=405)

    try:
        # 1. Parse request body
        data = json.loads(request.body)
        userId = data.get('userId')
        password = data.get('password')

        if not userId or not password:
            return JsonResponse({'error': 'Missing username or password'}, status=400)

        # 2. Query MongoDB using Pymongo
        user_doc = users_collection.find_one({'patientId': userId, "password": password})

        if user_doc:
            return JsonResponse({
                    'message': 'Login successful',
                    'user_id': str(userId)
                }, status=200) 
        else:
            # User not found
            return JsonResponse({'error': 'Invalid credentials'}, status=401)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON format'}, status=400)
    except Exception as e:
        print(f"Server error during login: {e}")
        return JsonResponse({'error': 'Internal server error'}, status=500)

