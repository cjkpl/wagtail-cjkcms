from django.test import RequestFactory, TestCase
from wagtail.models import Page

from cjkcms.blocks import NAVIGATION_STREAMBLOCKS
from cjkcms.blocks.content_blocks import NavPageLinkBlock, NavPageLinkStructValue
from cjkcms.models.cms_models import WebPage

PAGE_LINK = dict(NAVIGATION_STREAMBLOCKS)["page_link"]


class NavPageLinkAnchorTests(TestCase):
    def setUp(self):
        home_page = Page.objects.get(path="00010001")
        self.page = WebPage(title="About", slug="about")
        home_page.add_child(instance=self.page)

    def value(self, block=None, **data):
        block = block or NavPageLinkBlock()
        return block.to_python({"page": self.page.pk, "settings": {}, **data})

    def test_no_anchor_gives_no_fragment(self):
        self.assertEqual(self.value().anchor_fragment, "")
        self.assertEqual(self.value(anchor="  ").anchor_fragment, "")

    def test_anchor_becomes_fragment(self):
        self.assertEqual(self.value(anchor="history").anchor_fragment, "#history")

    def test_leading_hash_and_spaces_are_accepted(self):
        self.assertEqual(self.value(anchor=" #history ").anchor_fragment, "#history")

    def test_menu_page_link_has_anchor(self):
        """The page link used in navbars inherits the anchor and its value class."""
        self.assertIn("anchor", PAGE_LINK.child_blocks)
        value = self.value(PAGE_LINK, anchor="history", sub_links=[])
        self.assertIsInstance(value, NavPageLinkStructValue)
        self.assertEqual(value.anchor_fragment, "#history")

    def test_rendered_url_has_anchor(self):
        html = PAGE_LINK.render(
            self.value(PAGE_LINK, anchor="history", sub_links=[]), context={}
        )
        self.assertIn('href="/about/#history"', html)

    def test_rendered_url_without_anchor_is_unchanged(self):
        html = PAGE_LINK.render(self.value(PAGE_LINK, sub_links=[]), context={})
        self.assertIn('href="/about/"', html)

    def test_anchored_link_is_not_marked_active(self):
        """On the linked page, only the link to the whole page is active."""
        context = {"page": self.page, "request": RequestFactory().get("/about/")}
        plain = PAGE_LINK.render(self.value(PAGE_LINK, sub_links=[]), context)
        anchored = PAGE_LINK.render(
            self.value(PAGE_LINK, anchor="history", sub_links=[]), context
        )
        self.assertRegex(plain, r"class=\"[^\"]*\bactive\b")
        self.assertNotRegex(anchored, r"class=\"[^\"]*\bactive\b")


class NavLinkDescriptionTests(TestCase):
    def setUp(self):
        home_page = Page.objects.get(path="00010001")
        self.page = WebPage(title="About", slug="about")
        home_page.add_child(instance=self.page)

    def render(self, description="", sub_description=""):
        value = PAGE_LINK.to_python(
            {
                "page": self.page.pk,
                "description": description,
                "settings": {},
                "sub_links": [
                    {
                        "type": "external_link",
                        "value": {
                            "display_text": "Our history",
                            "link": "/about/#history",
                            "description": sub_description,
                            "settings": {},
                        },
                    }
                ],
            }
        )
        return PAGE_LINK.render(value, context={})

    def test_description_is_shown_in_dropdown(self):
        html = self.render(sub_description="Forty years of harm reduction")
        self.assertIn("Forty years of harm reduction</small>", html)

    def test_no_description_adds_no_markup(self):
        self.assertNotIn("<small", self.render())

    def test_top_level_description_is_not_shown(self):
        """The default navbar has no room for it; custom templates may use it."""
        self.assertNotIn("Top level note", self.render(description="Top level note"))
