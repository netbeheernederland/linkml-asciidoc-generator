from linkml_asciidoc_generator.linkml.model import LinkMLSchema


def _set_names(elements) -> None:
    for name, el in elements.items():
        el._meta["name"] = name


def _set_attribute_owners(class_) -> None:
    if not class_.attributes:
        return

    for name, slot in class_.attributes.items():
        slot._meta["owner"] = class_._meta["name"]


def parse_linkml_schema(schema_dict: dict) -> LinkMLSchema:
    schema = LinkMLSchema.model_validate(schema_dict)

    # Set name for elements.
    _set_names(schema.classes or {})
    _set_names(schema.slots or {})
    _set_names(schema.types or {})
    _set_names(schema.enums or {})
    _set_names(schema.subsets or {})

    for class_ in (schema.classes or {}).values():
        # Set names for class attributes.
        _set_names(class_.attributes or {})

        # Set owning class of attributes.
        _set_attribute_owners(class_)

    return schema
