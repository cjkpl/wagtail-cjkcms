from urllib.parse import parse_qs, urlsplit

from bs4 import BeautifulSoup
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser, Permission
from django.contrib.staticfiles import finders
from django.template.loader import render_to_string
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.urls import reverse
from wagtail.models import Page

from cjkcms.models import Navbar

SHARE = "cjkcms/snippets/social_share/"
EDIT = "cjkcms/snippets/edit-page-button.html"


class ShareTests(SimpleTestCase):
    def setUp(self):
        self.request = RequestFactory().get("/news/?private=value", secure=True)

    def test_share_targets_encode_the_exact_url_once(self):
        link = "https://example.com/news/?q=R%26D&item=12#details"
        for name in ("share-buttons.html", "share-popup.html"):
            with self.subTest(name=name):
                html = render_to_string(SHARE + name, {"share_link": link})
                anchors = BeautifulSoup(html, "html.parser").find_all("a")
                self.assertEqual(len(anchors), 4)
                for anchor in anchors:
                    url = urlsplit(anchor["href"])
                    self.assertEqual(url.scheme, "https")
                    self.assertEqual(list(parse_qs(url.query).values()), [[link]])
                    self.assertIn("noopener", anchor["rel"])

    def test_default_omits_request_query_and_supports_explicit_relative_paths(self):
        for fields, expected in (({}, "news/"), ({"share_link": "/reports/"}, "reports/")):
            html = render_to_string(SHARE + "share-popup.html", fields, request=self.request)
            self.assertIn(f'value="https://testserver/{expected}"', html)
            self.assertNotIn("private", html)

    def test_popup_escapes_title_and_provides_its_own_assets(self):
        html = render_to_string(
            SHARE + "share-popup.html",
            {"share_modal_title": "<em>Share</em>", "share_id": "report"},
            request=self.request,
        )
        self.assertIn('id="report"', html)
        self.assertIn('aria-labelledby="report-title"', html)
        self.assertIn("&lt;em&gt;Share&lt;/em&gt;", html)
        for path in ("cjkcms/css/social-share.css", "cjkcms/js/share-popup.js"):
            self.assertIn(path, html)
            self.assertTrue(finders.find(path))

    def test_opacity_is_numeric_and_scoped(self):
        for value, expected in (("0.6", "0.6"), ("0; color:red", "1"), ("nan", "1")):
            html = render_to_string(
                SHARE + "share-buttons.html", {"button_opacity": value}, request=self.request
            )
            self.assertIn(f'--share-opacity: {expected}"', html)
            self.assertNotIn("color:red", html)
            self.assertNotIn("<script", html)

    def test_invalid_or_missing_url(self):
        for link in ("", "file:///example", "https://["):
            html = render_to_string(SHARE + "share-buttons.html", {"share_link": link})
            self.assertEqual(html.strip(), "")


class EditButtonTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.page = Page.objects.get(path="00010001")
        cls.navbar = Navbar.objects.create(name="Menu")
        cls.admin = get_user_model().objects.create_superuser(username="admin")
        cls.viewer = get_user_model().objects.create_user(username="viewer")
        cls.viewer.user_permissions.add(Permission.objects.get(codename="access_admin"))

    def render(self, user, instance, **kwargs):
        request = RequestFactory().get("/")
        request.user = user
        return render_to_string(EDIT, {"instance": instance, **kwargs}, request=request).strip()

    def test_missing_request_or_permissions_hide_edit_link_even_with_override(self):
        self.assertEqual(render_to_string(EDIT, {"instance": self.page}).strip(), "")
        for user in (AnonymousUser(), self.viewer):
            for instance in (self.page, self.navbar):
                with self.subTest(user=user, instance=instance):
                    self.assertEqual(self.render(user, instance, link="/custom/"), "")

    def test_page_and_snippet_edit_links(self):
        for instance, route in (
            (self.page, "wagtailadmin_pages:edit"),
            (self.navbar, "wagtailsnippets_cjkcms_navbar:edit"),
        ):
            with self.subTest(instance=instance):
                html = self.render(self.admin, instance, type="button")
                self.assertIn(f'href="{reverse(route, args=[instance.pk])}"', html)
                self.assertIn("btn-danger", html)

    def test_edit_link_override_and_label(self):
        html = self.render(
            self.admin,
            self.page,
            type="main_button",
            link="/custom/",
            text="<Edit>",
            styling="demo",
        )
        self.assertIn('href="/custom/"', html)
        self.assertIn("&lt;Edit&gt;", html)
        self.assertIn("position-fixed", html)
        self.assertIn("demo", html)
        html = self.render(self.admin, self.page, link="https://elsewhere.example/")
        self.assertNotIn("elsewhere", html)

    def test_share_uses_public_page_url(self):
        for key in ("page", "share_link"):
            html = render_to_string(SHARE + "share-popup.html", {key: self.page})
            self.assertIn(f'value="{self.page.full_url}"', html)

    def test_snippet_permission_does_not_grant_page_edit_access(self):
        self.viewer.user_permissions.add(
            Permission.objects.get(content_type__app_label="cjkcms", codename="change_navbar")
        )
        self.assertIn("href=", self.render(self.viewer, self.navbar))
        self.assertEqual(self.render(self.viewer, self.page), "")
