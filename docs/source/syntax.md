# Syntax Guide

```{note}
This documentation uses the [Markedly Structured Text (MyST)](https://myst-parser.readthedocs.io/en/latest/index.html) syntax.
```

```{warning}
This extension currently works best when paired with the [sphinx_book_theme](https://github.com/executablebooks/sphinx-book-theme).
```

## Grasple Directive

A Grasple exercise is included with the `grasple` directive. The exercise is embedded as an `iframe`, is enumerated by default and can take an optional subtitle as argument. The following options are supported:

* `url` : text (**required**)

    The Grasple embed URL of the exercise. If the URL contains a `language` query parameter it is replaced. If the `language` of your Sphinx project is `en` or `nl`, the matching `language` parameter is added to the `iframe` URL. If the option is missing, a warning is shown and the exercise is skipped.
* `label` : text

    A unique identifier for your exercise that you can use to reference it with `{ref}` and `{numref}`. Cannot contain spaces or special characters. If omitted, a label of the form `<docname>-grasple-exercise-<number>` is generated.
* `description` : text

    Text shown next to the exercise. It is parsed as markup, so it can contain math.
* `class` : text

    Value of the exercise's class attribute which can be used to add custom CSS or JavaScript.
* `iframeclass` : text

    Class(es) added to the `iframe` element, for example `dark-light`.
* `iframe_width` : text

    Width of the exercise, including a unit. Default: `100%`.
* `iframe_height` : text

    Height of the exercise, including a unit. Default: `400px`.
* `dropdown` : flag (empty)

    Wraps the exercise in a collapsible `details` element.
* `nonumber` : flag (empty)

    Turns off exercise auto numbering.
* `hidden` : flag (empty)

    Removes the directive from the final output. The exercise is still registered (see [](developer-design.md)).
* `qr` : flag (empty)

    Accepted for backwards compatibility. A QR code linking to the exercise is always generated; it is hidden on screen and shown when printing.

**Example**

````md
```{grasple}
:url: https://embed.grasple.com/exercises/f6c1bb4b-e63e-492e-910a-5a8c433de281?id=75093
:label: my-grasple-exercise
:description: Cross product in $\R^4$?
:dropdown:
:iframe_height: 600px
```
````

### Fullscreen

Every exercise has a button in its title bar to show it fullscreen. An exercise can also be opened fullscreen from a link by adding the `grasple-fullscreen` query parameter and the label of the exercise as anchor, for example `page.html?grasple-fullscreen=true#my-grasple-exercise`.

### Referencing Exercises

You can refer to an exercise using the `{ref}` role like ```{ref}`my-grasple-exercise` ```, which displays the title of the exercise. Enumerated exercises can also be referenced through the `numref` role like ```{numref}`my-grasple-exercise` ```, which displays the number of the exercise. Both roles produce the same result for enumerated exercises.

`numref` also supports the placeholders `{number}` and `{name}` for more customized titles, e.g. ```{numref}`My custom {number} title <my-grasple-exercise>` ```.

## Print output

When the HTML page is printed (for example to PDF), the `iframe` is not shown. Instead, the QR code of the exercise is displayed next to the description, which leads to the source link of the `iframe`. The `iframe` and QR code are raw HTML, so they are not included in LaTeX builds.

## Custom CSS or JavaScript

Custom CSS rules can be added with the `class` option. In Jupyter Book v1 or TeachBooks projects, add any files ending in `.css` or `.js` under a `_static` folder, they are copied into the built book. In Sphinx, specify the path of your `_static` folder and the files in `conf.py`:

```python
# conf.py

html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_js_files = ["custom.js"]
```
