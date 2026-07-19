from pathlib import Path
import uuid

from django.contrib.auth.hashers import check_password
from django.core.files.storage import FileSystemStorage
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from api.authentication import HasAccessToken, JWTAuthentication, create_access_token
from api.models import Article, Disease, PredictionHistory, User
from api.serializers import (
    ArticleMasterSerializer,
    LoginSerializer,
    PredictionHistoryMasterSerializer,
    RegisterSerializer,
    UserMasterSerializer,
)
from api.services import predict_disease


def _auth_response(user, status_code=status.HTTP_200_OK):
    return Response(
        {
            "access_token": create_access_token(user),
            "token_type": "Bearer",
            "user": UserMasterSerializer(user).data,
        },
        status=status_code,
    )


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        return _auth_response(user, status.HTTP_201_CREATED)


class LoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()

        try:
            user = User.objects.get(email__iexact=email, is_active=True)
        except User.DoesNotExist:
            user = None

        if user is None or not check_password(
            serializer.validated_data["password"], user.password
        ):
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])
        return _auth_response(user)


class PredictView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [HasAccessToken]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        uploaded_file = request.FILES.get("file")
        if uploaded_file is None:
            return Response(
                {"file": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        suffix = Path(uploaded_file.name).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
            return Response(
                {"file": ["Upload a JPG, PNG, or WebP image."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        storage = FileSystemStorage(
            location=Path(__file__).resolve().parent.parent / "uploaded_images",
            base_url="/uploaded_images/",
        )
        filename = storage.save(f"{uuid.uuid4().hex}{suffix}", uploaded_file)
        absolute_path = storage.path(filename)

        try:
            disease_name = predict_disease(absolute_path)
            disease = Disease.objects.get(name__iexact=disease_name)
        except ValueError as exc:
            storage.delete(filename)
            return Response(
                {"file": [str(exc)]}, status=status.HTTP_400_BAD_REQUEST
            )
        except Disease.DoesNotExist:
            storage.delete(filename)
            return Response(
                {"detail": "The predicted disease has not been seeded."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except RuntimeError as exc:
            storage.delete(filename)
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception:
            storage.delete(filename)
            raise

        try:
            prediction = PredictionHistory.objects.create(
                user=request.user,
                file_path=f"uploaded_images/{filename}",
                detected_disease=disease,
            )
        except Exception:
            storage.delete(filename)
            raise
        return Response(
            PredictionHistoryMasterSerializer(prediction).data,
            status=status.HTTP_201_CREATED,
        )


class PredictionHistoryView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [HasAccessToken]

    def get(self, request):
        predictions = (
            PredictionHistory.objects.filter(user=request.user)
            .select_related("user", "detected_disease")
            .order_by("-created_at")
        )
        return Response(PredictionHistoryMasterSerializer(predictions, many=True).data)


class ArticleListView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        articles = Article.objects.select_related("disease").order_by("-created_at")
        return Response(ArticleMasterSerializer(articles, many=True).data)


class ArticleDetailView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, article_id):
        article = get_object_or_404(
            Article.objects.select_related("disease"), id=article_id
        )
        return Response(ArticleMasterSerializer(article).data)


class DiseaseArticleListView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, disease_id):
        get_object_or_404(Disease, id=disease_id)
        articles = (
            Article.objects.filter(disease_id=disease_id)
            .select_related("disease")
            .order_by("-created_at")
        )
        return Response(ArticleMasterSerializer(articles, many=True).data)
