# -*- coding: utf-8 -*-
"""
sphinx_grasple
~~~~~~~~~~~~~~~
This package is an extension for sphinx to support Grasple exercises embedded in
an iframe.
This project is a fork of the sphinx-exercise package by the Executable Books team, 
see AUTHORS in the original project (Copyright 2020-2021 by Executable Books).
:copyright: Dani Balagué Guardia
:license: MIT, see LICENSE for details.
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Set, Union, cast
from sphinx.config import Config
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment
from sphinx.domains.std import StandardDomain
from docutils.nodes import Node
from docutils import nodes as docutil_nodes
from sphinx.util import logging
from sphinx.util.fileutil import copy_asset
from sphinx.locale import get_translation

from .directive import (
    GraspleExerciseDirective,
    RandomGraspleExerciseDirective,
)

from .nodes import (
    grasple_exercise_node,
    grasple_exercise_enumerable_node,
    visit_grasple_exercise_node,
    depart_grasple_exercise_node,
    visit_grasple_exercise_enumerable_node,
    depart_grasple_exercise_enumerable_node,
    is_extension_node,
    grasple_exercise_title,
    grasple_exercise_subtitle,
    random_grasple_exercise_placeholder,
    grasple_exercise_latex_number_reference,
    visit_grasple_exercise_latex_number_reference,
    depart_grasple_exercise_latex_number_reference,
)

from .post_transforms import (
    ResolveTitlesInGraspleExercises,
    ResolveRandomGraspleExercises,
    UpdateReferencesToGraspleEnumerated,
)

logger = logging.getLogger(__name__)

MESSAGE_CATALOG_NAME = "grasple"
translate = get_translation(MESSAGE_CATALOG_NAME)

# Callback Functions


def purge_grasple_exercises(app: Sphinx, env: BuildEnvironment, docname: str) -> None:
    """Purge sphinx_grasple_exercise registry"""

    if not hasattr(env, "sphinx_grasple_exercise_registry"):
        return

    # Purge env.sphinx_grasple_exercise_registry if matching docname
    remove_labels = [
        label
        for (label, node) in env.sphinx_grasple_exercise_registry.items()
        if node["docname"] == docname
    ]
    if remove_labels:
        for label in remove_labels:
            del env.sphinx_grasple_exercise_registry[label]


def merge_exercises(
    app: Sphinx, env: BuildEnvironment, docnames: Set[str], other: BuildEnvironment
) -> None:
    """Merge sphinx_grasple_exercise_registry"""

    if not hasattr(env, "sphinx_grasple_exercise_registry"):
        env.sphinx_grasple_exercise_registry = {}

    # Merge env stored data
    if hasattr(other, "sphinx_grasple_exercise_registry"):
        env.sphinx_grasple_exercise_registry = {
            **env.sphinx_grasple_exercise_registry,
            **other.sphinx_grasple_exercise_registry,
        }

    if hasattr(other, "sphinx_grasple_random_docs"):
        if not hasattr(env, "sphinx_grasple_random_docs"):
            env.sphinx_grasple_random_docs = set()
        env.sphinx_grasple_random_docs |= other.sphinx_grasple_random_docs


def purge_random_docs(app: Sphinx, env: BuildEnvironment, docname: str) -> None:
    """Forget that a document contains a random-grasple-exercise directive"""

    if hasattr(env, "sphinx_grasple_random_docs"):
        env.sphinx_grasple_random_docs.discard(docname)


def outdated_random_docs(
    app: Sphinx,
    env: BuildEnvironment,
    added: Set[str],
    changed: Set[str],
    removed: Set[str],
) -> List[str]:
    """
    The exercises of a random-grasple-exercise directive are collected from
    other documents, so re-read the documents with such a directive whenever
    any document is added, changed or removed.
    """

    if not (added or changed or removed):
        return []
    return sorted(getattr(env, "sphinx_grasple_random_docs", set()))


def init_numfig(app: Sphinx, config: Config) -> None:
    """Initialize numfig"""

    config["numfig"] = True
    numfig_format = {"grasple-exercise": f"{translate('Grasple exercise')} %s"}
    # Merge with current sphinx settings
    numfig_format.update(config.numfig_format)
    config.numfig_format = numfig_format


def copy_asset_files(app: Sphinx, exc: Union[bool, Exception]):
    """Copies required assets for formatting in HTML"""

    static_path = (
        Path(__file__).parent.joinpath("assets", "html", "grasple-exercise.css").absolute()
    )
    asset_files = [str(static_path)]

    if exc is None:
        for path in asset_files:
            copy_asset(path, str(Path(app.outdir).joinpath("_static").absolute()))

    static_path = (
        Path(__file__).parent.joinpath("assets", "html", "grasple-exercise.js").absolute()
    )
    asset_files = [str(static_path)]

    if exc is None:
        for path in asset_files:
            copy_asset(path, str(Path(app.outdir).joinpath("_static").absolute()))


def doctree_read(app: Sphinx, document: Node) -> None:
    """
    Read the doctree and apply updates to sphinx-grasple nodes
    """

    domain = cast(StandardDomain, app.env.get_domain("std"))
    registry = getattr(app.env, "sphinx_grasple_exercise_registry", {})

    # Traverse sphinx-exercise nodes
    for node in document.traverse():
        if is_extension_node(node):
            name = node.get("names", [])[0]
            label = document.nameids[name]
            docname = app.env.docname
            section_name = node.attributes.get("title")
            domain.anonlabels[name] = docname, label
            domain.labels[name] = docname, label, section_name

            # Ids of the sections containing the exercise, used to find the
            # exercises within a labelled section
            entry = registry.get(node.get("label"))
            if entry is not None:
                ids = []
                parent = node.parent
                while parent is not None:
                    if isinstance(parent, docutil_nodes.section):
                        ids.extend(parent.get("ids", []))
                    parent = parent.parent
                entry["section_ids"] = ids


def setup(app: Sphinx) -> Dict[str, Any]:

    app.connect("config-inited", init_numfig)  # event order - 1
    app.connect("env-purge-doc", purge_grasple_exercises)  # event order - 5 per file
    app.connect("env-purge-doc", purge_random_docs)
    app.connect("env-get-outdated", outdated_random_docs)  # event order - 4
    app.connect("doctree-read", doctree_read)  # event order - 8
    app.connect("env-merge-info", merge_exercises)  # event order - 9
    app.connect("build-finished", copy_asset_files)  # event order - 16

    app.add_node(
        grasple_exercise_node,
        singlehtml=(visit_grasple_exercise_node, depart_grasple_exercise_node),
        html=(visit_grasple_exercise_node, depart_grasple_exercise_node),
        latex=(visit_grasple_exercise_node, depart_grasple_exercise_node),
    )

    app.add_enumerable_node(
        grasple_exercise_enumerable_node,
        "grasple-exercise",
        None,
        singlehtml=(visit_grasple_exercise_enumerable_node, depart_grasple_exercise_enumerable_node),
        html=(visit_grasple_exercise_enumerable_node, depart_grasple_exercise_enumerable_node),
        latex=(visit_grasple_exercise_enumerable_node, depart_grasple_exercise_enumerable_node),
    )

    # Internal Title Nodes that don't need visit_ and depart_ methods
    # as they are resolved in post_transforms to docutil and sphinx nodes
    app.add_node(grasple_exercise_title)
    app.add_node(grasple_exercise_subtitle)
    app.add_node(random_grasple_exercise_placeholder)

    app.add_node(
        grasple_exercise_latex_number_reference,
        latex=(
            visit_grasple_exercise_latex_number_reference,
            depart_grasple_exercise_latex_number_reference,
        ),
    )

    app.add_directive("grasple", GraspleExerciseDirective)
    app.add_directive("random-grasple-exercise", RandomGraspleExerciseDirective)

    app.add_post_transform(UpdateReferencesToGraspleEnumerated)
    app.add_post_transform(ResolveRandomGraspleExercises)
    app.add_post_transform(ResolveTitlesInGraspleExercises)

    app.add_css_file("grasple-exercise.css")
    app.add_js_file("grasple-exercise.js")

    # add translations
    package_dir = os.path.abspath(os.path.dirname(__file__))
    locale_dir = os.path.join(package_dir, "translations", "locales")
    app.add_message_catalog(MESSAGE_CATALOG_NAME, locale_dir)

    return {
        "version": "builtin",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
