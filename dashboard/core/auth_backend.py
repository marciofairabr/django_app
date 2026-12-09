from django.contrib.auth import authenticate
from django_auth_ldap.backend import LDAPBackend
from django.contrib.auth.backends import ModelBackend

class HybridAuthBackend:
    def authenticate(self, request, username=None, password=None):

        # 1. tenta LDAP primeiro
        ldap_user = LDAPBackend().authenticate(request, username=username, password=password)
        if ldap_user:
            return ldap_user

        # 2. fallback local
        return ModelBackend().authenticate(request, username=username, password=password)