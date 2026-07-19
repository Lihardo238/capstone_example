from rest_framework import serializers
from api.models import User

class UserMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User 
        fields = ['id', 'name', 'email']
