.PHONY: render check verify integration package clean

render:
	python3 -m bruma.render

check:
	python3 -m bruma.render --check
	python3 -m unittest discover -s tests

verify: check
	python3 tests/validate_schema.py

integration:
	python3 -m unittest discover -s tests -p integration.py -v

package: verify
	python3 -m bruma.package

clean:
	rm -rf dist __pycache__ bruma/__pycache__ tests/__pycache__
