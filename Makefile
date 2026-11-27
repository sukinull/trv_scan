PY ?= python3
PARAMS ?= config/scanner_params.yaml
OUT ?= hardware/out

.PHONY: setup cad test clean
setup:
	$(PY) -m pip install -r requirements.txt
cad:
	cd hardware/cad && $(PY) build.py ../../$(PARAMS) ../../$(OUT)
test:
	$(PY) -m pytest -q hardware/tests
clean:
	rm -rf $(OUT)
