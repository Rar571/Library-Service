from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.views import UserViewSet, ManageUserView


app_name = "users"

urlpatterns = [
    path("", UserViewSet.as_view(), name="register"),
    path("token/", TokenObtainPairView.as_view(), name="get_token"),
    path("token/refresh/", TokenRefreshView.as_view(), name="refresh_token"),
    path("me/", ManageUserView.as_view(), name="user_info"),
]