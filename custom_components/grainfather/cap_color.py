"""Bottle cap colors for brew sessions.

The Grainfather cloud has no field for this, so the colors are stored in Home
Assistant, keyed by brew session ID. Cards read them from the Batch Number
sensor's ``cap_color`` and ``cap_color_hex`` attributes.
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store

from .const import DOMAIN

CAP_COLOR_NONE = "none"

# Option -> CSS color. Order is the order shown in the select.
CAP_COLORS: dict[str, str] = {
    "red": "#e53935",
    "orange": "#fb8c00",
    "yellow": "#fdd835",
    "green": "#43a047",
    "blue": "#1e88e5",
    "purple": "#8e24aa",
    "pink": "#ec407a",
    "brown": "#8d6e63",
    "black": "#212121",
    "white": "#fafafa",
    "silver": "#b0bec5",
    "gold": "#d4af37",
}

CAP_COLOR_OPTIONS = [CAP_COLOR_NONE, *CAP_COLORS]

_STORAGE_VERSION = 1
_SAVE_DELAY = 1  # seconds


class GrainfatherCapColorStore:
    """Cap color per brew session ID, persisted in Home Assistant storage."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self._store: Store[dict[str, Any]] = Store(
            hass, _STORAGE_VERSION, f"{DOMAIN}.{entry_id}.cap_colors"
        )
        self._colors: dict[str, str] = {}

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self._colors = {
            str(session_id): color
            for session_id, color in data.get("colors", {}).items()
            if color in CAP_COLORS
        }

    def get(self, brew_session_id: int | str | None) -> str | None:
        if brew_session_id is None:
            return None
        return self._colors.get(str(brew_session_id))

    @callback
    def async_set(self, brew_session_id: int | str, color: str) -> None:
        key = str(brew_session_id)
        if color == CAP_COLOR_NONE:
            self._colors.pop(key, None)
        elif color in CAP_COLORS:
            self._colors[key] = color
        else:
            raise ValueError(f"Unsupported cap color: {color}")
        self._store.async_delay_save(self._data_to_save, _SAVE_DELAY)

    @callback
    def _data_to_save(self) -> dict[str, Any]:
        return {"colors": dict(self._colors)}


def cap_color_attributes(color: str | None) -> dict[str, str | None]:
    return {"cap_color": color, "cap_color_hex": CAP_COLORS.get(color or "")}
