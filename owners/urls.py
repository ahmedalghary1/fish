from django.urls import path

from .views import OwnerCreateView, OwnerDeleteView, OwnerDetailView, OwnerListView, OwnerUpdateView


app_name = "owners"

urlpatterns = [
    path("", OwnerListView.as_view(), name="list"),
    path("create/", OwnerCreateView.as_view(), name="create"),
    path("<int:pk>/", OwnerDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", OwnerUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", OwnerDeleteView.as_view(), name="delete"),
]
