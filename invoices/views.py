from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import DetailView, ListView, TemplateView

from core.choices import SaleTypeChoices
from core.mixins import SearchableListMixin
from inventory.models import Item

from .forms import SalesInvoiceForm, SalesInvoiceItemFormSet
from .models import SalesInvoice, SalesInvoiceItem
from .services import delete_invoice, save_invoice


class SalesInvoiceListView(SearchableListMixin, PermissionRequiredMixin, ListView):
    permission_required = "invoices.view_salesinvoice"
    model = SalesInvoice
    template_name = "invoices/list.html"
    context_object_name = "invoices"
    search_fields = ("invoice_number", "customer__name", "customer__phone", "notes")

    def get_queryset(self):
        queryset = self.apply_search(SalesInvoice.objects.select_related("customer", "created_by").prefetch_related("items"))
        query = self.get_search_query()
        if query.isdigit():
            queryset = (queryset | SalesInvoice.objects.filter(customer_id=int(query))).distinct()
        sale_type = self.request.GET.get("sale_type")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        if sale_type:
            queryset = queryset.filter(sale_type=sale_type)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        return queryset


class SalesInvoiceDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "invoices.view_salesinvoice"
    model = SalesInvoice
    template_name = "invoices/detail.html"
    context_object_name = "invoice"

    def get_queryset(self):
        return SalesInvoice.objects.select_related("customer", "created_by").prefetch_related(
            Prefetch("items", queryset=SalesInvoiceItem.objects.select_related("item"))
        )


class SalesInvoiceFormView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    template_name = "invoices/form.html"
    permission_required = ""

    def get_permission_required(self):
        permission = (
            "invoices.add_salesinvoice"
            if self.kwargs.get("pk") is None
            else "invoices.change_salesinvoice"
        )
        return (permission,)

    def dispatch(self, request, *args, **kwargs):
        self.object = None
        if kwargs.get("pk"):
            self.object = get_object_or_404(SalesInvoice, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_formset(self, data=None):
        return SalesInvoiceItemFormSet(data=data, instance=self.object)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["invoice"] = self.object
        context["form"] = kwargs.get("form") or SalesInvoiceForm(instance=self.object)
        context["formset"] = kwargs.get("formset") or self.get_formset()
        context["items_payload"] = [
            {
                "id": item.id,
                "item_number": item.item_number,
                "name": item.name,
                "current_qty": str(item.current_qty),
                "display_quantity": str(item.display_quantity),
                "quantity_unit": item.get_quantity_unit_display(),
            }
            for item in Item.objects.order_by("item_number", "name")
        ]
        context["default_sale_type"] = SaleTypeChoices.RETAIL
        return context

    def post(self, request, *args, **kwargs):
        form = SalesInvoiceForm(request.POST, instance=self.object)
        formset = self.get_formset(data=request.POST)
        if form.is_valid() and formset.is_valid():
            invoice = form.save(commit=False)
            try:
                save_invoice(invoice, form, formset, request.user)
            except ValidationError as exc:
                form.add_error(None, exc)
            else:
                messages.success(request, "تم حفظ الفاتورة بنجاح.")
                return redirect("invoices:detail", pk=invoice.pk)
        return self.render_to_response(self.get_context_data(form=form, formset=formset))


class SalesInvoiceDeleteView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = "invoices.delete_salesinvoice"

    def post(self, request, pk):
        invoice = get_object_or_404(SalesInvoice, pk=pk)
        delete_invoice(invoice)
        messages.success(request, "تم حذف الفاتورة بنجاح.")
        return redirect("invoices:list")


class SalesInvoicePrintView(PermissionRequiredMixin, DetailView):
    permission_required = "invoices.view_salesinvoice"
    model = SalesInvoice
    template_name = "invoices/print.html"
    context_object_name = "invoice"

    def get_queryset(self):
        return SalesInvoice.objects.select_related("customer", "created_by").prefetch_related("items__item")
