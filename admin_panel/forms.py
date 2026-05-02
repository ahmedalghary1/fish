from django import forms
from django.contrib.auth.forms import SetPasswordForm, UserCreationForm
from django.contrib.auth.models import Group, Permission

from accounts.models import User

from .models import SystemSettings


class AdminUserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "is_active",
            "is_staff",
            "is_superuser",
        )
        labels = {
            "username": "اسم المستخدم",
            "first_name": "الاسم الأول",
            "last_name": "الاسم الأخير",
            "email": "البريد الإلكتروني",
            "role": "الدور",
            "is_active": "نشط",
            "is_staff": "له صلاحية staff",
            "is_superuser": "مدير شامل",
        }

    password1 = forms.CharField(label="كلمة المرور", widget=forms.PasswordInput)
    password2 = forms.CharField(label="تأكيد كلمة المرور", widget=forms.PasswordInput)


class AdminUserUpdateForm(forms.ModelForm):
    groups = forms.ModelMultipleChoiceField(
        label="المجموعات",
        queryset=Group.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "is_active",
            "is_staff",
            "is_superuser",
            "groups",
        )
        labels = {
            "username": "اسم المستخدم",
            "first_name": "الاسم الأول",
            "last_name": "الاسم الأخير",
            "email": "البريد الإلكتروني",
            "role": "الدور",
            "is_active": "نشط",
            "is_staff": "له صلاحية staff",
            "is_superuser": "مدير شامل",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["groups"].queryset = Group.objects.order_by("name")


class AdminPasswordChangeForm(SetPasswordForm):
    new_password1 = forms.CharField(label="كلمة المرور الجديدة", widget=forms.PasswordInput)
    new_password2 = forms.CharField(label="تأكيد كلمة المرور الجديدة", widget=forms.PasswordInput)


class RoleForm(forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        label="الصلاحيات",
        queryset=Permission.objects.select_related("content_type").order_by("content_type__app_label", "name"),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Group
        fields = ("name", "permissions")
        labels = {
            "name": "اسم الدور",
        }


class SystemSettingsForm(forms.ModelForm):
    class Meta:
        model = SystemSettings
        fields = (
            "system_name",
            "logo",
            "company_name",
            "phone",
            "address",
            "currency",
            "print_footer",
            "items_per_page",
            "accent_color",
        )
        labels = {
            "system_name": "اسم النظام",
            "logo": "شعار النظام",
            "company_name": "اسم الشركة",
            "phone": "رقم الهاتف",
            "address": "العنوان",
            "currency": "العملة الافتراضية",
            "print_footer": "تذييل الطباعة",
            "items_per_page": "عدد العناصر في كل صفحة",
            "accent_color": "لون الواجهة",
        }
