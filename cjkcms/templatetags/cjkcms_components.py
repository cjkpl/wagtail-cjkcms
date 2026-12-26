from urllib.parse import urlsplit

from django import template
from django.utils.http import url_has_allowed_host_and_scheme
from wagtail.admin.admin_url_finder import AdminURLFinder

register = template.Library()


@register.simple_tag(takes_context=True)
def share_url(context, link=None):
    """Default to the public page URL, never implicitly share request parameters."""
    request = context.get("request")
    link = link or context.get("page") or getattr(request, "path", "")
    if hasattr(link, "get_full_url"):
        link = link.get_full_url(request=request)
    elif hasattr(link, "get_absolute_url"):
        link = link.get_absolute_url()
    if not link:
        return ""
    try:
        url = request.build_absolute_uri(link) if request else str(link)
        parts = urlsplit(url)
        if parts.scheme in ("http", "https") and parts.hostname:
            return url
    except ValueError:
        pass
    return ""


@register.filter
def share_opacity(value):
    """Only allow a unit interval number in the inline CSS property."""
    try:
        opacity = float(value)
    except (TypeError, ValueError):
        return "1"
    return str(opacity) if 0 <= opacity <= 1 else "1"


@register.simple_tag(takes_context=True)
def component_edit_url(context, instance, link=None):
    """A project may replace the destination only for an editable object."""
    request = context.get("request")
    user = getattr(request, "user", None)
    if not (user and user.is_authenticated and user.has_perm("wagtailadmin.access_admin")):
        return ""
    if not getattr(instance, "pk", None):
        return ""
    edit_url = AdminURLFinder(user).get_edit_url(instance)
    if (
        edit_url
        and link
        and url_has_allowed_host_and_scheme(
            link, allowed_hosts={request.get_host()}, require_https=request.is_secure()
        )
    ):
        return link
    return edit_url
