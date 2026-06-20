from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib.auth.models import AnonymousUser
import ast
from home.CurrentUserMiddleWare import set_current_user, clear_current_user

class LoginCheckMiddleWare(MiddlewareMixin):
    USER_TYPE_MODULES = {
        '1': ['home.views.admin_views'],
        '2': ['home.views.market_views'],
        '3': ['home.views.operation_views', 'home.training_status'],
        '5': ['home.views.qualification_views'],
        '6': ['home.views.aq_views'],
    }

    USER_TYPE_REDIRECT = {
        '1': 'topLeaders',
        '2': 'getLead',
        '3': 'getBatch',
        '5': 'getTrainerList',
        '6': 'codeMatrixView',
    }

    BASE_ALLOWED_MODULES = [
        'home.views.asset_views',
        'django.views.static',
    ]

    def process_view(self, request, view_func, view_args, view_kwargs):
        # Skip for API and training URLs
        if request.path.startswith('/api/') or request.path.startswith('/training/'):
            request.user = AnonymousUser()
            request._dont_enforce_csrf_checks = True
            set_current_user(request.user)  # store anonymous
            return None

        user = request.user

        # Redirect unauthenticated users
        if not user.is_authenticated:
            if request.path not in [reverse("login_page"), reverse("doLoginStepOne")]:
                return redirect("login_page")
            set_current_user(user)
            return None

        # ✅ Store current authenticated user
        set_current_user(user)

        # Allow all for superusers
        if getattr(user, "is_superuser", False):
            return None

        # Parse user_type safely
        user_types = []
        raw_type = getattr(user, "user_type", None)

        if raw_type is None:
            user_types = []
        elif isinstance(raw_type, int):
            user_types = [str(raw_type)]
        elif isinstance(raw_type, str):
            try:
                parsed = ast.literal_eval(raw_type)
                if isinstance(parsed, list):
                    user_types = [str(u) for u in parsed]
                else:
                    user_types = [str(parsed)]
            except Exception:
                user_types = [raw_type]
        elif isinstance(raw_type, list):
            user_types = [str(u) for u in raw_type]
        else:
            user_types = [str(raw_type)]

        allowed_modules = self.BASE_ALLOWED_MODULES.copy()
        for ut in user_types:
            allowed_modules.extend(self.USER_TYPE_MODULES.get(ut, []))

        module_name = view_func.__module__

        if not any(module_name.startswith(allowed) for allowed in allowed_modules):
            redirect_url = self.USER_TYPE_REDIRECT.get(user_types[0], 'login_page') if user_types else 'login_page'
            return redirect(redirect_url)

        return None

    def process_response(self, request, response):
        # ✅ Clear user after request is done
        clear_current_user()
        return response

