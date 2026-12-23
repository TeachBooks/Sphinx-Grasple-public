# Changelog

## Version 1.4.0

### Improved 👌

- All options of the `grasple` directive are stored in `env.sphinx_grasple_exercise_registry`.
- New `random-grasple-exercise` directive that shows a random (non-hidden) Grasple exercise out of the (sub)sections referred to by the listed labels, with checkboxes to select the sections and a button to pick another one.
- `:iframe_width:` and `:iframe_height:` now set the size of the embedded exercise.

### Fixes 🐛

- Fix merging of the exercise registry in parallel builds.
- Fix the `iframe` URL when the `:url:` already contains a `language` parameter, and a `:url:` without query.
- Warn and skip the exercise when the `:url:` option is missing.
- The QR code now encodes the same URL as the `iframe`.

### Removed

- Unused gated-directive transforms inherited from `sphinx-exercise`.

## Earlier versions

This package is a fork of [sphinx-exercise](https://github.com/executablebooks/sphinx-exercise).
See its [changelog](https://github.com/executablebooks/sphinx-exercise/blob/master/CHANGELOG.md)
for the history of the original code.

No changelog has been recorded for previous versions of this package.
