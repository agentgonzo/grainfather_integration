"""Bottle cap color: stored per brew session and exposed on Batch Number."""

import asyncio
from unittest.mock import MagicMock

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from test_controls import _coordinator

from custom_components.grainfather import cap_color
from custom_components.grainfather.cap_color import (
    CAP_COLOR_OPTIONS,
    GrainfatherCapColorStore,
    cap_color_attributes,
)
from custom_components.grainfather.select import GrainfatherCapColorSelect


async def test_store_persists_colors(
    hass: HomeAssistant, hass_storage, monkeypatch
) -> None:
    monkeypatch.setattr(cap_color, "_SAVE_DELAY", 0)
    store = GrainfatherCapColorStore(hass, "entry1")
    await store.async_load()
    assert store.get(1001) is None

    store.async_set(1001, "red")
    store.async_set("1002", "blue")
    store.async_set(1002, "none")
    await asyncio.sleep(0.05)
    await hass.async_block_till_done()

    assert hass_storage["grainfather.entry1.cap_colors"]["data"] == {
        "colors": {"1001": "red"}
    }
    reloaded = GrainfatherCapColorStore(hass, "entry1")
    await reloaded.async_load()
    assert reloaded.get("1001") == "red"
    assert reloaded.get(1002) is None

    with pytest.raises(ValueError):
        store.async_set(1001, "tartan")


async def test_store_ignores_unknown_stored_colors(
    hass: HomeAssistant, hass_storage
) -> None:
    hass_storage["grainfather.entry1.cap_colors"] = {
        "version": 1,
        "key": "grainfather.entry1.cap_colors",
        "data": {"colors": {"1": "red", "2": "tartan"}},
    }
    store = GrainfatherCapColorStore(hass, "entry1")
    await store.async_load()
    assert store.get(1) == "red"
    assert store.get(2) is None


def test_attributes() -> None:
    assert cap_color_attributes("red") == {
        "cap_color": "red",
        "cap_color_hex": "#e53935",
    }
    assert cap_color_attributes(None) == {"cap_color": None, "cap_color_hex": None}


async def test_select_reads_and_sets_color(hass: HomeAssistant) -> None:
    coordinator, entry, fragment = _coordinator()
    coordinator.cap_colors = GrainfatherCapColorStore(hass, "entry1")
    coordinator.async_update_listeners = MagicMock()
    select = GrainfatherCapColorSelect(coordinator, entry, 1001, fragment)

    assert select.options == CAP_COLOR_OPTIONS
    assert select.current_option == "none"
    assert select.unique_id.endswith("_cap_color")

    await select.async_select_option("gold")
    assert select.current_option == "gold"
    coordinator.async_update_listeners.assert_called_once()

    with pytest.raises(HomeAssistantError, match="Unsupported cap color"):
        await select.async_select_option("tartan")
