from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        required = True,
        write_only =  True,
        validators =  [validate_password],   
    )
    password2 = serializers.CharField(required = True, write_only = True)

    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'phone_number',
            'role',
            'password',
            'password2',
        )
    def validate_phone_number(self, value):
        if value in (None, ''):
            return None
        if not value.isdigit() or len(value)!=10:
            raise serializers.ValidationError(
                'Phone number must be exactly 10 digit'
            )
        return value
    def validate(self, attrs):
        if attrs['password']!= attrs['password2']:
            raise serializers.ValidationError(
                {'password2': 'passwords do not match.'}
            )
        return attrs
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'phone_number',
            'role',
            'date_joined',
        )
        read_only_fields = ('id', 'username', 'role', 'date_joined')