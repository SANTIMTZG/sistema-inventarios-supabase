"""Primitivas semánticas del sistema de diseño local."""

from enum import StrEnum
from html import escape


class StatusTone(StrEnum):
    SUCCESS = "success"
    WARNING = "warning"
    DANGER = "danger"
    INFO = "info"
    NEUTRAL = "neutral"


class CardVariant(StrEnum):
    DEFAULT = "default"
    MUTED = "muted"
    INTERACTIVE = "interactive"
    METRIC = "metric"


class IconName(StrEnum):
    DASHBOARD = "dashboard"
    BOX = "box"
    MOVEMENT = "movement"
    TAG = "tag"
    CHART = "chart"
    USERS = "users"
    AUDIT = "audit"
    SETTINGS = "settings"
    SEARCH = "search"
    BELL = "bell"
    PLUS = "plus"
    CHEVRON = "chevron"
    CHECK = "check"
    WARNING = "warning"


_ICON_PATHS = {
    IconName.DASHBOARD: '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
    IconName.BOX: '<path d="m4 7 8-4 8 4-8 4-8-4Z"/><path d="m4 7 8 4 8-4v10l-8 4-8-4V7Z"/><path d="M12 11v10"/>',
    IconName.MOVEMENT: '<path d="M7 7h12l-3-3m3 3-3 3M17 17H5l3 3m-3-3 3-3"/>',
    IconName.TAG: '<path d="M20 13 13 20l-9-9V4h7l9 9Z"/><circle cx="8.5" cy="8.5" r="1.5"/>',
    IconName.CHART: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    IconName.USERS: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/>',
    IconName.AUDIT: '<path d="M6 2h9l5 5v15H6Z"/><path d="M14 2v6h6M9 13h6M9 17h6"/>',
    IconName.SETTINGS: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M4.9 4.9 7 7m10 10 2.1 2.1M19.1 4.9 17 7M7 17l-2.1 2.1"/>',
    IconName.SEARCH: '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    IconName.BELL: '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/>',
    IconName.PLUS: '<path d="M12 5v14M5 12h14"/>',
    IconName.CHEVRON: '<path d="m9 18 6-6-6-6"/>',
    IconName.CHECK: '<path d="m5 12 4 4L19 6"/>',
    IconName.WARNING: '<path d="M12 3 2 21h20L12 3Z"/><path d="M12 9v5m0 3h.01"/>',
}


def icon(name: IconName | str, size: int = 18, label: str = "") -> str:
    """Return an outlined SVG from the single approved icon family."""
    icon_name = IconName(name)
    aria = f'aria-label="{escape(label)}"' if label else 'aria-hidden="true"'
    return (
        f'<svg class="ds-icon" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round" {aria}>'
        f"{_ICON_PATHS[icon_name]}</svg>"
    )


def status_badge(label: str, tone: StatusTone | str = StatusTone.NEUTRAL) -> str:
    """Render a consistent semantic status label."""
    return (
        f'<span class="ds-status ds-status--{StatusTone(tone).value}">'
        f"{escape(label)}</span>"
    )


def card(
    content: str,
    variant: CardVariant | str = CardVariant.DEFAULT,
    extra_class: str = "",
) -> str:
    """Wrap trusted application markup in a standardized card surface."""
    classes = f"ds-card ds-card--{CardVariant(variant).value} {extra_class}".strip()
    return f'<section class="{classes}">{content}</section>'
