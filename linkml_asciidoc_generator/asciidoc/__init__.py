import os.path
from dataclasses import dataclass
from functools import partial
from os import PathLike
from enum import Enum, auto
from typing import NamedTuple

import jinja2
from rdflib import Graph, URIRef, SKOS

from linkml_asciidoc_generator.linkml.model import (
    LinkMLElementName,
    LinkMLPrimitive,
    LinkMLElement,
    LinkMLClass,
    LinkMLClassName,
    LinkMLSlotName,
    LinkMLSchema,
    LinkMLEnumeration,
)

from linkml_asciidoc_generator.asciidoc.standard_mapping import (
    CLASSES_IN_STANDARD,
    ENUMS_IN_STANDARD,
    CIMStandard,
)
from linkml_asciidoc_generator.config import Config

LINKML_META_BASE_URI = "https://w3id.org/linkml/"

type ResourceName = str
type CURIE = str
type CURIEPrefix = str
type URI = str
type Jinja2TemplateFile = PathLike
type Jinja2TemplateStr = str
type AsciiDocStr = str
type RelativeFilePath = str
type AntoraResourceID = str
type ResourceID = RelativeFilePath | AntoraResourceID
type D2DiagramCodeStr = str
type CharEncoding = str
type HexColor = str
type PrefixesMap = dict[CURIEPrefix, URI]
type UsedByMap = dict[LinkMLClassName, list[LinkMLSlotName]]


class LabeledURI(NamedTuple):
    uri: URI
    label: str


class SkosVerb(Enum):
    EXACT_MATCH = LabeledURI(SKOS.exactMatch, "has exact match")
    CLOSE_MATCH = LabeledURI(SKOS.closeMatch, "has close match")
    NARROW_MATCH = LabeledURI(SKOS.narrowMatch, "has narrower match")
    BROAD_MATCH = LabeledURI(SKOS.broadMatch, "has broader match")
    MAPPING_RELATION = LabeledURI(SKOS.mappingRelation, "is related to")


type SkosMapping = dict[SkosVerb, list[CURIE]]


class PageKind(Enum):
    INDEX_PAGE = auto()
    NAVIGATION_PAGE = auto()
    CLASS_PAGE = auto()
    SLOT_PAGE = auto()
    ENUMERATION_PAGE = auto()
    TYPE_PAGE = auto()


NON_RESOLVABLE_BASE_URIS = {
    "https://cim.ucaiug.io/ns#",
    "http://data.netbeheernederland.nl/capaciteitskaart/def#",
    "https://cim.ucaiug.io/ns/nl#",
    "http://modellen.netbeheernederland.nl/nbnl-equipment/",
}  # TODO: This is horrible, especially since it affects _all_ schemas.


CIM_DATA_TYPES = [
    "cim:ActivePower",
    "cim:ActivePowerChangeRate",
    "cim:ActivePowerPerCurrentFlow",
    "cim:ActivePowerPerFrequency",
    "cim:Admittance",
    "cim:AngleDegrees",
    "cim:AngleRadians",
    "cim:ApparentPower",
    "cim:Area",
    "cim:Bearing",
    "cim:Capacitance",
    "cim:CapacitancePerLength",
    "cim:Classification",
    "cim:Conductance",
    "cim:ConductancePerLength",
    "cim:CostPerEnergyUnit",
    "cim:CostPerHeatUnit",
    "cim:CostPerVolume",
    "cim:CostRate",
    "cim:CurrentFlow",
    "cim:Damping",
    "cim:Displacement",
    "cim:Emission",
    "cim:Frequency",
    "cim:HeatRate",
    "cim:Hours",
    "cim:Impedance",
    "cim:Inductance",
    "cim:InductancePerLength",
    "cim:KiloActivePower",
    "cim:Length",
    "cim:MagneticField",
    "cim:Mass",
    "cim:Minutes",
    "cim:Money",
    "cim:ParticulateDensity",
    "cim:PerCent",
    "cim:Pressure",
    "cim:PU",
    "cim:Reactance",
    "cim:ReactancePerLength",
    "cim:ReactivePower",
    "cim:RealEnergy",
    "cim:Resistance",
    "cim:ResistancePerLength",
    "cim:RotationSpeed",
    "cim:Seconds",
    "cim:Speed",
    "cim:Susceptance",
    "cim:SusceptancePerLength",
    "cim:Temperature",
    "cim:Voltage",
    "cim:VoltagePerReactivePower",
    "cim:Volume",
    "cim:VolumeFlowRate",
    "cim:WaterLevel",
]


@dataclass(kw_only=True)
class Resource:
    name: ResourceName


@dataclass(kw_only=True)
class Element:
    name: LinkMLElementName
    prefixes: PrefixesMap = None
    uri: URI | None = None
    description: str | None = None
    standard: CIMStandard | None = None
    used_by: UsedByMap | None = None
    skos_mappings: SkosMapping | None = None
    see_also: list[URI] | None = None


@dataclass(kw_only=True)
class Page(Resource):
    title: str
    template: Jinja2TemplateFile


def is_curie(uri_or_curie: URI | CURIE) -> bool:
    return len(uri_or_curie.split(":")) == 2


def generate_uri(uri_or_curie: URI | CURIE, prefixes: PrefixesMap) -> URI:
    if is_curie(uri_or_curie):
        uri = curie_to_uri(uri_or_curie, prefixes)
    else:
        uri = uri_or_curie

    return uri


def curie_to_uri(curie: CURIE, prefixes: PrefixesMap) -> URI:
    prefix, ncname = curie.split(":")
    base_uri = prefixes[prefix]
    uri = f"{base_uri}{ncname}"

    return uri


def read_jinja2_template(
    template_path: RelativeFilePath, config: Config
) -> Jinja2TemplateStr:
    jinja2_env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(config["templates"]["dir"])
    )
    jinja2_env.filters["xref_class"] = xref_class
    template = jinja2_env.get_template(config["templates"][template_path])

    return template


def get_page_resource_id(name: ResourceName, kind: PageKind) -> ResourceID:
    match kind:
        case PageKind.CLASS_PAGE:
            page_type = "class"
        case PageKind.SLOT_PAGE:
            page_type = "slot"
        case PageKind.ENUMERATION_PAGE:
            page_type = "enumeration"
        case PageKind.TYPE_PAGE:
            page_type = "type"
        case PageKind.INDEX_PAGE:
            page_type = ""
        case PageKind.NAVIGATION_PAGE:
            page_type = ""
        case _:
            page_type = ""

    return os.path.join(page_type, f"{name}.adoc")


# Render functions.


def _xref_resource(name: ResourceName, kind: PageKind) -> AsciiDocStr:
    resource_id = get_page_resource_id(name, kind)

    return f"xref::{resource_id}[`{name}`]"


def uri_to_curie(uri: URI, prefixes: PrefixesMap) -> CURIE:
    prefix = None
    for _prefix, base_uri in prefixes.items():
        if uri.startswith(base_uri):
            prefix = _prefix
            break

    if prefix is None:
        raise ValueError(
            "Please pass in a valid CURIE which has a prefix registered in the schema."
        )

    ncname = uri.split(base_uri)[1]
    curie = f"{prefix}:{ncname}"

    return curie


def link_uri(
    uri: URI,
    prefixes: PrefixesMap,
    label: str | None = None,
    as_curie: bool = True,
) -> AsciiDocStr:
    if not label:
        label = uri
        if as_curie:
            try:
                label = uri_to_curie(uri, prefixes)
            except ValueError:
                pass

    if is_resolvable(uri):
        return f"{uri}[`{label}`]"
    else:
        return f"`{label}`"


def is_resolvable(uri: URI) -> bool:
    # TODO: Better done with actual requests, but better think about performance and impact on servers.

    if uri.startswith("urn:"):
        return False

    for base_uri in NON_RESOLVABLE_BASE_URIS:
        if uri.startswith(base_uri):
            return False
    return True  # CWA: If not specified to not be resolvable, assume it is.


def xref_class(class_name: ResourceName) -> AsciiDocStr:
    return _xref_resource(class_name, PageKind.CLASS_PAGE)


def xref_enum(enum_name: ResourceName) -> AsciiDocStr:
    return _xref_resource(enum_name, PageKind.ENUMERATION_PAGE)


def xref_slot(
    slot_name: ResourceName,
    owner_class: ResourceName | None = None,
) -> AsciiDocStr:
    if owner_class is not None:  # Slot section on class page.
        return f"xref::class/{owner_class}.adoc#{slot_name}[`{slot_name}`]"
    else:  # Slot page.
        return _xref_resource(slot_name, PageKind.SLOT_PAGE)


def xref_type(type_name) -> AsciiDocStr:
    # def xref_type(type_name: LinkMLPrimitive) -> AsciiDocStr:

    if type_name in LinkMLPrimitive:
        uri_name = type_name.value[0].upper() + type_name.value[1:]
        uri = LINKML_META_BASE_URI + uri_name

        return f"{uri}[`{type_name.value}`]"
    else:
        # return _xref_resource(type_name, PageKind.TYPE_PAGE)  # TODO

        # TODO: UGLY. Assume non-primitive data type is enum, since classes
        # can only be ranges of relations which don't use the `data_type` field
        # but `destination_class` field.
        # This will fix that enum ranges are hyperlinks.
        return xref_enum(type_name)


def get_standard_for_class(class_: LinkMLClass) -> CIMStandard | None:
    # TODO: This is a temporary semi-hardcoded solution.

    for standard, classes in CLASSES_IN_STANDARD.items():
        if class_.class_uri in classes:
            return standard
    return None


def get_standard_for_enumeration(enum: LinkMLEnumeration) -> CIMStandard | None:
    # TODO: This is a temporary semi-hardcoded solution.

    return CIMStandard.IEC61970  # TODO: Implement.

    for standard, enums in ENUMS_IN_STANDARD.items():
        if enum.enum_uri in enums:
            return standard
    return None


def get_skos_mappings(element: LinkMLElement, schema: LinkMLSchema) -> SkosMapping:
    mappings = {}
    uri_for = partial(generate_uri, prefixes=schema.prefixes)

    if element.exact_mappings:
        mappings[SkosVerb.EXACT_MATCH] = list(map(uri_for, element.exact_mappings))
    if element.close_mappings:
        mappings[SkosVerb.CLOSE_MATCH] = list(map(uri_for, element.close_mappings))
    if element.narrow_mappings:
        mappings[SkosVerb.NARROW_MATCH] = list(map(uri_for, element.narrow_mappings))
    if element.broad_mappings:
        mappings[SkosVerb.BROAD_MATCH] = list(map(uri_for, element.broad_mappings))
    if element.mappings:
        mappings[SkosVerb.MAPPING_RELATION] = list(map(uri_for, element.mappings))

    return mappings


def is_cim_data_type(class_: LinkMLClass):
    return class_.class_uri in CIM_DATA_TYPES


def generate_used_by(
    element: LinkMLClass | LinkMLEnumeration, schema: LinkMLSchema
) -> UsedByMap:
    used_by_classes = {}

    if not schema.classes:
        return used_by_classes

    for source_class_name, source_class in schema.classes.items():
        if source_class.attributes is None:
            continue

        for slot_name, slot in source_class.attributes.items():
            if slot.range == element._meta["name"]:
                used_by_classes.setdefault(source_class_name, []).append(slot_name)

    return used_by_classes


def label_for(uri: URI) -> str:
    g = Graph()
    g.parse("https://begrippen.netbeheernederland.nl/begrippenkader.ttl")

    for subj, pred, obj in g:
        if subj == URIRef(uri) and pred == SKOS.prefLabel:
            return obj
