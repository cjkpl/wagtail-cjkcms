from django.test import SimpleTestCase
from wagtail.blocks.struct_block import StructBlockAdapter

from cjkcms.blocks.base_blocks import (
    WAGTAIL_HAS_COLLAPSIBLE_STRUCTS,
    CjkcmsAdvColumnSettings,
    CjkcmsAdvSettings,
    CjkcmsAdvTrackingSettings,
)


class AdvancedSettingsFormTests(SimpleTestCase):
    """
    A block's Advanced Settings are Wagtail's own collapsible panel, collapsed
    until opened. cjkcms's form template, whose button overlapped the panel's
    heading, is left for Wagtail 7.0, which draws no panel.
    """

    def editor_meta(self, block_class):
        block = block_class()
        block.set_name("settings")
        return StructBlockAdapter().js_args(block)[2]

    def test_settings_are_a_collapsed_panel(self):
        for block_class in (
            CjkcmsAdvSettings,
            CjkcmsAdvTrackingSettings,
            CjkcmsAdvColumnSettings,
        ):
            with self.subTest(block_class.__name__):
                meta = self.editor_meta(block_class)
                self.assertTrue(meta["collapsed"])
                self.assertEqual(meta["label"], "Advanced Settings")
                if WAGTAIL_HAS_COLLAPSIBLE_STRUCTS:
                    self.assertNotIn("formTemplate", meta)
                else:
                    self.assertIn("formTemplate", meta)
