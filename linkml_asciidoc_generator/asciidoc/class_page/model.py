from dataclasses import dataclass
from linkml_asciidoc_generator.asciidoc import (
    Resource,
    Jinja2TemplateFile,
    Element,
    CURIE,
    URI,
    Page,
    PrefixesMap,
    SkosMapping,
    CIMStandard,
    UsedByMap,
)
from linkml_asciidoc_generator.linkml.model import (
    LinkMLClassName,
    LinkMLPrimitive,
    LinkMLElementName,
)

type PositiveInt = int


@dataclass(kw_only=True)
class Slot(Element):
    pass


@dataclass(kw_only=True)
class Relation(Slot):
    destination_class: "Class"
    inherited_from: LinkMLClassName | None = None
    min_cardinality: int = 0
    max_cardinality: PositiveInt | None = None


@dataclass(kw_only=True)
class Attribute(Slot):
    data_type: LinkMLPrimitive | LinkMLClassName
    inherited_from: LinkMLClassName | None = None
    min_cardinality: int = 0
    max_cardinality: PositiveInt | None = None


@dataclass(kw_only=True)
class Class(Element):
    descendants: list[LinkMLClassName]
    ancestors: list[LinkMLClassName]
    relations: list[Relation]
    attributes: list[Attribute]
    is_abstract: bool = False
    is_mixin: bool = False
    is_cim_data_type: bool = False
    is_root: bool = False


@dataclass(kw_only=True)
class D2Diagram(Resource):
    template: Jinja2TemplateFile


@dataclass(kw_only=True)
class RelationsDiagram(D2Diagram):
    class_: Class


@dataclass(kw_only=True)
class ClassPage(Page):
    class_: Class
    relations_diagram: RelationsDiagram | None = None
