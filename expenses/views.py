from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from core.mixins import SearchableListMixin

from .forms import ExpenseTypeForm
from .models import ExpenseType


class ExpenseTypeListView(SearchableListMixin, PermissionRequiredMixin, ListView):
    permission_required = "expenses.view_expensetype"
    model = ExpenseType
    template_name = "expenses/list.html"
    context_object_name = "expense_types"
    search_fields = ("name",)

    def get_queryset(self):
        queryset = self.apply_search(ExpenseType.objects.all())
        status = self.request.GET.get("status")
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class ExpenseTypeCreateView(PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = "expenses.add_expensetype"
    model = ExpenseType
    form_class = ExpenseTypeForm
    template_name = "expenses/form.html"
    success_url = reverse_lazy("expenses:list")
    success_message = "تمت إضافة نوع المصروف بنجاح."


class ExpenseTypeUpdateView(PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = "expenses.change_expensetype"
    model = ExpenseType
    form_class = ExpenseTypeForm
    template_name = "expenses/form.html"
    success_url = reverse_lazy("expenses:list")
    success_message = "تم تحديث نوع المصروف بنجاح."


class ExpenseTypeDeleteView(PermissionRequiredMixin, DeleteView):
    permission_required = "expenses.delete_expensetype"
    model = ExpenseType
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("expenses:list")
