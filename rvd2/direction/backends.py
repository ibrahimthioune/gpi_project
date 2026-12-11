from django.contrib.auth.backends import ModelBackend
from .models import Client


class ClientBackend(ModelBackend):
    """
    Authentication backend for Client model.
    Allows users to log in with email or username.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get(Client.USERNAME_FIELD)

        if not username or password is None:
            return None

        # On utilise `filter().first()` pour éviter une MultipleObjectsReturned
        # si plusieurs comptes partagent le même email (le champ n'est pas unique).
        if '@' in username:
            user = Client.objects.filter(email__iexact=username).first()
        else:
            user = Client.objects.filter(username__iexact=username).first()

        if user is None:
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user

        return None

    def get_user(self, user_id):
        try:
            return Client.objects.get(pk=user_id)
        except Client.DoesNotExist:
            return None
