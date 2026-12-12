import pytest
from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.test import TestCase, override_settings
from wagtail.models import Page

from cjkcms.models.cms_models import ArticlePage, WebPage


@override_settings(
    STORAGES={
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }
)
@pytest.mark.django_db
class SeoAuthorTests(TestCase):
    """
    An article is attributed to the author chosen in it, never to the page
    owner (whoever created the page), whose name is not published.
    """

    def setUp(self):
        User = get_user_model()
        self.writer = User.objects.create_user(
            "writer", "writer@example.com", first_name="Wanda", last_name="Writer"
        )
        self.editor = User.objects.create_user(
            "editor", "editor@example.com", first_name="Eddie", last_name="Editor"
        )
        self.home = Page.objects.get(path="00010001")

    def add(self, page_class, title, **fields):
        page = page_class(title=title, owner=self.editor, **fields)
        self.home.add_child(instance=page)
        page.save_revision().publish()
        return page

    def test_display_name_then_author(self):
        displayed = self.add(
            ArticlePage, "Displayed", author=self.writer, author_display="W. W."
        )
        self.assertEqual(displayed.seo_author, "W. W.")
        authored = self.add(ArticlePage, "Authored", author=self.writer)
        self.assertEqual(authored.seo_author, "Wanda Writer")
        self.assertEqual(
            authored.seo_struct_article_dict["author"]["name"], "Wanda Writer"
        )

    def test_owner_is_not_named_as_author(self):
        self.assertEqual(self.add(ArticlePage, "Article").seo_author, "")
        self.assertEqual(self.add(WebPage, "Web page").seo_author, "")

    def test_listings_without_author_name_nobody(self):
        article = self.add(ArticlePage, "Article")
        search_result = render_to_string(
            "cjkcms/pages/article_page.search.html",
            {"page": article, "pagetypes": []},
        )
        media_list = render_to_string(
            "cjkcms/blocks/pagelist_article_media.html",
            {"pages": [article], "self": {"settings": {}, "show_preview": False}},
        )
        for html in (search_result, media_list):
            self.assertIn("Article", html)
            self.assertNotIn("Eddie Editor", html)
            self.assertNotIn("&bull;", html)

    def test_listings_name_the_author(self):
        article = self.add(ArticlePage, "Article", author=self.writer)
        search_result = render_to_string(
            "cjkcms/pages/article_page.search.html",
            {"page": article, "pagetypes": []},
        )
        self.assertIn('<span class="article-author">Wanda Writer</span>', search_result)
