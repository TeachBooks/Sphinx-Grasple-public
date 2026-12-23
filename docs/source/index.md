# teachbooks-sphinx-grasple

```{toctree}
:hidden:

install
syntax
developer
developer-design
```

**A Grasple extension for Sphinx**.

This package contains a [Sphinx](http://www.sphinx-doc.org/en/master/) extension
for embedding [Grasple](https://app.grasple.com/) exercises as an `iframe`. It is a fork of
[sphinx-exercise](https://github.com/executablebooks/sphinx-exercise) and a continuation of
[sphinx-grasple](https://github.com/dbalague/sphinx-grasple/).

**Features**:

The **grasple** directive is:

1. automatically numbered
2. supports options such as `url`, `label`, `description`, `dropdown`, `class`, `iframeclass`, `iframe_width`, `iframe_height`, `nonumber`, and `hidden`
3. can be referenced through `ref` and `numref` roles
4. shown fullscreen on request, and as a QR code when printing

(getting-started)=
## Getting Started

To get started with `teachbooks-sphinx-grasple`, first install it through `pip`:

```bash
pip install teachbooks-sphinx-grasple
```

### Jupyter-Book v1 / TeachBook Project

Add `teachbooks_sphinx_grasple` to your [extra_extensions](https://jupyterbook.org/v1/advanced/sphinx.html#custom-sphinx-extensions) config in `_config.yml` (underscores, not dashes):

```yaml
sphinx:
  extra_extensions:
    - teachbooks_sphinx_grasple
```

you may then use `jb build <project>` and the extension will be used by your `Jupyter Book` project.

### Sphinx Project

Add `teachbooks_sphinx_grasple` to your sphinx `extensions` in the `conf.py`

```python
...
extensions = ["teachbooks_sphinx_grasple"]
...
```

you may then build using `make html` and the extension will be used by your `Sphinx` project.
