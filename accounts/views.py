from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import UpdateView

from .forms import ArabicAuthenticationForm, UserProfileForm
from .models import User


class UserLoginView(LoginView):
    template_name = "auth/login.html"
    authentication_form = ArabicAuthenticationForm
    redirect_authenticated_user = True


class UserLogoutView(View):
    http_method_names = ["post", "options"]

    def _perform_logout(self, request):
        if request.user.is_authenticated:
            logout(request)
        messages.success(request, "تم تسجيل الخروج بنجاح.")
        return redirect("accounts:login")

    def post(self, request, *args, **kwargs):
        return self._perform_logout(request)


class ProfileUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = "accounts/profile.html"
    success_url = reverse_lazy("accounts:profile")
    success_message = "تم تحديث الملف الشخصي بنجاح."

    def get_object(self, queryset=None):
        return self.request.user
