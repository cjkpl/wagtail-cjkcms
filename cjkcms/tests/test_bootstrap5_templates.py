import re
from pathlib import Path

from django.test import SimpleTestCase

import cjkcms
from cjkcms.blocks.content_blocks import ModalBlock

TEMPLATES = Path(cjkcms.__file__).parent / "templates"

# Class names Bootstrap 5 renamed or dropped. Every theme cjkcms offers is
# Bootstrap 5 based (MDB 5 included), so these no longer style anything.
BOOTSTRAP4_CLASS = re.compile(
    r"^(?:[mp][lr]-(?:[0-5]|auto)"
    r"|badge-(?:primary|secondary|success|danger|warning|info|light|dark)"
    r"|btn-block|form-group|form-row|custom-select|custom-control|sr-only"
    r"|no-gutters|float-(?:left|right)|text-(?:left|right)|font-weight-\w+|close)$"
)
# Bootstrap 4 plugin attributes; Bootstrap 5 reads data-bs-*, MDB data-mdb-*.
BOOTSTRAP4_ATTRIBUTE = re.compile(
    r'\sdata-(?:toggle|dismiss)="(?:modal|collapse|dropdown|tab|pill|tooltip'
    r'|popover|alert|offcanvas|carousel|button)"'
    r"|\sdata-(?:target|ride|slide|slide-to|parent)="
)
CLASS_ATTRIBUTE = re.compile(r'class="([^"]*)"')


class Bootstrap5TemplateTests(SimpleTestCase):
    def test_front_end_templates_use_bootstrap_5_names(self):
        templates = [*TEMPLATES.glob("*.html"), *(TEMPLATES / "cjkcms").rglob("*.html")]
        found = []
        for path in templates:
            for number, line in enumerate(path.read_text().splitlines(), 1):
                names = [
                    name
                    for value in CLASS_ATTRIBUTE.findall(line)
                    for name in value.split()
                    if BOOTSTRAP4_CLASS.match(name)
                ]
                if names or BOOTSTRAP4_ATTRIBUTE.search(line):
                    where = f"{path.relative_to(TEMPLATES)}:{number}"
                    found.append(f"{where}: {line.strip()}")
        self.assertEqual(found, [])

    def test_modal_block_button_opens_its_modal(self):
        block = ModalBlock()
        value = block.to_python(
            {"button_title": "Open", "header": "Hello", "content": [], "footer": []}
        )
        html = block.render(value, context={})
        modal_id = re.search(r'<div id="([^"]+)" class="modal fade"', html).group(1)
        self.assertIn(f'data-bs-toggle="modal" data-bs-target="#{modal_id}"', html)
        self.assertIn(f'data-mdb-modal-init data-mdb-target="#{modal_id}"', html)
        self.assertIn('data-bs-dismiss="modal" data-mdb-dismiss="modal"', html)
