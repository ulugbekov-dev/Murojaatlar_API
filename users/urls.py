from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import JWTLoginView, ProfileView, RegisterView, TokenLoginView, TokenLogoutView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("me/", ProfileView.as_view(), name="me"),
    path("token/", TokenLoginView.as_view(), name="token"),
    path("token/logout/", TokenLogoutView.as_view(), name="token-logout"),
    path("jwt/", JWTLoginView.as_view(), name="jwt"),
    path("jwt/refresh/", TokenRefreshView.as_view(), name="jwt-refresh"),
]
