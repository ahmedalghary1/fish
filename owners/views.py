from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from core.mixins import SearchableListMixin

from .forms import OwnerForm
from .models import Owner


class OwnerListView(SearchableListMixin, PermissionRequiredMixin, ListView):
    permission_required = "owners.view_owner"
    model = Owner
    template_name = "owners/list.html"
    context_object_name = "owners"
    search_fields = ("name", "phone", "address")

    def get_queryset(self):
        queryset = self.apply_search(Owner.objects.all())
        query = self.get_search_query()
        if query.isdigit():
            queryset = (queryset | Owner.objects.filter(pk=int(query))).distinct()
        return queryset


class OwnerDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "owners.view_owner"
    model = Owner
    template_name = "owners/detail.html"
    context_object_name = "owner"


class OwnerCreateView(PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = "owners.add_owner"
    model = Owner
    form_class = OwnerForm
    template_name = "owners/form.html"
    success_url = reverse_lazy("owners:list")
    success_message = "تمت إضافة المالك بنجاح."


class OwnerUpdateView(PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = "owners.change_owner"
    model = Owner
    form_class = OwnerForm
    template_name = "owners/form.html"
    success_url = reverse_lazy("owners:list")
    success_message = "تم تحديث بيانات المالك بنجاح."


class OwnerDeleteView(PermissionRequiredMixin, DeleteView):
    permission_required = "owners.delete_owner"
    model = Owner
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("owners:list")
