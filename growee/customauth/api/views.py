from rest_framework.response import Response
from rest_framework.views import APIView

from growee.customauth.authentication import EmailPasswordAuthentication
from growee.customauth.models import TokenSession


class LoginView(APIView):
    authentication_classes = (EmailPasswordAuthentication,)

    def post(self, request):
        user = request.user

        ip_address = request.META.get("REMOTE_ADDR")
        user_agent = request.headers.get("user-agent", "")

        # Create token session
        token_session = TokenSession.objects.create(
            user=user,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        return Response(
            {
                "token": token_session.token_key,
                "expires_at": token_session.expires_at,
                "user_id": user.id,
                "email": user.email,
            },
        )
