PYTHON ?= python3
.PHONY: check
check:
	$(PYTHON) -m unittest
	$(PYTHON) -O -m unittest
	$(PYTHON) verify.py
	$(PYTHON) -O verify.py
	(cd history && shasum -a 256 -c SHA256SUMS)
