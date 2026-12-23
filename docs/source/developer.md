# Developers

Design notes and considerations can be found in [](developer-design.md).

## Install

To install the package in `develop` mode:

```shell
cd Sphinx-Grasple-public
pip install -e .
```

## Testing

There are currently no automated tests. To check a change, build a small Sphinx project (or the documentation) that uses the extension:

```shell
cd Sphinx-Grasple-public/docs
make clean
make html
```

## Translations

The translated strings are stored in `teachbooks_sphinx_grasple/translations/jsons`. To convert them to locale files, run `_convert.py` in the `translations` folder (requires `msgfmt`).
