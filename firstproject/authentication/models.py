import uuid

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager

# Create your models here.

CUSTOMER_TYPE_CHOICES = [
    ('individual', 'Individual'),
    ('business', 'Business'),
]

KYC_STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('verified', 'Verified'),
    ('rejected', 'Rejected'),
]

CUSTOMERS_STATUS_CHOICES = [
  ('active', 'Active'),
  ('suspended', 'Suspended'),
]

DEVELOPERS_STATUS_CHOICES = [
  ('active', 'Active'),
    ('revoked', 'Revoked'),
]


class CustomersManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


class Customers(AbstractBaseUser):
  id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
  customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPE_CHOICES, null=False, blank=False)
  first_name = models.CharField(max_length=50, null=False, blank=False)
  last_name = models.CharField(max_length=50, null=False, blank=False)
  email = models.EmailField(unique=True, null=False, blank=False)
  phone_number = models.CharField(max_length=20, null=True, blank=True)
  kyc_status = models.CharField(max_length=20, choices=KYC_STATUS_CHOICES, default='pending')
  status = models.CharField(max_length=20, choices=CUSTOMERS_STATUS_CHOICES, default='active')
  is_active = models.BooleanField(default=True)
  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)

  objects = CustomersManager()

  USERNAME_FIELD = 'email'
  REQUIRED_FIELDS = ['first_name', 'last_name']


# Registered third-party applications that can access the API
class DeveloperApps(models.Model):
  id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
  app_name = models.CharField(max_length=100, null=False, blank=False)
  client_id = models.CharField(max_length=100, unique=True, null=False, blank=False)
  client_secret_hash = models.TextField(null=False, blank=False)
  public_key = models.TextField(null=False, blank=False)
  webhook_url = models.URLField(null=True, blank=True)
  status = models.CharField(max_length=20, choices=DEVELOPERS_STATUS_CHOICES, default='active')
  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)


class OauthAccessTokens(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(Customers, on_delete=models.CASCADE)
    developer_app = models.ForeignKey(DeveloperApps, on_delete=models.CASCADE)
    access_token_hash = models.TextField(null=False, blank=False)
    scopes = models.JSONField(null=False, blank=False)
    expires_at = models.DateTimeField(null=False, blank=False)
    revoked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    # Added human-readable string representation
    def __str__(self):
        return f"Token for {self.customer.first_name} - App: {self.developer_app.app_name}"

    # --- ADD THIS NEW SECTION BELOW ---
    class Meta:
        indexes = [
            # This builds our 3-part composite filing cabinet
            models.Index(
                fields=['access_token_hash', 'revoked', 'expires_at'], 
                name='idx_oauth_token_lookup'
            ),
        ]
