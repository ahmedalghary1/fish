from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import DetailView, ListView, TemplateView

from core.mixins import SearchableListMixin

from .forms import BakshaVoucherForm, VoucherForm
from .models import BakshaVoucher, Voucher
from .services import delete_baksha_voucher, save_baksha_voucher, save_voucher


class VoucherListView(SearchableListMixin, PermissionRequiredMixin, ListView):
    permission_required = "vouchers.view_voucher"
    model = Voucher
    template_name = "vouchers/list.html"
    context_object_name = "vouchers"
    search_fields = (
        "voucher_number",
        "notes",
        "supplier__name",
        "supplier__phone",
        "customer__name",
        "customer__phone",
        "owner__name",
        "owner__phone",
        "expense_type__name",
    )

    def get_queryset(self):
        queryset = self.apply_search(
            Voucher.objects.select_related("supplier", "customer", "owner", "expense_type", "created_by")
        )
        voucher_type = self.request.GET.get("voucher_type")
        party_type = self.request.GET.get("party_type")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        if voucher_type:
            queryset = queryset.filter(voucher_type=voucher_type)
        if party_type:
            queryset = queryset.filter(party_type=party_type)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        return queryset


class VoucherDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "vouchers.view_voucher"
    model = Voucher
    template_name = "vouchers/detail.html"
    context_object_name = "voucher"


class VoucherFormView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    template_name = "vouchers/form.html"
    permission_required = ""

    def get_permission_required(self):
        permission = (
            "vouchers.add_voucher"
            if self.kwargs.get("pk") is None
            else "vouchers.change_voucher"
        )
        return (permission,)

    def dispatch(self, request, *args, **kwargs):
        self.object = None
        if kwargs.get("pk"):
            self.object = get_object_or_404(Voucher, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["voucher"] = self.object
        context["form"] = kwargs.get("form") or VoucherForm(instance=self.object, initial={"created_by": self.request.user})
        return context

    def post(self, request, *args, **kwargs):
        form = VoucherForm(request.POST, instance=self.object, initial={"created_by": request.user})
        if form.is_valid():
            voucher = form.save(commit=False)
            try:
                save_voucher(voucher, request.user)
            except ValidationError as exc:
                form.add_error(None, exc)
            else:
                messages.success(request, "تم حفظ السند بنجاح.")
                return redirect("vouchers:detail", pk=voucher.pk)
        return self.render_to_response(self.get_context_data(form=form))


class VoucherDeleteView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = "vouchers.delete_voucher"

    def post(self, request, pk):
        voucher = get_object_or_404(Voucher, pk=pk)
        voucher.delete()
        messages.success(request, "تم حذف السند بنجاح.")
        return redirect("vouchers:list")


class VoucherPrintView(PermissionRequiredMixin, DetailView):
    permission_required = "vouchers.view_voucher"
    model = Voucher
    template_name = "vouchers/print.html"
    context_object_name = "voucher"


class BakshaVoucherListView(SearchableListMixin, PermissionRequiredMixin, ListView):
    permission_required = "vouchers.view_voucher"
    model = BakshaVoucher
    template_name = "vouchers/baksha_list.html"
    context_object_name = "vouchers"
    search_fields = (
        "voucher_number",
        "notes",
        "item__name",
        "item__item_number",
        "supplier__name",
        "supplier__phone",
        "customer__name",
        "customer__phone",
        "owner__name",
        "owner__phone",
    )

    def get_queryset(self):
        queryset = self.apply_search(
            BakshaVoucher.objects.select_related("supplier", "customer", "owner", "item", "created_by")
        )
        movement_type = self.request.GET.get("movement_type")
        party_type = self.request.GET.get("party_type")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        if movement_type:
            queryset = queryset.filter(movement_type=movement_type)
        if party_type:
            queryset = queryset.filter(party_type=party_type)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        return queryset


class BakshaVoucherDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "vouchers.view_voucher"
    model = BakshaVoucher
    template_name = "vouchers/baksha_detail.html"
    context_object_name = "voucher"


class BakshaVoucherFormView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    template_name = "vouchers/baksha_form.html"
    permission_required = ""

    def get_permission_required(self):
        permission = "vouchers.add_voucher" if self.kwargs.get("pk") is None else "vouchers.change_voucher"
        return (permission,)

    def dispatch(self, request, *args, **kwargs):
        self.object = None
        if kwargs.get("pk"):
            self.object = get_object_or_404(BakshaVoucher, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["voucher"] = self.object
        context["form"] = kwargs.get("form") or BakshaVoucherForm(
            instance=self.object,
            initial={"created_by": self.request.user},
        )
        return context

    def post(self, request, *args, **kwargs):
        form = BakshaVoucherForm(request.POST, instance=self.object, initial={"created_by": request.user})
        if form.is_valid():
            voucher = form.save(commit=False)
            try:
                save_baksha_voucher(voucher, request.user)
            except ValidationError as exc:
                form.add_error(None, exc)
            else:
                messages.success(request, "تم حفظ سند البكش بنجاح.")
                return redirect("vouchers:baksha-detail", pk=voucher.pk)
        return self.render_to_response(self.get_context_data(form=form))


class BakshaVoucherDeleteView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = "vouchers.delete_voucher"

    def post(self, request, pk):
        voucher = get_object_or_404(BakshaVoucher, pk=pk)
        delete_baksha_voucher(voucher)
        messages.success(request, "تم حذف سند البكش بنجاح.")
        return redirect("vouchers:baksha-list")


class BakshaVoucherPrintView(PermissionRequiredMixin, DetailView):
    permission_required = "vouchers.view_voucher"
    model = BakshaVoucher
    template_name = "vouchers/baksha_print.html"
    context_object_name = "voucher"
