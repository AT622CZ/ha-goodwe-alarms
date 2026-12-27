<img src="docs/icon.png" width="96" alt="">

# GoodWe alarms → Home Assistant

> **Status:** early version, tested on one GW10K-ET and one GW15K-ET. Not affiliated with GoodWe.
> **Stav:** první verze, vyzkoušeno na jednom GW10K-ET a jednom GW15K-ET. S firmou GoodWe nesouvisí.

[English](#english) · [Česky](#česky)

## English

Reads the **alarm history stored in the inverter memory** (the list SolarGo shows on its
*Alarm* tab), locally and without the cloud. Alarm names are in English or Czech,
depending on the Home Assistant language.

It is an add-on to the
[GoodWe Inverter (experimental)](https://github.com/mletenay/home-assistant-goodwe-inverter)
integration, which **must be installed and connected first**. It reuses that connection,
so there is no second client polling the inverter. The GoodWe integration built into
Home Assistant has not been tested.

**Install (HACS):** ⋮ → Custom repositories → `https://github.com/AT622CZ/ha-goodwe-alarms`,
type *Integration* → download → restart → Settings → Devices & services → Add → *GoodWe alarms*.
There is nothing to configure. After adding another inverter, reload this integration.

| Entity | Meaning |
|---|---|
| `sensor` Last alarm | name; attributes `time`, `end`, `cause`, `code`, `category`, `temperature` (°C, 5–10 kW only), `last_non_grid` |
| `sensor` Alarms in 24 h | count; attributes `fault`, `battery`, `grid`, `info` |
| `sensor` Alarm history | number of alarms in memory; attribute `records` holds the newest 200 |
| `event` New alarm | type `fault` / `battery` / `grid` / `info`; attributes `text`, `count`, `inverter`, `records` |
| `button` Read history | reads the whole memory again |

A new alarm is picked up within about a minute when the current error code changes,
otherwise within an hour.

**What it writes:** only the history page number, holding register 47016, the same way SolarGo does.
Opening the alarm list in SolarGo at the same moment may switch the page under each other.

### Dashboard

[docs/dashboard.yaml](docs/dashboard.yaml) shows the overview, faults and the whole history of all inverters
(labels in Czech). Settings → Dashboards → Add dashboard → New dashboard from scratch, open it → ✏️ → ⋮ → Raw configuration editor,
replace the content with the file. Nothing to adjust.

Real alarms of a second-hand GW15K-ET, shown in a test Home Assistant: relay failures, CPLD protection and
hardware overcurrent on phase L1. The temperature is empty because the 15–30 kW platform does not store it.

![Dashboard](docs/screenshot-dashboard.png)

<img src="docs/screenshot-mobile.png" height="480" alt="Dashboard on a phone"> <img src="docs/screenshot-entities.png" height="480" alt="Entities of one inverter">

### Protocol notes

| | ET 15–30 kW platform | ET 5–10 kW platform |
|---|---|---|
| page select (function 06) | 47016 | 47016 |
| read block | 55252, 65 registers | 55000, 67 registers |
| records start at byte | 0 | 4 |
| page counter | last register, newest page = value − 1 | last register, newest page = value |

There are up to 64 pages of 8 records, 16 bytes each. The time is a Unix timestamp holding inverter **local** time.

* 15–30 kW record: time (4 bytes), bit mask (2), subcode (2), mode (2), fault register 32000+ (2), sequence (2), checksum = sum of the first 14 bytes (2).
* 5–10 kW record: time (4), 32-bit mask (4), type (1: 1 error, 2 warning, 3 BMS alarm, 4 BMS warning), mode (1), AFCI code (1), temperature (1), sequence (2), unknown (2). A zero mask means the error has cleared.
* The 5–10 kW block has to be read whole; single register reads return the page counter.

Found something wrong or have another model? Open an issue with the model, the `format` and `error`
attributes of *Alarm history* and a screenshot of the SolarGo list. Remove the serial number first.

## Česky

Čte **historii alarmů uloženou v paměti měniče** (to, co SolarGo ukazuje na kartě *Alarm*),
místně a bez cloudu. Názvy jsou česky, když má Home Assistant češtinu, jinak anglicky.

Je to doplněk k integraci
[GoodWe Inverter (experimental)](https://github.com/mletenay/home-assistant-goodwe-inverter),
která **musí být nainstalovaná a připojená**. Používá její spojení, takže se měniče neptají
dva klienti. S integrací GoodWe vestavěnou v Home Assistantu to vyzkoušené není.

**Instalace přes HACS:** ⋮ → Vlastní repozitáře → `https://github.com/AT622CZ/ha-goodwe-alarms`,
typ *Integrace* → stáhnout → restart → Nastavení → Zařízení a služby → Přidat → *GoodWe alarms*.
Nic se nenastavuje. Po přidání dalšího měniče stačí integraci znovu načíst.

| Entita | Význam |
|---|---|
| `sensor` Poslední alarm | název; atributy `time`, `end`, `cause`, `code`, `category`, `temperature` (°C v době alarmu, jen 5–10 kW), `last_non_grid` (poslední, který nebyl od sítě) |
| `sensor` Alarmy za 24 h | počet; atributy `fault` (poruchy), `battery`, `grid` (síť), `info` |
| `sensor` Historie alarmů | počet alarmů v paměti; atribut `records` má posledních 200 |
| `event` Nový alarm | typ `fault` / `battery` / `grid` / `info`; atributy `text`, `count`, `inverter`, `records` |
| `button` Načíst historii | přečte celou paměť znovu |

Do měniče zapisuje jen číslo stránky historie (registr 47016), stejně jako SolarGo.

**Dashboard:** [docs/dashboard.yaml](docs/dashboard.yaml) ukazuje přehled, poruchy a celou historii všech měničů.
Nastavení → Ovládací panely → Přidat ovládací panel → Nový panel od začátku, otevřít → ✏️ → ⋮ → Editor zdrojového kódu
a obsah nahradit tímto souborem. Nic se v něm neupravuje.

Skutečné alarmy ojetého GW15K-ET, zobrazené ve zkušebním Home Assistantu: poruchy relé, ochrana CPLD a hardwarový
nadproud fáze L1. Teplota je prázdná, protože ji řada 15–30 kW neukládá.

![Dashboard](docs/screenshot-dashboard.png)

<img src="docs/screenshot-mobile.png" height="480" alt="Dashboard na telefonu"> <img src="docs/screenshot-entities.png" height="480" alt="Entity jednoho měniče">

Příklad automatizace / example automation:

```yaml
alias: GoodWe – hlášení poruchy
triggers:
  - trigger: state
    entity_id: event.goodwe_alarmy_novy_alarm   # upravte / adjust
    not_from: unavailable
    not_to: [unavailable, unknown]
conditions:
  - condition: template
    value_template: "{{ trigger.to_state.attributes.event_type in ['fault', 'battery'] }}"
actions:
  - action: notify.notify
    data:
      title: "{{ trigger.to_state.attributes.inverter }}"
      message: "{{ trigger.to_state.attributes.text }}"
```

## Development

```
pip install pytest-homeassistant-custom-component goodwe==0.4.10
pytest
```
