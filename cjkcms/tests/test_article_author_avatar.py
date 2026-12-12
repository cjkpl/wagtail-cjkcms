import pytest
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils.html import escape
from wagtail.admin.templatetags.wagtailadmin_tags import avatar_url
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
class ArticleAuthorAvatarTests(TestCase):
    """
    The article header shows the avatar of an author chosen in the article,
    never of the page owner (whoever created the page).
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

    def render(self, **fields):
        article = ArticlePage(title="Article", owner=self.editor, **fields)
        self.home.add_child(instance=article)
        article.save_revision().publish()
        response = self.client.get(article.url)
        self.assertEqual(response.status_code, 200)
        return response.content.decode()

    def avatar(self, user, name):
        return f'src="{escape(avatar_url(user))}" alt="{name}"'

    def test_author_avatar(self):
        content = self.render(author=self.writer)
        self.assertIn(self.avatar(self.writer, "Wanda Writer"), content)

    def test_no_avatar_without_an_author(self):
        content = self.render()
        self.assertNotIn("article-author-img", content)
        self.assertNotIn(escape(avatar_url(self.editor)), content)
