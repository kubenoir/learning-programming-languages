# Gyakori parancsok. Használat: make <cél>
PY := .venv/bin/python
KONFIG ?= konfig/alap.toml

.PHONY: telepit adat teszt ellenoriz tanit ertekel export kiszolgal kontener

telepit:            ## virtuális környezet és a csomag fejlesztői telepítése
	python3.14 -m venv .venv
	.venv/bin/pip install -e ".[tanitas,dev]"

adat:               ## a beans adatkészlet letöltése (ha még nincs meg)
	.venv/bin/babfelismero-adat ../adat/babok

ellenoriz:          ## kódstílus és statikus ellenőrzés
	.venv/bin/ruff check .
	.venv/bin/ruff format --check .

teszt:              ## egység- és API-tesztek
	.venv/bin/pytest -q

tanit:              ## tanítás a konfigurációs fájl alapján
	.venv/bin/babfelismero-tanit $(KONFIG)

ertekel:            ## részletes kiértékelés a teszthalmazon (kimenet/ertekeles.json)
	.venv/bin/babfelismero-ertekel $(KONFIG)

export:             ## a betanított modell exportálása ONNX-be
	.venv/bin/babfelismero-export kimenet/modell.pt kimenet

kiszolgal:          ## a szolgáltatás indítása helyben
	MODELL_MAPPA=kimenet .venv/bin/uvicorn babfelismero.api:app --port 8000

kontener:           ## konténerkép építése (az export után)
	docker build -t babfelismero:1.0.0 .
