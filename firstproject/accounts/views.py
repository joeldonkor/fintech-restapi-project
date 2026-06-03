from django.shortcuts import render
from .models import Accounts
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import random


def generate_unique_account_number():
    while True:
        account_number = str(random.randint(10**9, 10**10 - 1))
        if not Accounts.objects.filter(account_number=account_number).exists():
            return account_number


# Create your views here.

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_account(request):
    # Implementation for creating an account
    
    first_name = Accounts.objects.get(id=request.user.id).first_name
    last_name = Accounts.objects.get(id=request.user.id).last_name
    account_type = request.POST.get('account_type').strip()
    currency = request.POST.get('currency').strip()

    if not (account_type and currency):
        return Response({
            "type": "https://httpstatuses.com/400",
            "title": "Bad Request",
            "status": 400,
            "detail": "Missing required fields: account_type and currency.",
            "instance": request.path
        }, status=400)
    
    try:
        account = Accounts.objects.create(
            customer=request.user,
            account_number=generate_unique_account_number(),
            account_type=account_type,
            currency=currency
        )
        return Response({
            "id": str(account.id),
            "customer": f"{first_name} {last_name}",
            "account_number": account.account_number,
            "account_type": account.account_type,
            "currency": account.currency,
            "available_balance": str(account.available_balance),
            "ledger_balance": str(account.ledger_balance),
            "status": account.status,
            "created_at": account.created_at.isoformat(),
            "updated_at": account.updated_at.isoformat()
        }, status=201)
    
    except Exception as e:
        return Response({
            "type": "https://httpstatuses.com/500",
            "title": "Internal Server Error",
            "status": 500,
            "detail": f"An error occurred while creating the account: {str(e)}",
            "instance": request.path
        }, status=500)