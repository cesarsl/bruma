.PHONY: render check verify package clean

render:
	python3 -m bruma.render

check:
	python3 -m bruma.render --check
	python3 -m unittest discover -s tests

verify: check
	python3 tests/validate_schema.py

package: verify
	python3 -m bruma.package

clean:
	rm -rf dist __pycache__ bruma/__pycache__ tests/__pycache__
