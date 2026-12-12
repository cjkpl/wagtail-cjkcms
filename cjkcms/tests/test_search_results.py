from contextlib import ExitStack
from unittest.mock import patch

import pytest
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from wagtail.documents.models import Document
from wagtail.models import Page

from cjkcms.models.cms_models import ArticlePage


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
class TestSearchResultTemplates(TestCase):
    """
    Each search result is rendered once, with its own search_template, or
    with cjkcms/pages/search_result.html when it has none. Non-page models
    (here documents) can be searched when they set search_filterable.
    """

    def setUp(self):
        self.client = Client()
        home = Page.objects.get(path="00010001")
        self.article = ArticlePage(title="Harm reduction article")
        home.add_child(instance=self.article)
        self.article.save_revision().publish()
        # Not saved: the search backend is replaced, so only its URL is needed.
        self.document = Document(
            id=4321, title="Harm reduction report", file="documents/report.pdf"
        )
        self.document_url = "/documents/4321/report.pdf"

    def search(self, **attrs):
        results = {ArticlePage: [self.article], Document: [self.document]}

        def search_model_backend(model, query, locale):
            return results.get(model, [])

        with ExitStack() as stack:
            stack.enter_context(
                patch.object(Document, "search_filterable", True, create=True)
            )
            for name, value in attrs.items():
                stack.enter_context(patch.object(Document, name, value, create=True))
            stack.enter_context(
                patch("cjkcms.views.search_model_backend", search_model_backend)
            )
            response = self.client.get(reverse("cjkcms_search"), {"s": "harm"})
        self.assertEqual(response.status_code, 200)
        return response.content.decode()

    def test_each_result_is_rendered_once(self):
        content = self.search()
        self.assertEqual(content.count(">Harm reduction report</a>"), 1)
        self.assertEqual(content.count(">Harm reduction article</a>"), 1)
        self.assertNotIn('href=""', content)

    def test_non_page_result_without_search_template_uses_the_default(self):
        content = self.search()
        self.assertIn(
            f'<a href="{self.document_url}" class="stretched-link">'
            "Harm reduction report</a>",
            content,
        )

    def test_non_page_result_uses_its_search_template(self):
        content = self.search(search_template="cjkcms/pages/article_page.search.html")
        self.assertEqual(content.count(">Harm reduction report</a>"), 1)
        self.assertIn(
            f'<h4><a href="{self.document_url}">Harm reduction report</a></h4>',
            content,
        )
        # No second, empty result for the same object
        self.assertNotIn('href=""', content)

    def test_page_result_uses_its_search_template(self):
        content = self.search()
        # ArticlePage.search_template is cjkcms/pages/article_page.search.html
        self.assertIn(
            f'<h4><a href="{self.article.url}">Harm reduction article</a></h4>',
            content,
        )
