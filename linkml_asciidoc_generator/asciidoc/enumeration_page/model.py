from dataclasses import dataclass
from linkml_asciidoc_generator.asciidoc import (
    Page,
    PrefixesMap,
    Element,
    CURIE,
    URI,
    CIMStandard,
    SkosMapping,
    UsedByMap,
)
from linkml_asciidoc_generator.linkml.model import LinkMLElementName


@dataclass
class EnumerationValue(Element):
    pass


@dataclass
class Enumeration(Element):
    values: list[EnumerationValue]


@dataclass
class EnumerationPage(Page):
    enumeration: Enumeration
