from linkml_asciidoc_generator.linkml.model import (
    LinkMLEnumeration,
    LinkMLEnumerationValue,
    LinkMLSchema,
)
from linkml_asciidoc_generator.config import Config
from linkml_asciidoc_generator.asciidoc.enumeration_page.model import (
    EnumerationPage,
    Enumeration,
    EnumerationValue,
)
from linkml_asciidoc_generator.asciidoc import (
    get_standard_for_enumeration,
    get_skos_mappings,
    generate_used_by,
    generate_uri,
)


def _generate_enumeration_value(
    enum: LinkMLEnumeration, pv_name: str, schema: LinkMLSchema
) -> EnumerationValue:
    pv: LinkMLEnumerationValue = enum.permissible_values[pv_name]
    enumeration_value = EnumerationValue(
        name=pv_name,
        uri=generate_uri(pv.meaning, schema.prefixes),
        description=pv.description,
    )

    return enumeration_value


def generate_enumeration(enum: LinkMLEnumeration, schema: LinkMLSchema) -> Enumeration:
    enumeration = Enumeration(
        name=enum._meta["name"],
        description=enum.description,
        uri=generate_uri(enum.enum_uri, schema.prefixes),
        used_by=generate_used_by(enum, schema),
        values=[
            _generate_enumeration_value(enum, pv_name, schema)
            for pv_name in (
                enum.permissible_values or []
            )  # TODO: This should be taken care of more thoroughly in the data model.
        ],
        prefixes=schema.prefixes,
        standard=get_standard_for_enumeration(enum),
        skos_mappings=get_skos_mappings(enum, schema),
        see_also=enum.see_also,
    )

    return enumeration


def generate_enumeration_page(
    enum: LinkMLEnumeration, schema: LinkMLSchema, config: Config
) -> EnumerationPage:
    enumeration = generate_enumeration(enum, schema)

    enumeration_page = EnumerationPage(
        name=enumeration.name,
        enumeration=enumeration,
        template=config["templates"]["enumeration_page"],
        title=enum.title or enumeration.name,
    )

    return enumeration_page
