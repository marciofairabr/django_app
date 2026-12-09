from django.shortcuts import redirect

class LoginRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # NÃO bloquear login
        if request.path.startswith("/accounts/login/"):
            return self.get_response(request)

        # API não redireciona
        if request.path.startswith("/api/"):
            return self.get_response(request)

        if not request.user.is_authenticated:
            return redirect("/accounts/login/")

        return self.get_response(request)
        
class CustomMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response