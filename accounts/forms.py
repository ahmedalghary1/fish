from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import User


class ArabicAuthenticationForm(AuthenticationForm):
    username = forms.CharField(label="اسم المستخدم")
    password = forms.CharField(label="كلمة المرور", widget=forms.PasswordInput)


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {
            "first_name": "الاسم الأول",
            "last_name": "الاسم الأخير",
            "email": "البريد الإلكتروني",
        }
