from types import SimpleNamespace

from django.template.loader import render_to_string
from django.test import SimpleTestCase
from django.utils.html import escape

from cjkcms.blocks import ButtonBlock, DownloadBlock, ImageLinkBlock
from cjkcms.blocks.content_blocks import NavExternalLinkBlock


class PlainTextTests(SimpleTestCase):
    text = """<b>Tom & "Jerry's"</b>"""

    def render(self, block, context=None, **fields):
        value = block.to_python({"settings": {}, **fields})
        return block.render(value, context=context or {})

    def test_nav_label(self):
        html = self.render(NavExternalLinkBlock(), link="/", display_text=self.text)
        self.assertIn(escape(self.text), html)

    def test_nav_label_from_user_profile(self):
        user = SimpleNamespace(is_authenticated=True, first_name=self.text)
        html = self.render(
            NavExternalLinkBlock(),
            context={"request": SimpleNamespace(user=user)},
            link="/",
            display_text="{{ user.first_name }}",
        )
        self.assertIn(escape(self.text), html)

    def test_button_title_and_label(self):
        html = self.render(ButtonBlock(), button_title=self.text, other_link="/")
        self.assertIn(f'title="{escape(self.text)}"', html)
        self.assertEqual(html.count(escape(self.text)), 2)

    def test_image_link_title_and_alt(self):
        html = self.render(ImageLinkBlock(), alt_text=self.text, other_link="/")
        self.assertIn(f'title="{escape(self.text)}"', html)
        self.assertIn(f'alt="{escape(self.text)}"', html)

    def test_download_label(self):
        html = self.render(DownloadBlock(), button_title=self.text)
        self.assertIn(escape(self.text), html)

    def test_search_description(self):
        html = render_to_string(
            "cjkcms/pages/search_result.html", {"page": {"search_description": self.text}}
        )
        self.assertIn(f"<p>{escape(self.text)}</p>", html)
