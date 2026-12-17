.PHONY: render check verify package

render:
	python3 render.py

check:
	python3 render.py --check
	python3 -m unittest discover -s tests

verify: check
	python3 tests/validate_schema.py

package: verify
	python3 package_themes.py
