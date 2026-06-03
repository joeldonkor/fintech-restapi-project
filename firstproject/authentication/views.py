from urllib import request

from django.http import JsonResponse
from django.http import HttpResponse
from authentication.models import Customers, DeveloperApps, OauthAccessTokens
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.views.decorators.csrf import csrf_exempt
from django.views import View
import json
import re
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.hashers import check_password


# Create your views here.
@api_view(['GET'])
def greetings(request):
    if request.method == 'GET':
        return Response('Hello Joel')

# User Registration View
@api_view(['POST'])
def register(request):
    

    # Only POST allowed for creating a customer
    if request.method != 'POST':
        return Response({
            "type": "https://httpstatuses.com/405",
            "title": "Method Not Allowed",
            "status": 405,
            "detail": "Only POST method is allowed for this endpoint.",
            "instance": request.path
        }, status=405)

    customer_type = 'individual'
    first_name = request.data.get('first_name').strip()
    last_name = request.data.get('last_name').strip()
    email = request.data.get('email').strip()
    phone_number = request.data.get('phone_number').strip()
    plain_password = request.data.get('password').strip()

    # Required fields check
    if not (first_name and last_name and email and plain_password):
        return Response({'error': 'Missing required fields'}, status=400)

    # Validate email format
    try:
        validate_email(email)
    except ValidationError:
        return Response({'error': 'Invalid email format'}, status=400)

    # Check duplicate email
    if Customers.objects.filter(email=email).exists():
        return Response({'error': 'Email already exists'}, status=409)

    # Basic phone number validation (digits only, 10-15 length)
    if phone_number and not re.match(r'^\d{10,15}$', phone_number.replace('-', '').replace(' ', '')):
        return Response({'error': 'Invalid phone number format'}, status=400)

    # Password strength
    if len(plain_password) < 8:
        return Response({'error': 'Password must be at least 8 characters long'}, status=400)

    # Hash the password
    password = make_password(plain_password)

    # Create customer with error handling
    try:
        customer = Customers.objects.create(
            customer_type=customer_type,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone_number=phone_number,
            password=password
        )
    except Exception as e:
        return Response({'error': f'Registration failed: {str(e)}'}, status=400)

    return Response({'message': 'Customer registered successfully', 'id': customer.id}, status=201)


@csrf_exempt
@api_view(['POST'])
def signin(request):
    if request.method != 'POST':
        return Response({
            "type": "https://httpstatuses.com/405",
            "title": "Method Not Allowed",
            "status" : 405,
            "detail": "Only POST method is allowed for this endpoint.",
            "instance": request.path
        }, status=405)

    try:
        body = json.loads(request.body.decode('utf-8')) if request.body else {}
    except ValueError:
        body = {}

    email = (request.data.get('email') or body.get('email') or '').strip()
    plain_password = (request.data.get('password') or body.get('password') or '').strip()

    if not (email and plain_password):
        return Response({
            "type": "https://httpstatuses.com/400",
            "title": "Bad Request",
            "status": 400,
            "detail": "Email and password are required.",
            "instance": request.path
        }, status=400)

    customer = Customers.objects.filter(email=email).first()
    if customer is None:
        return Response({
            "type": "https://httpstatuses.com/404",
            "title": "Not Found",
            "status": 404,
            "detail": "Customer with this email does not exist. Please register first.",
            "instance": request.path
        }, status=404)

    if not check_password(plain_password, customer.password):
      return Response({
        "type": "https://httpstatuses.com/401",
        "title": "Unauthorized",
        "status": 401,
        "detail": "Invalid email or password.",
        "instance": request.path
    }, status=401)

    refresh = RefreshToken.for_user(customer)
    return Response({
        "message": "Sign-in successful",
        "customer_id": customer.id,
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
        "access_token": str(refresh.access_token),
        "refresh_token": str(refresh),
    }, status=200)

    
        