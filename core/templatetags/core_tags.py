from django import template


register = template.Library()


@register.filter
def add_class(field, css_class):
    return field.as_widget(attrs={"class": css_class})


@register.simple_tag(takes_context=True)
def is_active(context, prefix):
    request = context.get("request")
    if not request:
        return ""
    return "is-active" if request.path.startswith(prefix) else ""


@register.simple_tag(takes_context=True)
def query_transform(context, **kwargs):
    request = context["request"]
    query = request.GET.copy()
    for key, value in kwargs.items():
        if value is None:
            query.pop(key, None)
        else:
            query[key] = value
    return query.urlencode()
