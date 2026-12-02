from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class DialogComponentTests(TestCase):
    def test_all_requested_dialog_specs_exist(self):
        source = (ROOT / "inventory_ui" / "dialogs.py").read_text(
            encoding="utf-8"
        )
        for key in (
            '"delete"',
            '"deactivate"',
            '"movement"',
            '"commit"',
            '"rollback"',
            '"cancel-request"',
            '"reverse-movement"',
            '"close-incident"',
            '"unsaved"',
            '"quick-view"',
        ):
            self.assertIn(key, source)

    def test_dialogs_are_reusable_and_interactive(self):
        source = (ROOT / "inventory_ui" / "dialogs.py").read_text(
            encoding="utf-8"
        )
        for symbol in (
            "class DialogTone",
            "class DialogSpec",
            "class DialogParts",
            "def modal_dialog",
            "def dialog_gallery",
            "trigger.click",
            "parts.cancel.click",
            "parts.confirm.click",
        ):
            self.assertIn(symbol, source)

    def test_gallery_is_connected_to_design_system_page(self):
        source = (
            ROOT / "inventory_ui" / "views" / "design_system.py"
        ).read_text(encoding="utf-8")
        self.assertIn("from ..dialogs import dialog_gallery", source)
        self.assertIn("dialog_gallery()", source)

    def test_dialog_variants_are_documented(self):
        documentation = (ROOT / "docs" / "modals.md").read_text(
            encoding="utf-8"
        )
        for section in (
            "## Anatomía",
            "## Variantes",
            "## Accesibilidad y comportamiento",
        ):
            self.assertIn(section, documentation)
