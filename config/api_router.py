from django.conf import settings
from django.urls.conf import path
from rest_framework.routers import DefaultRouter
from rest_framework.routers import SimpleRouter

from growee.customauth.api.views import LoginView
from growee.users.api.views import UserViewSet

router = DefaultRouter() if settings.DEBUG else SimpleRouter()

router.register("users", UserViewSet)

urlpatterns = [path(r"login/", LoginView.as_view(), name="login")]

app_name = "api"
urlpatterns += router.urls
