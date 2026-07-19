from rest_framework import serializers
from api.models import PredictionHistory
from api.serializers.disease import DiseaseMasterSerializer
from api.serializers.user import UserMasterSerializer

class PredictionHistoryMasterSerializer(serializers.ModelSerializer):
    user = UserMasterSerializer(read_only=True)
    detected_disease = DiseaseMasterSerializer(read_only=True)

    class Meta:
        model = PredictionHistory
        fields = "__all__"
