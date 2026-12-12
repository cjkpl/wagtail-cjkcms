import re

from django.test import Client, TestCase
from wagtail.models import Page, Site

from cjkcms.models import LayoutSettings
from cjkcms.models.cms_models import WebPage


class ColorSchemeTests(TestCase):
    def setUp(self):
        home_page = Page.objects.get(path="00010001")
        self.page = WebPage(title="Scheme", slug="scheme")
        home_page.add_child(instance=self.page)
        self.page.save_revision().publish()
        self.layout = LayoutSettings.for_site(Site.objects.get(is_default_site=True))

    def render(self, **layout):
        for name, value in layout.items():
            setattr(self.layout, name, value)
        self.layout.save()
        return Client().get(self.page.url).content.decode()

    def page_theme(self, html):
        return re.search(r'<html\b[^>]*data-mdb-theme="([^"]*)"', html)[1]

    def test_pages_follow_the_color_scheme(self):
        for theme in ("bootstrap5", "mdb.light"):
            for scheme in ("light", "dark", "custom"):
                with self.subTest(theme=theme, scheme=scheme):
                    html = self.render(frontend_theme=theme, color_scheme=scheme)
                    self.assertEqual(self.page_theme(html), scheme)

    def test_mdb_dark_theme_is_always_dark(self):
        for scheme in ("light", "dark", "custom", ""):
            with self.subTest(scheme=scheme):
                html = self.render(frontend_theme="mdb.dark", color_scheme=scheme)
                self.assertEqual(self.page_theme(html), "dark")

    def test_fixed_navbar_without_a_class_matches_the_page(self):
        html = self.render(
            frontend_theme="mdb.dark",
            color_scheme="light",
            navbar_fixed=True,
            navbar_class="",
        )
        self.assertIn("navbar-dark bg-dark", html)
        self.assertNotIn("navbar-light", html)
