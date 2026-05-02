from django.urls import path

from .views import JournalEntryDetailView, JournalEntryListView


app_name = "accounting"

urlpatterns = [
    path("", JournalEntryListView.as_view(), name="list"),
    path("<int:pk>/", JournalEntryDetailView.as_view(), name="detail"),
]
