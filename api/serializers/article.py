from rest_framework import serializers
from api.models import Article
from api.serializers.disease import DiseaseMasterSerializer

class ArticleMasterSerializer(serializers.ModelSerializer):
    disease = DiseaseMasterSerializer(read_only=True)

    class Meta:
        model = Article
        fields = "__all__"