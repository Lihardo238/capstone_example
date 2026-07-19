from django.urls import path

from api.views import (
    ArticleDetailView,
    ArticleListView,
    DiseaseArticleListView,
    LoginView,
    PredictView,
    PredictionHistoryView,
    RegisterView,
)


urlpatterns = [
    path("auth/login", LoginView.as_view(), name="auth-login"),
    path("auth/register", RegisterView.as_view(), name="auth-register"),
    path("predict", PredictView.as_view(), name="predict"),
    path("predict/history", PredictionHistoryView.as_view(), name="predict-history"),
    path("articles", ArticleListView.as_view(), name="article-list"),
    path("articles/<uuid:article_id>", ArticleDetailView.as_view(), name="article-detail"),
    path(
        "articles/<uuid:disease_id>/disease",
        DiseaseArticleListView.as_view(),
        name="disease-article-list",
    ),
]
