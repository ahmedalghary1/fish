from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from core.mixins import SearchableListMixin

from .forms import CustomerForm
from .models import Customer


class CustomerListView(SearchableListMixin, PermissionRequiredMixin, ListView):
    permission_required = "customers.view_customer"
    model = Customer
    template_name = "customers/list.html"
    context_object_name = "customers"
    search_fields = ("name", "phone", "address")

    def get_queryset(self):
        queryset = self.apply_search(Customer.objects.all())
        query = self.get_search_query()
        if query.isdigit():
            queryset = (queryset | Customer.objects.filter(pk=int(query))).distinct()
        return queryset


class CustomerDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "customers.view_customer"
    model = Customer
    template_name = "customers/detail.html"
    context_object_name = "customer"


class CustomerCreateView(PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = "customers.add_customer"
    model = Customer
    form_class = CustomerForm
    template_name = "customers/form.html"
    success_url = reverse_lazy("customers:list")
    success_message = "تمت إضافة العميل بنجاح."


class CustomerUpdateView(PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = "customers.change_customer"
    model = Customer
    form_class = CustomerForm
    template_name = "customers/form.html"
    success_url = reverse_lazy("customers:list")
    success_message = "تم تحديث بيانات العميل بنجاح."


class CustomerDeleteView(PermissionRequiredMixin, DeleteView):
    permission_required = "customers.delete_customer"
    model = Customer
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("customers:list")
