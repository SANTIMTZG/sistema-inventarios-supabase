from pathlib import Path
import re
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


def luminance(hex_color: str) -> float:
    values = [
        int(hex_color[index : index + 2], 16) / 255
        for index in (1, 3, 5)
    ]
    linear = [
        value / 12.92
        if value <= 0.04045
        else ((value + 0.055) / 1.055) ** 2.4
        for value in values
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first: str, second: str = "#ffffff") -> float:
    light, dark = sorted(
        (luminance(first), luminance(second)),
        reverse=True,
    )
    return (light + 0.05) / (dark + 0.05)


class ResponsiveAccessibilityTests(TestCase):
    def setUp(self):
        self.tokens = (ROOT / "static" / "tokens.css").read_text(
            encoding="utf-8"
        )
        self.styles = (ROOT / "static" / "styles.css").read_text(
            encoding="utf-8"
        )

    def token_value(self, name: str) -> str:
        match = re.search(rf"--{re.escape(name)}:\s*([^;]+);", self.tokens)
        self.assertIsNotNone(match, name)
        return match.group(1).strip()

    def test_semantic_text_colors_meet_aa_contrast(self):
        for token in (
            "ds-color-blue-600",
            "ds-color-green-600",
            "ds-color-amber-600",
            "ds-color-red-600",
            "ds-color-violet-600",
            "ds-color-slate-500",
            "ds-color-slate-400",
        ):
            self.assertGreaterEqual(
                contrast(self.token_value(token)),
                4.5,
                token,
            )

    def test_typography_and_controls_have_accessible_minimums(self):
        font_sizes = re.findall(
            r"--ds-font-size-[\w-]+:\s*(\d+)px",
            self.tokens,
        )
        self.assertTrue(font_sizes)
        self.assertGreaterEqual(min(map(int, font_sizes)), 12)
        self.assertEqual(self.token_value("ds-control-height-md"), "44px")
        self.assertEqual(self.token_value("ds-control-height-lg"), "48px")

    def test_all_four_responsive_contexts_are_defined(self):
        for query in (
            "@media (min-width: 1440px)",
            "@media (min-width: 981px) and (max-width: 1199px)",
            "@media (max-width: 980px)",
            "@media (max-width: 700px)",
        ):
            self.assertIn(query, self.styles)

    def test_keyboard_focus_and_reduced_motion_are_global(self):
        self.assertIn(".skip-link:focus", self.styles)
        self.assertIn(":focus-visible", self.styles)
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.styles)
        application = (
            ROOT / "inventory_ui" / "application.py"
        ).read_text(encoding="utf-8")
        self.assertEqual(application.count('class="skip-link"'), 4)
        self.assertEqual(application.count('tabindex="-1"'), 4)

    def test_accessibility_audit_is_visible_in_design_system(self):
        source = (
            ROOT / "inventory_ui" / "views" / "design_system.py"
        ).read_text(encoding="utf-8")
        self.assertIn("accessibility_audit_panel()", source)

    def test_review_is_documented(self):
        documentation = (
            ROOT / "docs" / "responsive-accessibility.md"
        ).read_text(encoding="utf-8")
        for section in (
            "## Breakpoints",
            "## Pantallas revisadas",
            "## Contraste",
            "## Tipografía",
            "## Teclado y foco",
            "## Campos y lectores de pantalla",
            "## Áreas táctiles",
            "## Movimiento",
        ):
            self.assertIn(section, documentation)
