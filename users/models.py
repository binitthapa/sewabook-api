from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = 'CUSTOMER' , 'Customer'
        PROVIDER = 'PROVIDER' , 'Provider'
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=10 , null=True, unique=True, blank=True)
    role = models.CharField(
            max_length=20, 
            choices=Role.choices,
            default=Role.CUSTOMER
        )

    def __str__(self):
            return f"{self.username} ({self.Role})"