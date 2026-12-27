"""GoodWe alarmy – historie alarmů z paměti měničů.

Doplněk k integraci GoodWe (mletenay). Používá její spojení s měničem, takže
se požadavky řadí za sebe a na port 8899 se neptají dva klienti najednou.
Zapisuje se jen výběr stránky historie: registr 47016, u ETC/BTC 55100, stejně jako v SolarGo.
"""

from __future__ import annotations

import json
from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import GOODWE_DOMAIN
from .hlidac import Hlidac

PLATFORMS = [Platform.SENSOR, Platform.EVENT, Platform.BUTTON]


def _nacti_kody() -> dict[str, list[str]]:
    return json.loads((Path(__file__).parent / "g3_codes.json").read_text("utf-8"))


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    kody = await hass.async_add_executor_job(_nacti_kody)
    cesky = hass.config.language == "cs"
    hlidaci = [
        Hlidac(hass, ge.entry_id, ge.unique_id or ge.entry_id, ge.title, kody, cesky)
        for ge in hass.config_entries.async_entries(GOODWE_DOMAIN)
        if not ge.disabled_by
    ]
    for h in hlidaci:
        await h.async_nacti_ulozene()
    entry.runtime_data = hlidaci
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    for h in hlidaci:
        h.async_start(entry)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
