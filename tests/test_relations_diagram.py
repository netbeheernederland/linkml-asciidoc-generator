from pathlib import Path

import pytest

from linkml_asciidoc_generator.asciidoc import CIMStandard
from linkml_asciidoc_generator.asciidoc.class_page.model import (
    Class,
    Relation,
    RelationsDiagram,
)
from linkml_asciidoc_generator.asciidoc.class_page.render import (
    _render_relations_diagram,
)

GRID = CIMStandard.IEC61970
TEMPLATES = Path(__file__).parents[1] / "linkml_asciidoc_generator/asciidoc/templates"


def _class(name, standard=None, *, is_cim_data_type=False):
    return Class(
        name=name,
        standard=standard,
        is_cim_data_type=is_cim_data_type,
        ancestors=[],
        descendants=[],
        attributes=[],
        relations=[],
    )


@pytest.mark.parametrize(
    ("source_standard", "target_standard", "show_legend"),
    [(None, None, False), (GRID, None, True), (None, GRID, True)],
)
def test_legend_depends_on_visible_classes(
    source_standard, target_standard, show_legend
):
    source = _class("Source", source_standard)
    target = _class("Target", target_standard)
    hidden = _class("Hidden", GRID, is_cim_data_type=True)
    source.relations = [Relation(name="link", destination_class=[target, hidden])]
    template = "class_page/relations_diagram.adoc.jinja2"
    diagram = RelationsDiagram(name="relations", class_=source, template=Path(template))
    config = {
        "templates": {"dir": TEMPLATES, "class_page_relations_diagram": template},
        "diagrams": {"class_color": {GRID.value: "#eccfcb"}},
    }

    output = _render_relations_diagram(diagram, config)

    assert "Source -> Target: link" in output
    assert "Hidden" not in output
    assert output.count('legend: "" {') == int(show_legend)
