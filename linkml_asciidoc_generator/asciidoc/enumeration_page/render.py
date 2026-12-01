from functools import partial

from linkml_asciidoc_generator.asciidoc import (
    AsciiDocStr,
    Jinja2TemplateStr,
    read_jinja2_template,
    link_uri,
    label_for,
    xref_class,
    xref_slot,
)
from linkml_asciidoc_generator.config import Config
from linkml_asciidoc_generator.asciidoc.enumeration_page.model import (
    EnumerationPage,
)


def render_enumeration_page(
    enumeration_page: EnumerationPage, config: Config
) -> AsciiDocStr:
    template: Jinja2TemplateStr = read_jinja2_template("enumeration_page", config)

    content = template.render(
        enumeration=enumeration_page.enumeration,
        link_uri=partial(link_uri, prefixes=enumeration_page.enumeration.prefixes),
        label_for=label_for,
        xref_class=xref_class,
        xref_slot=xref_slot,
    )

    return content
