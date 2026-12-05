from rest_framework import permissions
class IsProviderOrReadOnly(permissions.BasePermission): #IsProviderOrReadOnly means (The user must be a provider.Other users can only read the data.)
    message = "Only service providers can create or modify services"
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS: #if the user is trying to read data. safe methods contains('GET', 'HEAD', 'OPTIONS)
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == 'PROVIDER'
        )

class IsServiceOwnerOrReadOnly(permissions.BasePermission): #Provider A should not be able to edit or delete Provider B's service.
    message = 'You can only modify your own services'
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.provider == request.user

class IsCustomer(permissions.BasePermission):
    message = "Only customer can book a service"
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role=='CUSTOMER'
        )

class IsBookingParticipant(permissions.BasePermission):
    message = "you do not have permissions to access this booking."
    def has_object_permission(self, request, view, obj):
        return(
            obj.customer==request.user
            or obj.service.provider==request.user
        )
    

    