"""Konstanty integrace GoodWe alarmy."""

from datetime import timedelta

DOMAIN = "goodwe_alarmy"
GOODWE_DOMAIN = "goodwe"

TICK = timedelta(seconds=60)        # kontrola změny aktuální chyby (jen z paměti HA)
REFRESH = timedelta(hours=1)        # pravidelné čtení nejnovější stránky
RETRY = timedelta(minutes=5)        # opakování po neúspěchu
UNSUPPORTED_RETRY = timedelta(hours=24)

REG_PAGE = 47016                    # Error Log Read Page (jediný registr, do kterého se zapisuje)
PAGES = 64                          # kruhová paměť 64 stránek po 8 záznamech
MAX_RECORDS = PAGES * 8
HISTORY_ATTR = 200                  # kolik záznamů dát do atributu pro tabulku
POSLEDNICH = 5                      # kolik posledních alarmů má vlastní senzor

KAT_PORUCHA = "fault"
KAT_BATERIE = "battery"
KAT_SIT = "grid"
KAT_INFO = "info"
KATEGORIE = [KAT_PORUCHA, KAT_BATERIE, KAT_SIT, KAT_INFO]   # podle závažnosti
