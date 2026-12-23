"""
sphinx_grasple.directive
~~~~~~~~~~~~~~~~~~~~~~~~~

A custom Sphinx Directive for Grasple Exercises
This file is modified from the original sphinx_exercise
(Copyright 2020 by the QuantEcon team, see AUTHORS in 
the original project)
:copyright: Dani Balagué Guardia
:licences: see LICENSE for details
:modifications: changed the directive to add an iframe
                and a description of the exercise
"""

from typing import List
from html import escape
from urllib.parse import urlsplit, urlunsplit
from docutils.nodes import Node

from sphinx.util.docutils import SphinxDirective
from docutils.parsers.rst import directives
from .nodes import (
    grasple_exercise_node,
    grasple_exercise_enumerable_node,
    grasple_exercise_title,
    grasple_exercise_subtitle,
    random_grasple_exercise_placeholder,
)
from docutils import nodes
from sphinx.util import logging
from sphinx.locale import get_translation


import pyqrcode
from docutils.statemachine import StringList

logger = logging.getLogger(__name__)

MESSAGE_CATALOG_NAME = "grasple"
translate = get_translation(MESSAGE_CATALOG_NAME)

class SphinxGraspleExerciseBaseDirective(SphinxDirective):
    def duplicate_labels(self, label):
        """Check for duplicate labels"""

        if not label == "" and label in self.env.sphinx_grasple_exercise_registry.keys():
            docpath = self.env.doc2path(self.env.docname)
            path = docpath[: docpath.rfind(".")]
            other_path = self.env.doc2path(
                self.env.sphinx_grasple_exercise_registry[label]["docname"]
            )
            msg = f"duplicate label: {label}; other instance in {other_path}"
            logger.warning(msg, location=path, color="red")
            return True

        return False


class GraspleExerciseDirective(SphinxGraspleExerciseBaseDirective):
    """
    An exercise directive

    .. exercise:: <subtitle> (optional)
       :label:
       :class:
       :nonumber:
       :hidden:
       :url:

    Arguments
    ---------
    subtitle : str (optional)
            Specify a custom subtitle to add to the exercise output

    Parameters:
    -----------
    label : str,
            A unique identifier for your exercise that you can use to reference
            it with {ref} and {numref}
    class : str,
            Value of the exercise’s class attribute which can be used to add custom CSS
    nonumber :  boolean (flag),
                Turns off exercise auto numbering.
    hidden  :   boolean (flag),
                Removes the directive from the final output.
    url : str,
            Grasple exercise URL
    """

    name = "grasple-exercise"
    has_content = False
    required_arguments = 0
    optional_arguments = 1
    final_argument_whitespace = True
    option_spec = {
        "label": directives.unchanged_required,
        "class": directives.class_option,
        "nonumber": directives.flag,
        "hidden": directives.flag,
        "url" : directives.unchanged,
        "description" : directives.unchanged,
        "iframe_width": directives.unchanged,
        "iframe_height": directives.unchanged,
        "dropdown" : directives.flag,
        "qr": directives.flag,
        "iframeclass": directives.unchanged,
    }

    def run(self) -> List[Node]:

        # Parse options
        description = self.options.get('description', None)
        url = self.options.get('url')
        if not url:
            logger.warning(
                "The grasple directive requires a :url: option",
                location=(self.env.docname, self.lineno),
            )
            return []
        iframe_width = self.options.get('iframe_width', '100%')
        iframe_height = self.options.get('iframe_height', '400px')
        dropdown = 'dropdown' in self.options
        classes = self.options.get('class', '')
        if classes == '':
            self.options['class'] = ['fullscreenable']
        else:
            self.options['class'].append('fullscreenable')

        iframe_class = self.options.get("iframeclass")  # expect a list/string of classes

        if iframe_class is None:
            iframe_class = ""
        elif isinstance(iframe_class, list):
            iframe_class = " ".join(iframe_class)
        else:
            iframe_class = str(iframe_class)

        self.defaults = {"title_text": f"{translate('Grasple exercise')}"}
        self.serial_number = self.env.new_serialno()

        # Initialise Registry (if needed)
        if not hasattr(self.env, "sphinx_grasple_exercise_registry"):
            self.env.sphinx_grasple_exercise_registry = {}

        # Construct Title
        title = grasple_exercise_title()
        title += nodes.Text(self.defaults["title_text"])

        # Select Node Type and Initialise
        if "nonumber" in self.options:
            node = grasple_exercise_node()
        else:
            node = grasple_exercise_enumerable_node()

        # Parse custom subtitle option
        if self.arguments != []:
            subtitle = grasple_exercise_subtitle()
            subtitle_text = f"{self.arguments[0]}"
            subtitle_nodes, _ = self.state.inline_text(subtitle_text, self.lineno)
            for subtitle_node in subtitle_nodes:
                subtitle += subtitle_node
            title += subtitle

        # State Parsing
        section = nodes.section(ids=["admonition-content"])
        side_by_side = nodes.container(classes=["side-by-side"])

        # Replace any language query parameter in the url by one based on the document language
        url_parts = urlsplit(url)
        query = [
            param
            for param in url_parts.query.split("&")
            if param and not param.startswith("language=")
        ]
        lang = self.env.config.language
        if lang in ['en', 'nl']:
            query.append(f"language={lang}")
        url = urlunsplit(url_parts._replace(query="&".join(query)))

        # Generate QR Code
        qr_code = pyqrcode.QRCode(url)
        img = qr_code.png_as_base64_str(2)
        qr_code_html = f'<img src="data:image/png;base64,{img}" alt="{escape(url)}" />'
        qr_code_node = nodes.raw('',qr_code_html,format='html')
        side_by_side += qr_code_node
        
        # Add the description
        description_container = nodes.container(classes=['description-container'])
        description_paragraph = nodes.paragraph()
        if not description:
            description_paragraph += nodes.Text("")
        else: 
            self.state.nested_parse(StringList([description]), self.content_offset, description_paragraph)
        description_container += description_paragraph
        side_by_side += description_container
        section += side_by_side

        # Create the iframe HTML code
        iframe_html = (
            f'<div class="grasplecontainer" style="--grasple-width: {escape(iframe_width)}; '
            f'--grasple-height: {escape(iframe_height)};">'
            f'<iframe loading="lazy" src="{escape(url)}" class="grasple {escape(iframe_class)}"></iframe></div>'
        )
        iframe_node = nodes.raw('', iframe_html, format='html')

        if dropdown:
            # Wrap the iframe in a dropdown container if the dropdown option is specified
            dropdown_content = nodes.container(classes=['dropdown-content'])
            dropdown_content += iframe_node

            # Wrap the dropdown content in a container with CSS classes for styling
            container_node = nodes.container(classes=['dropdown-container'])
            container_node += dropdown_content

            # Create the details element with the summary and container
            details_html = f"<details class=\"dropdown\"><summary>&nbsp;{translate('Click to show/hide')}</summary>{container_node.astext()}</details>"
            details_node = nodes.raw('', details_html, format='html')

            # Add the details element to the exercise node
            section += details_node
        else:
            # Add the iframe directly to the exercise node
            section += iframe_node

        # Construct a label
        label = self.options.get("label", "")
        if label:
            # TODO: Check how :noindex: is used here
            self.options["noindex"] = False
        else:
            self.options["noindex"] = True
            label = f"{self.env.docname}-grasple-exercise-{self.serial_number}"

        # Check for Duplicate Labels
        # TODO: Should we just issue a warning rather than skip content?
        if self.duplicate_labels(label):
            return []

        # Collect Classes
        classes = [f"{self.name}"]
        if self.options.get("class"):
            classes.extend(self.options.get("class"))

        self.options["name"] = label

        # Construct Node
        node += title
        node += section
        node["classes"].extend(classes)
        node["ids"].append(label)
        node["label"] = label
        node["docname"] = self.env.docname
        node["title"] = self.defaults["title_text"]
        node["type"] = self.name
        node["hidden"] = True if "hidden" in self.options else False
        node["serial_number"] = self.serial_number
        node.document = self.state.document

        self.add_name(node)
        self.env.sphinx_grasple_exercise_registry[label] = {
            "type": self.name,
            "docname": self.env.docname,
            "node": node,
            "url": url,
            "label": label,
            "subtitle": self.arguments[0] if self.arguments else None,
            "description": description,
            "iframe_width": iframe_width,
            "iframe_height": iframe_height,
            "iframeclass": iframe_class,
            "dropdown": dropdown,
            "qr": "qr" in self.options,
            "nonumber": "nonumber" in self.options,
            "hidden": "hidden" in self.options,
            "class": self.options.get("class", []),
        }

        # TODO: Could tag this as Hidden to prevent the cell showing
        # rather than removing content
        # https://github.com/executablebooks/sphinx-jupyterbook-latex/blob/8401a27417d8c2dadf0365635bd79d89fdb86550/sphinx_jupyterbook_latex/transforms.py#L108
        if node.get("hidden", bool):
            return []

        return [node]


class RandomGraspleExerciseDirective(SphinxDirective):
    """
    An admonition showing a random Grasple exercise out of the exercises
    in the (sub)sections that are referred to by the listed labels.
    Hidden exercises are skipped.

    .. random-grasple-exercise::

       <label>
       <label>

    Content
    -------
    One label per line: the label of a (sub)section or chapter, as used in
    the numref role. If a label does not exist, it is tried as a document
    (as in the doc role). The exercises within these are the candidates.
    """

    name = "random-grasple-exercise"
    has_content = True
    required_arguments = 0
    optional_arguments = 0
    option_spec = {}

    def run(self) -> List[Node]:
        labels = []
        for line in self.content:
            label = line.strip()
            if label and label not in labels:
                labels.append(label)
        if not labels:
            logger.warning(
                "The random-grasple-exercise directive requires at least one label",
                location=(self.env.docname, self.lineno),
            )
            return []

        # Initialise Registry (if needed)
        if not hasattr(self.env, "sphinx_grasple_exercise_registry"):
            self.env.sphinx_grasple_exercise_registry = {}

        # The labels can only be resolved when all documents are read, so the
        # documents with this directive are re-read when other documents change
        if not hasattr(self.env, "sphinx_grasple_random_docs"):
            self.env.sphinx_grasple_random_docs = set()
        self.env.sphinx_grasple_random_docs.add(self.env.docname)

        serial_number = self.env.new_serialno()
        label = f"{self.env.docname}-random-grasple-exercise-{serial_number}"
        title_text = f"{translate('Grasple exercise')}"

        title = grasple_exercise_title()
        title += nodes.Text(title_text)

        placeholder = random_grasple_exercise_placeholder(labels=labels)
        placeholder.source, placeholder.line = self.state_machine.get_source_and_line(
            self.lineno
        )
        section = nodes.section(ids=["admonition-content"])
        section += placeholder

        node = grasple_exercise_node()
        node += title
        node += section
        node["classes"].extend(
            ["grasple", "grasple-random-exercise", "fullscreenable"]
        )
        node["ids"].append(label)
        node["label"] = label
        node["docname"] = self.env.docname
        node["title"] = title_text
        node["type"] = self.name
        node["hidden"] = False
        node["serial_number"] = serial_number
        node.document = self.state.document

        self.options["name"] = label
        self.add_name(node)

        return [node]
