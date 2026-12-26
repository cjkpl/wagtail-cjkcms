from unittest.mock import patch

from django.template import Context, Template
from django.test import SimpleTestCase

from cjkcms.models import LayoutSettings
from cjkcms.settings import cms_settings


class FrontendAssetsTests(SimpleTestCase):
    def test_stylesheets_can_be_omitted_independently(self):
        layout = LayoutSettings(
            id=1,
            frontend_theme="bootstrap5",
            color_scheme="custom",
            bootstrap_icons=True,
            awesome_cdn=True,
            custom_font=True,
            font_url="https://example.com/font.css",
            font_family="Example",
        )
        assets = {
            "theme_css": cms_settings.CJKCMS_THEME_FILES["bootstrap5"][0],
            "custom_colors": "cjkcms-custom-theme.css",
            "bootstrap_icons": "bootstrap-icons.css",
            "font_awesome": "font-awesome/",
            "custom_font": layout.font_url,
        }
        with patch.object(LayoutSettings, "for_request", return_value=layout):
            for omitted in assets:
                with self.subTest(omitted=omitted):
                    template = Template(
                        '{% extends "cjkcms/snippets/frontend_assets.html" %}'
                        "{% block " + omitted + " %}{% endblock %}"
                    )
                    html = template.render(
                        Context(
                            {"settings": {"cjkcms": {"LayoutSettings": layout}}, "request": None}
                        )
                    )
                    for name, url in assets.items():
                        self.assertEqual(html.count(url), int(name != omitted))
                    self.assertEqual("font-family:" in html, omitted != "custom_font")
