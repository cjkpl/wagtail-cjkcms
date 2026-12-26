from django.test import TestCase

from cjkcms.blocks import AccordionBlock
from cjkcms.models import Accordion, AccordionPanel


class AccordionBlockTests(TestCase):
    def setUp(self):
        self.accordion = Accordion.objects.create(name="FAQ")

    def render(self):
        block = AccordionBlock()
        value = block.to_python({"accordion": self.accordion.pk, "settings": {}})
        return block.render(value, context={})

    def test_existing_panels_default_to_visible_and_keep_their_classes(self):
        AccordionPanel.objects.create(
            accordion=self.accordion,
            name="Outcome",
            custom_id="application-outcome",
            custom_css_class="m-2 p-2",
        )
        html = self.render()
        self.assertIn('class="accordion-item" id="application-outcome"', html)
        self.assertIn('class="m-2 p-2"', html)
        self.assertIn("Outcome", html)

    def test_first_visible_panel_opens_and_controls_still_match(self):
        AccordionPanel.objects.create(
            accordion=self.accordion,
            sort_order=0,
            name="Hidden question",
            content=[("html", "Hidden answer")],
            is_visible=False,
        )
        for order in (1, 2):
            AccordionPanel.objects.create(
                accordion=self.accordion, name=f"Question {order}", sort_order=order
            )
        html = self.render()
        self.assertNotIn("Hidden", html)
        self.assertNotIn('id=""', html)
        self.assertEqual(html.count('aria-expanded="true"'), 1)
        self.assertEqual(html.count('aria-expanded="false"'), 1)
        first = f"{self.accordion.pk}-1"
        self.assertIn(f'data-bs-target="#collapse-{first}"', html)
        self.assertIn(f'id="collapse-{first}"', html)
        self.assertIn(f'id="accordion-heading-{first}"', html)
        self.assertIn(f'aria-labelledby="accordion-heading-{first}"', html)
        self.assertIn('class="accordion-collapse collapse show"', html)

    def test_all_hidden_leaves_no_accordion(self):
        AccordionPanel.objects.create(
            accordion=self.accordion, name="Draft", is_visible=False
        )
        self.assertNotIn("accordion", self.render())
