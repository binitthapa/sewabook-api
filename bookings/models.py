from django.db import models
from django.conf import settings
# Create your models here.
class Service(models.Model):
    provider = models.ForeignKey(settings.AUTH_USER_MODEL, 
                                 on_delete=models.CASCADE,
                                 related_name='services')
    title = models.CharField(max_length=150)
    description = models.TextField()
    category = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration_minutes = models.PositiveBigIntegerField(default=60)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - Rs. {self.price}"

class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELED = 'CANCELED', 'Canceled'

    customer = models.ForeignKey(settings.AUTH_USER_MODEL,
                                  on_delete=models.CASCADE,
                                  related_name='bookings',)
    service = models.ForeignKey(
                                Service,
                                 on_delete=models.CASCADE,
                                 related_name='bookings',)
    booking_date = models.DateField()
    booking_time = models.TimeField()
    notes = models.TextField(blank=True , default="")
    status = models.CharField(
        max_length=20,
        choices= Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Booking #{self.id}: {self.customer.username} -> {self.service.title}"

class Payment(models.Model):
    class Status(models.TextChoices):
        INITIATED = 'INITIATED' , 'Initiated'
        COMPLETED = 'COMPLETED' , 'Completed'
        FAILED = 'FAILED' , 'Failed'
    booking = models.OneToOneField(Booking , 
                                       on_delete=models.CASCADE,
                                       related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    pidx = models.CharField(max_length=100 , unique=True, blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.INITIATED
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"payment for booking #{self.booking.id} - {self.status}"


    