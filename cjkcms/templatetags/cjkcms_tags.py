__lazy_modules__ = ["bs4"]

import contextlib
import random
import string
from datetime import date, datetime

from bs4 import BeautifulSoup
from django import forms, template
from django.conf import settings
from django.db.models.query import QuerySet
from django.template import TemplateSyntaxError
from django.utils import timezone

# from django.forms import ClearableFileInput
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from wagtail.images import get_image_model
from wagtail.images.models import Image
from wagtail.models import Page

from cjkcms import __version__
from cjkcms.blocks.base_blocks import CjkcmsAdvSettings
from cjkcms.forms import SearchForm
from cjkcms.models import Footer, Navbar
from cjkcms.models.wagtailsettings_models import LayoutSettings
from cjkcms.settings import cms_settings

register = template.Library()

# Favicon sizes rendered by cjkcms/pages/base.html
FAVICON_RENDITIONS = (
    "fill-120x120|format-png",
    "fill-180x180|format-png",
    "fill-152x152|format-png",
    "fill-167x167|format-png",
)


@register.simple_tag(takes_context=True)
def can_show_item(context, item_visibility: str) -> bool:
    """
    Menu item visibility conditional on selection in cms_settings.AUTH_VISIBILITY_CHOICES
    """
    if item_visibility == "hidden":
        return False
    if item_visibility == "all":
        return True

    try:
        is_auth = context["request"].user.is_authenticated
    except (AttributeError, KeyError):
        return False
    return bool(
        is_auth
        and item_visibility == "auth-only"
        or not is_auth
        and item_visibility == "non-auth-only"
    )


@register.filter
def is_advanced_setting(obj: object) -> bool:
    """Returns True if object passed as argument is of type CjkcmsAdvSettings"""
    return CjkcmsAdvSettings in (obj.__class__,) + obj.__class__.__bases__


@register.simple_tag
def cjkcms_version() -> str:
    """Returns version of the CjkCMS formatted as string YY:[M]M:[D]D.
    Note: the CjkCMS uses Calendar Versioning"""
    return __version__


@register.simple_tag
def generate_random_id():
    value = "".join(
        random.choice(string.ascii_letters + string.digits) for _ in range(20)
    )
    return f"cms-{value}"


@register.simple_tag
def current_year():
    return timezone.localdate().year


@register.simple_tag
def brand_logo_long():
    return cms_settings.CJKCMS_BRAND_LOGO_LONG


@register.simple_tag
def brand_logo_square():
    return cms_settings.CJKCMS_BRAND_LOGO_SQUARE


def static_or_url(value: str) -> str:
    # If value is a URL, return value, else return static(value)
    if value.startswith("https"):
        return value
    return f"{settings.STATIC_URL}{value}"


@register.simple_tag(takes_context=True)
def theme_css(context):
    layout = LayoutSettings.for_request(context["request"])
    theme = layout.frontend_theme or "bootstrap5"
    return static_or_url(cms_settings.CJKCMS_THEME_FILES[theme][0])


@register.simple_tag(takes_context=True)
def theme_js(context):
    layout = LayoutSettings.for_request(context["request"])
    theme = layout.frontend_theme or "bootstrap5"
    return static_or_url(cms_settings.CJKCMS_THEME_FILES[theme][1])


@register.simple_tag
def asset_integrity(url):
    """
    Returns the integrity attribute for a CDN file listed in
    cms_settings.CJKCMS_ASSET_INTEGRITY, or nothing for any other URL.
    """
    integrity = cms_settings.CJKCMS_ASSET_INTEGRITY.get(url)
    return format_html(' integrity="{}"', integrity) if integrity else ""


@register.simple_tag
def is_menu_item_dropdown(value):
    if len(value.get("sub_links", [])) > 0:
        return True
    page = value.get("page")
    if not page or not value.get("show_child_links", False):
        return False
    # Only check that a child exists, rather than loading all child pages.
    return page.get_children().live().exists()


@register.simple_tag(takes_context=True)
def is_active_page(context, curr_page, other_page):
    if hasattr(curr_page, "get_url") and hasattr(other_page, "get_url"):
        curr_url = curr_page.get_url(context["request"])
        other_url = other_page.get_url(context["request"])
        return curr_url == other_url
    return False


@register.simple_tag
def get_pictures(collection_id, tag=None, renditions="fill-900x600 original"):
    """
    Returns the images of a collection, optionally limited to a tag.

    ``renditions`` lists the image filters the template is going to use, separated
    by spaces. They are loaded with one query instead of one per image and filter.
    """
    if not collection_id:  # e.g. the chosen collection has been deleted
        return Image.objects.none()
    images = Image.objects.filter(collection_id=collection_id)
    if tag:
        images = images.filter(tags__name=tag)
    if renditions:
        images = images.prefetch_renditions(*renditions.split())
    return images


@register.simple_tag(takes_context=True)
def get_favicon(context):
    """
    Returns the favicon set in Settings->Layout, with the renditions used
    by the base template loaded in a single query.
    """
    request = context.get("request")
    if request is None:
        return None
    favicon_id = LayoutSettings.for_request(request).favicon_id
    if not favicon_id:
        return None
    return (
        get_image_model()
        .objects.filter(pk=favicon_id)
        .prefetch_renditions(*FAVICON_RENDITIONS)
        .first()
    )


@register.simple_tag(takes_context=True)
def get_navbar_css(context):
    layout = LayoutSettings.for_request(context["request"])
    fixed = "sticky-top" if layout.navbar_fixed else ""

    # if layout.navba_class is not set, but layout.navbar_fixed is set,
    # we need a background color for the navbar to protect from overlapping
    # content below when scrolling. So, try to guess the navbar class:
    # if the page colour scheme is set, use that, else use "navbar-light bg-light"
    if not layout.navbar_class and layout.navbar_fixed:
        if layout.page_color_scheme:
            layout.navbar_class = (
                f"navbar-{layout.page_color_scheme} bg-{layout.page_color_scheme}"
            )
        else:
            layout.navbar_class = "navbar-light bg-light"

    return (
        f"{fixed} {layout.navbar_collapse_mode} "
        f"{layout.navbar_format} {layout.navbar_class}"
    )


@register.simple_tag(takes_context=True)
def get_navbars(context) -> "QuerySet[Navbar]":
    """Returns all Navbar objects that are associated with the current site layout

    Returns:
        QuerySet[Navbar]: _description_
    """
    layout = LayoutSettings.for_request(context["request"])
    navbarorderables = layout.site_navbar.all()
    return Navbar.objects.filter(navbarorderable__in=navbarorderables).order_by(
        "navbarorderable__sort_order"
    )


@register.simple_tag(takes_context=True)
def get_navbar(context, navbar_id) -> "Navbar":
    """Returns the Navbar object with the given custom_id

    Args:
        custom_id: Custom_id of the Navbar defined in its settings

    Returns:
        Navbar: The Navbar object with the given id
    """
    try:
        n = Navbar.objects.get(custom_id=navbar_id)
    except Navbar.DoesNotExist:
        n = None
    return n


@register.simple_tag(takes_context=True)
def get_footers(context) -> "QuerySet[Footer]":
    layout = LayoutSettings.for_request(context["request"])
    footerorderables = layout.site_footer.all()
    return Footer.objects.filter(footerorderable__in=footerorderables).order_by(
        "footerorderable__sort_order"
    )


@register.simple_tag
def get_searchform(request=None):
    form = SearchForm(request.GET) if request else SearchForm()
    form.fields["s"].widget.attrs["class"] = LayoutSettings.for_request(
        request
    ).searchbox_input_class
    form.fields["sort"].widget = forms.HiddenInput()
    return form


@register.filter
def cjkcms_settings(value):
    return getattr(cms_settings, value)


@register.filter
def django_settings(value):
    allowed = cms_settings.CJKCMS_DJANGO_SETTINGS_WHITELIST
    if value not in allowed:
        raise TemplateSyntaxError(
            f"Setting '{value}' is not whitelisted via CJKCMS_DJANGO_SETTINGS_WHITELIST."
        )
    try:
        return getattr(settings, value)
    except AttributeError as exc:
        raise TemplateSyntaxError(
            f"Setting '{value}' is not defined on Django settings."
        ) from exc


@register.simple_tag
def query_update(querydict, key=None, value=None):
    """
    Alters querydict (request.GET) by updating/adding/removing key to value
    """
    get = querydict.copy()
    if key:
        if value:
            get[key] = value
        else:
            with contextlib.suppress(KeyError):
                del get[key]
    return get


@register.simple_tag
def render_iframe_from_embed(embed):
    soup = BeautifulSoup(embed.html, "html.parser")
    with contextlib.suppress(AttributeError, TypeError):
        iframe_tags = soup.find("iframe")
        iframe_tags["title"] = embed.title  # type: ignore
        return mark_safe(soup.prettify())
    return mark_safe(embed.html)


@register.filter
def map_to_bootstrap_alert(message_tag):
    """
    Converts a message level to a bootstrap 5 alert class
    """
    message_to_alert_dict = {
        "debug": "primary",
        "info": "info",
        "success": "success",
        "warning": "warning",
        "error": "danger",
    }

    try:
        return message_to_alert_dict[message_tag]
    except KeyError:
        return ""


@register.simple_tag(takes_context=True)
def link_display(context, text: str) -> str:
    """
    Check for double-curly braces + user.username/first_name/last_name/first_last_name.
    If found, display as requested from user record
    """
    if text not in {
        "{{ user.username }}",
        "{{ user.first_name }}",
        "{{ user.last_name }}",
        "{{ user.first_last_name }}",
    }:
        return text
    u = context["request"].user
    if u.is_authenticated:
        if text == "{{ user.username }}":
            return u.username
        if text == "{{ user.first_name }}":
            return u.first_name
        if text == "{{ user.last_name }}":
            return u.last_name
        return f"{u.first_name} {u.last_name}"
    else:
        return "Guest"


@register.filter
def get_name_of_class(class_type):
    if hasattr(class_type.__class__, "search_name"):
        return class_type.__class__.search_name
    elif hasattr(class_type.__class__, "_meta") and hasattr(
        class_type.__class__._meta, "verbose_name"
    ):
        return class_type.__class__._meta.verbose_name
    else:
        return class_type.__class__.__name__


@register.filter
def get_plural_name_of_class(class_type):
    if hasattr(class_type.__class__, "search_name_plural"):
        return class_type.__class__.search_name_plural
    elif hasattr(class_type.__class__, "_meta") and hasattr(
        class_type.__class__._meta, "verbose_name_plural"
    ):
        return class_type.__class__._meta.verbose_name_plural
    else:
        return f"{class_type.__class__.__name__}s"


@register.simple_tag
def define(val=None):
    """Allows defining a new variable in the template"""
    return val


@register.filter(name="is_in_future")
def is_in_future(the_date):
    """Checks if given date or datetime is in future"""
    if isinstance(the_date, datetime):
        return the_date >= datetime.now(tz=the_date.tzinfo)
    elif isinstance(the_date, date):
        return the_date > timezone.localdate()
    return False


@register.filter(name="is_in_past")
def is_in_past(the_date):
    if isinstance(the_date, datetime):
        return the_date < datetime.now(tz=the_date.tzinfo)
    elif isinstance(the_date, date):
        return the_date <= timezone.localdate()
    return False


@register.simple_tag
def first_non_empty(*args):
    """
    Returns the first non-empty argument.
    """
    for arg in args:
        if arg:
            return arg
    return ""


@register.filter(name="is_not_page")
def is_not_page(model):
    return not isinstance(model, Page)


@register.filter(name="not_starts_with")
def not_starts_with(value, arg):
    return not value.startswith(arg)
