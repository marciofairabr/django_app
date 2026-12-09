from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django_auth_ldap.backend import LDAPBackend

User = get_user_model()


class LDAPOrLocalBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):

        # 1. tenta LDAP primeiro
        ldap_backend = LDAPBackend()

        user = ldap_backend.authenticate(
            request,
            username=username,
            password=password
        )

        if user:
            return user

        # 2. fallback local (DB)
        try:
            user = User.objects.get(username=username)

            if user.check_password(password):
                return user

        except User.DoesNotExist:
            return None

        return None