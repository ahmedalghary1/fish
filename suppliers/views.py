from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from core.mixins import SearchableListMixin

from .forms import SupplierForm
from .models import Supplier


class SupplierListView(SearchableListMixin, PermissionRequiredMixin, ListView):
    permission_required = "suppliers.view_supplier"
    model = Supplier
    template_name = "suppliers/list.html"
    context_object_name = "suppliers"
    search_fields = ("name", "phone", "address")

    def get_queryset(self):
        queryset = self.apply_search(Supplier.objects.all())
        query = self.get_search_query()
        if query.isdigit():
            queryset = (queryset | Supplier.objects.filter(pk=int(query))).distinct()
        return queryset


class SupplierDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "suppliers.view_supplier"
    model = Supplier
    template_name = "suppliers/detail.html"
    context_object_name = "supplier"


class SupplierCreateView(PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = "suppliers.add_supplier"
    model = Supplier
    form_class = SupplierForm
    template_name = "suppliers/form.html"
    success_url = reverse_lazy("suppliers:list")
    success_message = "تمت إضافة المورد بنجاح."


class SupplierUpdateView(PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = "suppliers.change_supplier"
    model = Supplier
    form_class = SupplierForm
    template_name = "suppliers/form.html"
    success_url = reverse_lazy("suppliers:list")
    success_message = "تم تحديث المورد بنجاح."


class SupplierDeleteView(PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = "suppliers.delete_supplier"
    model = Supplier
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("suppliers:list")
