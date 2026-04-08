from django.contrib.auth.backends import ModelBackend
from .models import Buyer


class IDNumberBackend(ModelBackend):
    """Authenticate using National ID number instead of username."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            user = Buyer.objects.get(id_number=username)
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        except Buyer.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return Buyer.objects.get(pk=user_id)
        except Buyer.DoesNotExist:
            return None
