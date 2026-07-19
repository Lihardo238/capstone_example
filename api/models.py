from django.db import models
import uuid

# Create your models here.

class User(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    password = models.CharField(max_length=128)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'users'

class Article(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    name = models.CharField(max_length=100, blank=False, null=False)
    cause = models.CharField(max_length=255, blank=True, null=True)
    disease = models.ForeignKey(
        "Disease",
        on_delete = models.CASCADE,
        related_name = "deases_articles",
        blank = False,
        null = False
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'article'

class Disease(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    name = models.CharField(max_length=100, blank=False, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table= 'disease'

class PredictionHistory(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    user = models.ForeignKey(
        "User",
        on_delete = models.CASCADE,
        related_name = "user_own",
        blank = False,
        null = False
    )
    file_path = models.CharField(max_length=255, blank=False, null=False)
    detected_disease = models.ForeignKey(
        "Disease",
        on_delete = models.CASCADE,
        related_name = "detected_disease",
        blank = False,
        null = False
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'predict_history'

__all__ = [
    "User",
    "Article",
    "Disease",
    "PredictionHistory",
]