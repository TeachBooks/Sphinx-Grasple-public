import json
import posixpath
from html import escape

import sphinx.addnodes as sphinx_nodes
from sphinx.locale import get_translation
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util import logging
from docutils import nodes as docutil_nodes

from .utils import get_node_number
from .nodes import (
    grasple_exercise_node,
    grasple_exercise_enumerable_node,
    grasple_exercise_title,
    grasple_exercise_subtitle,
    is_exercise_node,
    random_grasple_exercise_placeholder,
)

logger = logging.getLogger(__name__)

MESSAGE_CATALOG_NAME = "grasple"
translate = get_translation(MESSAGE_CATALOG_NAME)


class ResolveRandomGraspleExercises(SphinxPostTransform):
    """
    Fills the random-grasple-exercise admonitions: a list of the sections (with
    checkboxes) and the (non-hidden) Grasple exercises within these sections.
    The exercise that is shown is chosen in the browser, see grasple-exercise.js.

    This runs before the references are resolved (priority 10), as the links
    to the sections are created here.
    """

    default_priority = 5

    def remove_admonition(self, placeholder):
        admonition = placeholder.parent
        while admonition is not None and not isinstance(admonition, grasple_exercise_node):
            admonition = admonition.parent
        if admonition is not None:
            admonition.parent.remove(admonition)

    def resolve_docname(self, label):
        """The document that a label refers to, like the doc role (relative or absolute)"""

        # Relative to the current document, or absolute with a leading "/"
        docname = posixpath.normpath(
            posixpath.join("/" + self.env.docname, "..", label.strip())
        )[1:]
        return docname if docname in self.env.found_docs else None

    def resolve_targets(self, placeholder, entries):
        """
        Resolve the labels to the sections they refer to, together with the
        exercises within these sections: a list of
        (label, name, docname, labelid, title, exercises)

        If a label does not exist, it is tried as a document (as in the doc
        role), which gives all exercises in that document (labelid is None).
        """

        std = self.env.get_domain("std")
        targets = []
        for label in placeholder["labels"]:
            name = docutil_nodes.fully_normalize_name(label)
            if name in std.labels:
                docname, labelid, title = std.labels[name]
            elif name in std.anonlabels:
                docname, labelid = std.anonlabels[name]
                title = None
            else:
                docname = self.resolve_docname(label)
                if docname is None:
                    logger.warning(
                        f"undefined label or document: {label!r}", location=placeholder
                    )
                    continue
                labelid = None
                name = "/" + docname
                title = self.env.titles[docname].astext() if docname in self.env.titles else None
            exercises = [
                entry
                for entry in entries
                if entry["docname"] == docname
                and (labelid is None or labelid in entry.get("section_ids", ()))
            ]
            if not exercises:
                logger.warning(
                    f"{label!r} does not refer to a (sub)section or document with (non-hidden) Grasple exercises",
                    location=placeholder,
                )
                continue
            targets.append((label, name, docname, labelid, title or label, exercises))
        return targets

    def is_numbered(self, docname, labelid):
        """Whether a numref to the section gets a number (as in StandardDomain)"""

        secnumbers = self.env.toc_secnumbers.get(docname)
        target = self.env.get_doctree(docname).ids.get(labelid)
        if secnumbers is None or target is None:
            return False
        anchor = "#" + target["ids"][0]
        number = secnumbers[anchor] if anchor in secnumbers else secnumbers.get("")
        return bool(number)

    def build_reference(self, name, docname, labelid, title):
        """
        A numref to the section, or a ref (section title) if it is not numbered,
        or a doc (document title) for a document
        """

        if labelid is None:
            return sphinx_nodes.pending_xref(
                "",
                docutil_nodes.inline(title, title, classes=["xref", "std", "std-doc"]),
                refdomain="std",
                reftype="doc",
                reftarget=name,
                refdoc=self.env.docname,
                refexplicit=True,
                refwarn=True,
            )
        if self.is_numbered(docname, labelid):
            text = "{number} {name}"
            return sphinx_nodes.pending_xref(
                "",
                docutil_nodes.literal(text, text, classes=["xref", "std", "std-numref"]),
                refdomain="std",
                reftype="numref",
                reftarget=name,
                refdoc=self.env.docname,
                refexplicit=True,
                refwarn=True,
            )
        return sphinx_nodes.pending_xref(
            "",
            docutil_nodes.inline(title, title, classes=["xref", "std", "std-ref"]),
            refdomain="std",
            reftype="ref",
            reftarget=name,
            refdoc=self.env.docname,
            refexplicit=True,
            refwarn=True,
        )

    def build_nodes(self, targets):
        # Everything that styles the original exercise is passed on, so the
        # random exercise looks the same
        selected = {}
        for index, target in enumerate(targets):
            for entry in target[-1]:
                selected.setdefault(entry["label"], (entry, []))[1].append(index)
        exercises = [
            {
                "url": entry["url"],
                "iframeclass": entry.get("iframeclass", ""),
                "class": [c for c in entry.get("class", []) if c != "fullscreenable"],
                "width": entry.get("iframe_width", "100%"),
                "height": entry.get("iframe_height", "400px"),
                "dropdown": entry.get("dropdown", False),
                "sections": sections,
            }
            for entry, sections in sorted(
                selected.values(),
                key=lambda item: (item[0]["docname"], item[0]["node"]["serial_number"]),
            )
        ]

        intro = docutil_nodes.paragraph(
            "",
            translate(
                "The Grasple exercise below is selected randomly from the sections shown below. If you do not want exercises from certain sections, uncheck those sections."
            ),
            classes=["grasple-random-intro"],
        )

        sections = docutil_nodes.bullet_list(classes=["grasple-random-sections"])
        for index, (_, name, docname, labelid, title, _) in enumerate(targets):
            checkbox = docutil_nodes.raw(
                "",
                f'<input type="checkbox" class="grasple-random-section" data-index="{index}" checked> ',
                format="html",
            )
            reference = self.build_reference(name, docname, labelid, title)
            sections += docutil_nodes.list_item("", docutil_nodes.paragraph("", "", checkbox, reference))

        button_text = escape(translate("New random exercise"))
        summary_text = escape(translate("Click to show/hide"))
        first = exercises[0]
        first_style = escape(
            f"--grasple-width: {first['width']}; --grasple-height: {first['height']};"
        )
        html = (
            f'<div class="grasple-random" data-grasple-exercises="{escape(json.dumps(exercises))}">'
            f'<details class="dropdown" open hidden><summary>&nbsp;{summary_text}</summary>'
            f'<div class="grasplecontainer" style="{first_style}"></div></details>'
            f'<noscript><div class="grasplecontainer" style="{first_style}"><iframe loading="lazy" src="{escape(first["url"])}" class="grasple {escape(first["iframeclass"])}"></iframe></div></noscript>'
            f'<button type="button" class="grasple-random-btn" title="{button_text}" hidden>'
            f'<i class="fas fa-shuffle"></i>&nbsp;{button_text}</button>'
            '</div>'
        )
        return [intro, sections, docutil_nodes.raw("", html, format="html")]

    def run(self):
        registry = getattr(self.env, "sphinx_grasple_exercise_registry", {})
        findall = getattr(self.document, "findall", None) or self.document.traverse
        entries = [
            entry
            for entry in registry.values()
            if entry.get("url") and not entry.get("hidden")
        ]

        for placeholder in list(findall(random_grasple_exercise_placeholder)):
            targets = self.resolve_targets(placeholder, entries)
            if not targets:
                logger.warning(
                    "No labels of (sub)sections with (non-hidden) Grasple exercises found in random-grasple-exercise",
                    location=placeholder,
                )
                self.remove_admonition(placeholder)
                continue

            # The iframe and the QR code are HTML only
            if self.app.builder.format != "html":
                self.remove_admonition(placeholder)
                continue

            placeholder.replace_self(self.build_nodes(targets))


class UpdateReferencesToGraspleEnumerated(SphinxPostTransform):
    """
        Updates all :ref: to :numref: if used when referencing
        an enumerated exercise node.
    ]"""

    default_priority = 5

    def run(self):

        if not hasattr(self.env, "sphinx_grasple_exercise_registry"):
            return

        for node in self.document.traverse(sphinx_nodes.pending_xref):
            if node.get("reftype") != "numref":
                target_label = node.get("reftarget")
                if target_label in self.env.sphinx_grasple_exercise_registry:
                    target = self.env.sphinx_grasple_exercise_registry[target_label]
                    target_node = target.get("node")
                    if isinstance(target_node, grasple_exercise_enumerable_node):
                        # Don't Modify Custom Text
                        if node.get("refexplicit"):
                            continue
                        node["reftype"] = "numref"
                        # Get Metadata from Inline
                        inline = node.children[0]
                        classes = inline["classes"]
                        classes.remove("std-ref")
                        classes.append("std-numref")
                        # Construct a Literal Node
                        literal = docutil_nodes.literal()
                        literal["classes"] = classes
                        literal.children += inline.children
                        node.children[0] = literal


class ResolveTitlesInGraspleExercises(SphinxPostTransform):
    """
    Resolve Titles for Exercise Nodes and Enumerated Exercise Nodes
    for:
        1. Numbering
        2. Formatting Title and Subtitles into docutils.title node
    """

    default_priority = 20

    def resolve_title(self, node):
        title = node.children[0]
        if isinstance(title, grasple_exercise_title):
            updated_title = docutil_nodes.title()
            if isinstance(node, grasple_exercise_enumerable_node):
                # Numfig (HTML) will use "Exercise %s" so we just need the subtitle
                if self.app.builder.format == "latex":
                    # Resolve Title
                    node_number = get_node_number(self.app, node, "grasple-exercise")
                    title_text = self.app.config.numfig_format["grasple-exercise"] % node_number
                    updated_title += docutil_nodes.Text(title_text)
                updated_title["title"] = self.app.config.numfig_format["grasple-exercise"]
            else:
                # Use default text "Exercise"
                updated_title += title.children[0]
            # Parse Custom Titles
            if len(title.children) > 1:
                subtitle = title.children[1]
                if isinstance(subtitle, grasple_exercise_subtitle):
                    updated_title += docutil_nodes.Text(" (")
                    for child in subtitle.children:
                        updated_title += child
                    updated_title += docutil_nodes.Text(")")
            updated_title.parent = title.parent
            node.children[0] = updated_title
        node.resolved_title = True
        return node

    def run(self):

        if not hasattr(self.env, "sphinx_grasple_exercise_registry"):
            return

        for node in self.document.traverse(is_exercise_node):
            node = self.resolve_title(node)
