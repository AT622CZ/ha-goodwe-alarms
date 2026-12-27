"""Senzory: poslední alarm, počet za 24 h, celá historie."""

from __future__ import annotations

from collections import Counter

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.const import EntityCategory

from .const import HISTORY_ATTR, KAT_INFO, KAT_SIT, KATEGORIE
from .entita import AlarmEntita, popis


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities(
        trida(h) for h in entry.runtime_data for trida in (PosledniAlarm, Alarmy24h, Historie)
    )


class PosledniAlarm(AlarmEntita, SensorEntity):
    _attr_translation_key = "last_alarm"
    _attr_icon = "mdi:alert-circle-outline"

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "posledni_alarm")

    @property
    def available(self) -> bool:
        return self.hlidac.nacteno is not None

    @property
    def native_value(self):
        if not self.hlidac.zaznamy:
            return None
        return self.hlidac.zaznamy[0]["name"][:255]

    @property
    def extra_state_attributes(self):
        z = self.hlidac.zaznamy
        if not z:
            return None
        porucha = next((x for x in z if x["category"] not in (KAT_SIT, KAT_INFO)), None)
        return {
            **popis(z[0]),
            "last_non_grid": popis(porucha) if porucha else None,
        }


class Alarmy24h(AlarmEntita, SensorEntity):
    _attr_translation_key = "alarms_24h"
    _attr_icon = "mdi:counter"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "alarmy_24h")

    @property
    def available(self) -> bool:
        return self.hlidac.nacteno is not None

    @property
    def native_value(self) -> int:
        return len(self.hlidac.za_24h())

    @property
    def extra_state_attributes(self):
        pocty = Counter(z["category"] for z in self.hlidac.za_24h())
        return {k: pocty.get(k, 0) for k in KATEGORIE}


class Historie(AlarmEntita, SensorEntity):
    """Stav = počet alarmů v paměti měniče, seznam je v atributu (neukládá se do databáze)."""

    _attr_translation_key = "history"
    _attr_icon = "mdi:history"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({"records", "last_read"})

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "historie")

    @property
    def native_value(self):
        return len(self.hlidac.zaznamy) if self.hlidac.nacteno else None

    @property
    def extra_state_attributes(self):
        h = self.hlidac
        return {
            "last_read": h.nacteno.isoformat() if h.nacteno else None,
            "error": h.chyba,
            "format": h.format.klic if h.format else None,
            "records": [
                {
                    "time": z["time"].strftime("%Y-%m-%d %H:%M:%S"),
                    "end": z["end"].strftime("%Y-%m-%d %H:%M:%S") if z.get("end") else None,
                    "name": z["name"],
                    "category": z["category"],
                    "mode": z["mode"],
                    "code": z["code"],
                    "temperature": z.get("temperature"),
                }
                for z in h.zaznamy[:HISTORY_ATTR]
            ],
        }
