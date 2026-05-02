from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from core.mixins import SearchableListMixin

from .forms import ItemForm
from .models import Item


class ItemListView(SearchableListMixin, PermissionRequiredMixin, ListView):
    permission_required = "inventory.view_item"
    model = Item
    template_name = "inventory/list.html"
    context_object_name = "items"
    search_fields = ("name", "item_number")

    def get_queryset(self):
        queryset = self.apply_search(Item.objects.all())
        stock = self.request.GET.get("stock")
        if stock == "empty":
            queryset = queryset.filter(current_qty__lte=0)
        return queryset


class ItemDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "inventory.view_item"
    model = Item
    template_name = "inventory/detail.html"
    context_object_name = "item"


class ItemCreateView(PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = "inventory.add_item"
    model = Item
    form_class = ItemForm
    template_name = "inventory/form.html"
    success_url = reverse_lazy("inventory:list")
    success_message = "تمت إضافة الصنف بنجاح."


class ItemUpdateView(PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = "inventory.change_item"
    model = Item
    form_class = ItemForm
    template_name = "inventory/form.html"
    success_url = reverse_lazy("inventory:list")
    success_message = "تم تحديث بيانات الصنف بنجاح."


class ItemDeleteView(PermissionRequiredMixin, DeleteView):
    permission_required = "inventory.delete_item"
    model = Item
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("inventory:list")
