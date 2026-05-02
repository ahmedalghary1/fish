from django.urls import path

from .views import ExpenseTypeCreateView, ExpenseTypeDeleteView, ExpenseTypeListView, ExpenseTypeUpdateView


app_name = "expenses"

urlpatterns = [
    path("", ExpenseTypeListView.as_view(), name="list"),
    path("create/", ExpenseTypeCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", ExpenseTypeUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", ExpenseTypeDeleteView.as_view(), name="delete"),
]
