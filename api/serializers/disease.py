from rest_framework import serializers
from api.models import Disease

class DiseaseMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disease
        fields = ['id', 'name']