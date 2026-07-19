from rest_framework import serializers
from api.models. import User

class RegistUserSerializer(serializers.ModelSerializer):
    # 1. Explicitly make password write-only so it's never returned in API responses
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        min_length=8  # Good practice for security validation
        max_length=12
    )

    class Meta:
        model = User
        # 2. Only expose fields needed in the request body for registration
        fields = ['email', 'name', 'password']