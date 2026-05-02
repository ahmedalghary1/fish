from django.contrib.auth.mixins import LoginRequiredMixin


class SearchableListMixin(LoginRequiredMixin):
    paginate_by = 12
    search_query_param = "q"
    search_fields = ()

    def get_search_query(self):
        return self.request.GET.get(self.search_query_param, "").strip()

    def apply_search(self, queryset):
        query = self.get_search_query()
        if not query or not self.search_fields:
            return queryset

        from django.db.models import Q

        conditions = Q()
        for field in self.search_fields:
            conditions |= Q(**{f"{field}__icontains": query})
        return queryset.filter(conditions)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.get_search_query()
        return context
