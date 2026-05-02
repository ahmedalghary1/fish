from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render

from customers.models import Customer
from owners.models import Owner
from suppliers.models import Supplier


def health_check(_request):
    return HttpResponse("ok", content_type="text/plain")


@login_required
def party_lookup(request, party_type, pk):
    model_map = {
        "supplier": Supplier,
        "customer": Customer,
        "owner": Owner,
    }
    model_class = model_map.get(party_type)
    if model_class is None:
        raise Http404("نوع الطرف غير صحيح.")

    party = model_class.objects.filter(pk=pk).first()
    if party is None:
        return JsonResponse({"found": False, "message": "لا يوجد طرف بهذا الرقم."}, status=404)

    return JsonResponse(
        {
            "found": True,
            "id": party.pk,
            "name": party.name,
            "phone": party.phone,
            "address": party.address,
            "opening_balance": str(party.opening_balance),
        }
    )


def permission_denied_view(request, exception=None):
    return render(request, "core/403.html", status=403)


def not_found_view(request, exception=None):
    return render(request, "core/404.html", status=404)


def server_error_view(request):
    return render(request, "core/500.html", status=500)
