from io import StringIO

from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.db.models import Count, Q, Sum
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import FormView, ListView, TemplateView, UpdateView

from accounts.forms import UserProfileForm
from accounts.models import User
from accounts.signals import ROLE_GROUPS
from core.utils import decimal_or_zero
from customers.models import Customer
from expenses.models import ExpenseType
from inventory.models import Item
from invoices.models import SalesInvoice
from owners.models import Owner
from suppliers.models import Supplier
from vouchers.models import Voucher

from .forms import (
    AdminPasswordChangeForm,
    AdminUserCreateForm,
    AdminUserUpdateForm,
    RoleForm,
    SystemSettingsForm,
)
from .mixins import AdminPanelAccessMixin, AdminPanelPaginationMixin
from .models import ActivityLog
from .services import get_system_settings, log_activity


class AdminPanelHomeView(AdminPanelAccessMixin, TemplateView):
    template_name = "admin_panel/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "stats": {
                    "suppliers": Supplier.objects.count(),
                    "customers": Customer.objects.count(),
                    "owners": Owner.objects.count(),
                    "items": Item.objects.count(),
                    "expense_types": ExpenseType.objects.count(),
                    "vouchers": Voucher.objects.count(),
                    "invoices": SalesInvoice.objects.count(),
                    "sales_total": decimal_or_zero(SalesInvoice.objects.aggregate(total=Sum("net_total"))["total"]),
                    "receipts_total": decimal_or_zero(
                        Voucher.objects.filter(voucher_type="receipt").aggregate(total=Sum("amount"))["total"]
                    ),
                    "expenses_total": decimal_or_zero(
                        Voucher.objects.filter(party_type="expense", voucher_type="payment").aggregate(total=Sum("amount"))["total"]
                    ),
                    "users": User.objects.count(),
                    "active_users": User.objects.filter(is_active=True).count(),
                },
                "recent_invoices": SalesInvoice.objects.select_related("customer", "created_by")[:5],
                "recent_vouchers": Voucher.objects.select_related("supplier", "customer", "owner", "expense_type", "created_by")[:5],
                "recent_users": User.objects.order_by("-date_joined")[:5],
                "recent_activity": ActivityLog.objects.select_related("user")[:8],
                "low_stock_items": Item.objects.filter(current_qty__lte=0).order_by("current_qty")[:6],
                "pending_invoices": SalesInvoice.objects.filter(remaining__gt=0).select_related("customer")[:6],
            }
        )
        return context


class AdminUserListView(AdminPanelAccessMixin, AdminPanelPaginationMixin, ListView):
    model = User
    template_name = "admin_panel/users/list.html"
    context_object_name = "users"

    def get_queryset(self):
        queryset = User.objects.all().order_by("-date_joined")
        search_query = self.request.GET.get("q", "").strip()
        role = self.request.GET.get("role")
        status = self.request.GET.get("status")
        if search_query:
            queryset = queryset.filter(
                Q(username__icontains=search_query)
                | Q(first_name__icontains=search_query)
                | Q(last_name__icontains=search_query)
                | Q(email__icontains=search_query)
            )
        if role:
            queryset = queryset.filter(role=role)
        if status == "active":
            queryset = queryset.filter(is_active=True)
        elif status == "inactive":
            queryset = queryset.filter(is_active=False)
        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "")
        context["roles"] = User._meta.get_field("role").choices
        return context


class AdminUserCreateView(AdminPanelAccessMixin, FormView):
    template_name = "admin_panel/users/form.html"
    form_class = AdminUserCreateForm
    success_url = reverse_lazy("admin_panel:users")

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "تم إنشاء المستخدم بنجاح.")
        return super().form_valid(form)


class AdminUserUpdateView(AdminPanelAccessMixin, UpdateView):
    model = User
    form_class = AdminUserUpdateForm
    template_name = "admin_panel/users/form.html"
    success_url = reverse_lazy("admin_panel:users")

    def get_initial(self):
        initial = super().get_initial()
        initial["groups"] = self.object.groups.all()
        return initial

    def form_valid(self, form):
        response = super().form_valid(form)
        selected_groups = list(form.cleaned_data["groups"])
        role_group_name = ROLE_GROUPS.get(self.object.role)
        if role_group_name and not self.object.is_superuser:
            role_group = Group.objects.filter(name=role_group_name).first()
            if role_group and role_group not in selected_groups:
                selected_groups.append(role_group)
        self.object.groups.set(selected_groups)
        messages.success(self.request, "تم تحديث بيانات المستخدم بنجاح.")
        return response


class AdminUserToggleStatusView(AdminPanelAccessMixin, View):
    def post(self, request, pk):
        target = get_object_or_404(User, pk=pk)
        if target == request.user:
            messages.warning(request, "لا يمكنك تعطيل حسابك الحالي من هذه الصفحة.")
            return redirect("admin_panel:users")

        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        messages.success(request, "تم تحديث حالة المستخدم.")
        return redirect("admin_panel:users")


class AdminUserDeleteView(AdminPanelAccessMixin, View):
    def post(self, request, pk):
        target = get_object_or_404(User, pk=pk)
        if target == request.user:
            messages.warning(request, "لا يمكنك حذف حسابك الحالي.")
            return redirect("admin_panel:users")

        target.delete()
        messages.success(request, "تم حذف المستخدم بنجاح.")
        return redirect("admin_panel:users")


class AdminUserPasswordChangeView(AdminPanelAccessMixin, FormView):
    template_name = "admin_panel/users/password.html"
    form_class = AdminPasswordChangeForm
    success_url = reverse_lazy("admin_panel:users")

    def dispatch(self, request, *args, **kwargs):
        self.target_user = get_object_or_404(User, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.target_user
        return kwargs

    def form_valid(self, form):
        form.save()
        if self.target_user == self.request.user:
            update_session_auth_hash(self.request, self.target_user)
        messages.success(self.request, "تم تغيير كلمة المرور بنجاح.")
        log_activity(
            user=self.request.user,
            action_type=ActivityLog.ACTION_SECURITY,
            model_name="مستخدم",
            object_id=self.target_user.pk,
            object_repr=str(self.target_user),
            description=f"تم تغيير كلمة مرور المستخدم {self.target_user}.",
            ip_address=self.request.META.get("REMOTE_ADDR"),
        )
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["target_user"] = self.target_user
        return context


class RoleListView(AdminPanelAccessMixin, AdminPanelPaginationMixin, ListView):
    model = Group
    template_name = "admin_panel/roles/list.html"
    context_object_name = "roles"

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        queryset = Group.objects.annotate(user_count=Count("user")).order_by("name")
        if query:
            queryset = queryset.filter(name__icontains=query)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "")
        return context


class RoleCreateView(AdminPanelAccessMixin, FormView):
    template_name = "admin_panel/roles/form.html"
    form_class = RoleForm
    success_url = reverse_lazy("admin_panel:roles")

    def form_valid(self, form):
        role = form.save()
        messages.success(self.request, "تم إنشاء الدور بنجاح.")
        log_activity(
            user=self.request.user,
            action_type=ActivityLog.ACTION_SECURITY,
            model_name="دور وصلاحيات",
            object_id=role.pk,
            object_repr=role.name,
            description=f"تم إنشاء دور جديد: {role.name}",
            ip_address=self.request.META.get("REMOTE_ADDR"),
        )
        return super().form_valid(form)


class RoleUpdateView(AdminPanelAccessMixin, UpdateView):
    model = Group
    form_class = RoleForm
    template_name = "admin_panel/roles/form.html"
    success_url = reverse_lazy("admin_panel:roles")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "تم تحديث الدور والصلاحيات.")
        log_activity(
            user=self.request.user,
            action_type=ActivityLog.ACTION_SECURITY,
            model_name="دور وصلاحيات",
            object_id=self.object.pk,
            object_repr=self.object.name,
            description=f"تم تحديث الدور {self.object.name}",
            ip_address=self.request.META.get("REMOTE_ADDR"),
        )
        return response


class SystemSettingsView(AdminPanelAccessMixin, UpdateView):
    form_class = SystemSettingsForm
    template_name = "admin_panel/settings/form.html"
    success_url = reverse_lazy("admin_panel:settings")

    def get_object(self, queryset=None):
        return get_system_settings()

    def form_valid(self, form):
        messages.success(self.request, "تم حفظ إعدادات النظام بنجاح.")
        return super().form_valid(form)


class ActivityLogListView(AdminPanelAccessMixin, AdminPanelPaginationMixin, ListView):
    model = ActivityLog
    template_name = "admin_panel/activity/list.html"
    context_object_name = "logs"

    def get_queryset(self):
        queryset = ActivityLog.objects.select_related("user")
        query = self.request.GET.get("q", "").strip()
        action = self.request.GET.get("action")
        model_name = self.request.GET.get("model_name")
        if query:
            queryset = queryset.filter(Q(description__icontains=query) | Q(object_repr__icontains=query))
        if action:
            queryset = queryset.filter(action_type=action)
        if model_name:
            queryset = queryset.filter(model_name__icontains=model_name)
        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "")
        context["action_choices"] = ActivityLog.ACTION_CHOICES
        return context


class BackupHubView(AdminPanelAccessMixin, TemplateView):
    template_name = "admin_panel/backups/index.html"


class BackupExportView(AdminPanelAccessMixin, View):
    def get(self, request):
        from django.conf import settings

        database_engine = settings.DATABASES["default"]["ENGINE"]

        log_activity(
            user=request.user,
            action_type=ActivityLog.ACTION_EXPORT,
            model_name="نسخ احتياطي",
            description="تم تنفيذ طلب نسخ احتياطي من لوحة الأدمن.",
            ip_address=request.META.get("REMOTE_ADDR"),
        )

        if database_engine.endswith("sqlite3"):
            from django.conf import settings

            return FileResponse(
                open(settings.DATABASES["default"]["NAME"], "rb"),
                as_attachment=True,
                filename=f"backup-{timezone.now():%Y%m%d-%H%M}.sqlite3",
            )

        buffer = StringIO()
        call_command("dumpdata", format="json", indent=2, stdout=buffer)
        response = HttpResponse(buffer.getvalue(), content_type="application/json")
        response["Content-Disposition"] = f'attachment; filename="backup-{timezone.now():%Y%m%d-%H%M}.json"'
        return response


class AdminProfileView(AdminPanelAccessMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = "admin_panel/profile.html"
    success_url = reverse_lazy("admin_panel:profile")

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "تم تحديث الملف الشخصي بنجاح.")
        return super().form_valid(form)
