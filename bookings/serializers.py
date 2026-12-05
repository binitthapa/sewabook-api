from django.utils import timezone
from rest_framework import serializers
from .models import Booking, Service
class ServiceSerializers(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.username', read_only=True)
    class Meta:
        model=Service
        field=[
            'id',
            'provider',
            'provider_name',
            'title',
            'description',
            'category',
            'price',
            'duration_minutes',
            'is_active',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'provider', 'created_at', 'updated_at']

        def validate_price(self, value):
            if value<=0:
                raise serializers.ValidationErrorr("The price must be greater than zero.")
            return value

        def validate_duration_minute(self, value):
            if value<=0:
                raise serializers.ValidationError('Duration must be atleast one minute.')
            return value

class BookingSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.username', read_only=True)
    service_title = serializers.CharField(source='service.username', read_only=True)
    service_price = serializers.CharField(source='service.price', max_digit=10, decimal_place=2, read_only=True)
    provider_name = serializers.CharField(source='service.provider.username', read_only=True)

    class Meta:
        Model=Booking
        fields=[
            'id',
            'customer',
            'customer_name',
            'service',
            'service_title',
            'service_price',
            'provider_name',
            'bboking_date',
            'booking_time',
            'notes',
            'status',
            'created_at',
            'updated_at'
        ]
        read_only=('id','customer','status','created_at','updated_at')

        def validate_service(self,value):
            if not value.is_active:
                raise serializers.ValidationError("The service is currently inactive and cannot be booked.")
            request = self.context.get('request')
            if request and value.provider==request.user:
                raise serializers.ValidationError("You cannot book your own service")
            return value
        def validate_booking_time(self,value):
            if value<timezone.localdate():
                raise serializers.ValidationError("Booking date cannot be in the past")
            return value

class BookingStatusSerializer(serializers.ModelSerializer):
    ALLOWED_TRANSITIONS = {
        Booking.status.pending :{
            'provider':[Booking.status.CONFIRMED, Booking.status.CANCELED],
            'CUSTOMER': [Booking.Status.CANCELED]
        },
        Booking.Status.CONFIRMED: {
            'PROVIDER': [Booking.Status.COMPLETED, Booking.Status.CANCELED],
            'CUSTOMER': [Booking.Status.CANCELED]
        },
        Booking.Status.COMPLETED: {
            'PROVIDER': [],
            'CUSTOMER': []
        },
        Booking.Status.CANCELED: {
            'PROVIDER': [],
            'CUSTOMER': []
        }   
    }

    class Meta:
        Model = Booking
        fields=['status']

    def validate_status(self,new_status):
        booking=self.instance
        user=self.context['request'].user
        current_status=booking.status

        if new_status == current_status:
            raise serializers.ValidationError(f"Booking is already {current_status}.")
        allowed_for_role=self.ALLOWED_TRANSITIONS.get(current_status,{}).get(user.role,[])

        if new_status not in allowed_for_role:
            raise serializers.ValidationError(
                f"As a {user.role}, you cannot change the status from {current_status} to {new_status}"
            )
        return new_status

