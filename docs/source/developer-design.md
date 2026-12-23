# Design of the Package

This page documents some design decisions of this `sphinx` extension, which is a fork of
[sphinx-exercise](https://github.com/executablebooks/sphinx-exercise).

The package includes:

1. a `directive`
2. `nodes`
3. `post_transforms`
4. integrations with `sphinx.env`
5. CSS and JavaScript assets (`assets/html`)

## Directive

See [](syntax.md) for further details on the available directive and options.

## Nodes

The nodes support the directive:

1. `grasple_exercise_node` (with `:nonumber:`)
1. `grasple_exercise_enumerable_node`

as well as custom title infrastructure:

1. `grasple_exercise_title`
1. `grasple_exercise_subtitle`

and support for `:numref:` references to enumerated exercise nodes
in the LaTeX context by resolving the node title numbering:

1. `grasple_exercise_latex_number_reference`

The `title` nodes are used internally by the `directive` and are then
replaced in `post_transforms`, negating the need for any custom `translator`
methods. The use of custom nodes allows for simpler detection of objects by this
extension, rather than catering for additional items that may be added by other
sphinx components.

## Post Transforms

The `post_transforms` run in the following order:

1. UpdateReferencesToGraspleEnumerated (priority = 5, before `pending_xref` are resolved)
2. ResolveRandomGraspleExercises (priority = 5, before the references are resolved)
3. ResolveTitlesInGraspleExercises (priority = 20)

`ResolveRandomGraspleExercises` replaces the placeholder node of the `random-grasple-exercise` directive by an
introduction, a list of the sections (checkbox and `numref` link, created here, hence the early priority) and the
list of candidate exercises, taken from the registry (see below). This cannot be done while parsing, as
the registry is only complete after all documents are read. The labels of the directive are resolved with the
`std` domain labels to a document and id. The exercises are those whose `section_ids` (the ids of the sections
containing the exercise, stored in the registry in `doctree-read`) contain that id, so labels that do not refer to
a section are not accepted. Documents with this directive are kept in
`env.sphinx_grasple_random_docs` and are re-read (`env-get-outdated`) when any document is added, changed or removed.
The random choice, among the sections that are selected, is made in the browser (`grasple-exercise.js`).

Any `:ref:` made to an enumerated exercise node is converted into a `numref`
reference prior to `pending_xref` objects being resolved by `sphinx`.

**Design Decision:** It was decided to integrate with the `:ref:` and `:numref:` roles.
The `post_transforms` are required to make adjustments to the `sphinx` abstract
syntax tree (AST) to support `:numref:` and to resolve the titles of the
exercise admonitions. This is required as components of `numref` are resolved
at the `translator` phase for `html` and is activated essentially by default for
LaTeX but leaves the numbering to the `LaTeX` builder such as `pdflatex`.

## Additional Notes

### Package Registry `sphinx.env.sphinx_grasple_exercise_registry`

This package includes a registry of all `grasple` exercises that are parsed,
referenced by their `label`:

```python
self.env.sphinx_grasple_exercise_registry[label] = {
    "type": self.name,
    "docname": self.env.docname,
    "node": node,
    "url": url,
    "label": label,
    "subtitle": subtitle,
    "description": description,
    "iframe_width": iframe_width,
    "iframe_height": iframe_height,
    "iframeclass": iframe_class,
    "dropdown": dropdown,
    "qr": qr,
    "nonumber": nonumber,
    "hidden": hidden,
    "class": classes,
    "section_ids": section_ids,  # added in doctree-read
}
```

It records the `type`, the `docname` where the node is parsed, the `node` object and
the options of the directive. The `url` is the final URL used in the `iframe`, including
the `language` parameter. Hidden exercises are registered as well.

The registry is purged per document (`env-purge-doc`) and merged
for parallel builds (`env-merge-info`).
