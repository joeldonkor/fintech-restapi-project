import uuid

from django.db import models


# Create your models here.

ACCOUNT_TYPE_CHOICES = [
    ('savings', 'Savings'),
    ('checking', 'Checking'),
]

STATUS_CHOICES = [
    ('active', 'Active'),
    ('frozen', 'Frozen'),
    ('closed', 'Closed'),
]

class Accounts(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey('authentication.Customers', on_delete=models.CASCADE)
    account_number = models.CharField(max_length=20, unique=True, null=False)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPE_CHOICES, null=False)
    currency = models.CharField(max_length=3, null=False)
    available_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    ledger_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)