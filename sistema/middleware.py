from django.shortcuts import redirect
from django.conf import settings
import re

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        
    def __call__(self, request):
        # Rutas que no requieren autenticación
        excluded_paths = [
            '/login/',
            '/logout/',
            '/static/',
            '/media/',
        ]
        
        # Verificar si la ruta actual está excluida
        path = request.path_info
        is_excluded = any(re.match(pattern, path) for pattern in excluded_paths)
        
        # Si no está excluida y no hay usuario en sesión, redirigir a login
        if not is_excluded and 'usuario' not in request.session:
            return redirect(settings.LOGIN_URL)
        
        response = self.get_response(request)
        return response