from operator import attrgetter
from functools import reduce
from linkml_asciidoc_generator.linkml.model import (
    LinkMLClass,
    LinkMLSchema,
    LinkMLSlot,
    LinkMLSlotName,
    LinkMLClassName,
)
from typing import Iterator


def get_class(name: LinkMLClassName, schema: LinkMLSchema) -> LinkMLClass | None:
    if schema.classes is None or name not in schema.classes:
        return None

    return schema.classes[name]


def get_superclass(class_: LinkMLClass, schema: LinkMLSchema) -> LinkMLClass | None:
    return get_class(class_.is_a, schema)


def descendants(class_: LinkMLClass, schema: LinkMLSchema) -> list[LinkMLClass]:
    yield from filter(lambda c: c.is_a == class_._meta["name"], schema.classes.values())


def ancestors(class_: LinkMLClass, schema: LinkMLSchema) -> Iterator[LinkMLClass]:
    superclass = get_superclass(class_, schema)

    while superclass is not None:
        yield superclass
        superclass = get_superclass(superclass, schema)


def is_relation(slot: LinkMLSlot, schema: LinkMLSchema) -> bool:
    """Checks whether the given slot is a relationship or not."""

    if slot.any_of:
        return all(r in schema.classes for r in map(attrgetter("range"), slot.any_of))
    else:
        return slot.range in schema.classes


def is_attribute(slot: LinkMLSlot, schema: LinkMLSchema) -> bool:
    """Checks whether the given slot is an attribute."""

    return not is_relation(slot, schema)


def slots(
    class_: LinkMLClass, schema: LinkMLSchema, include_inherited: bool = True
) -> list[LinkMLSlot]:
    def _accumulate(slots, ancestor):
        if not ancestor.attributes:
            return slots

        new_slots = [*slots]
        for ancestor_slot_name, ancestor_slot in ancestor.attributes.items():
            if any(slot._meta["name"] == ancestor_slot_name for slot in slots):
                continue
            new_slots.append(ancestor_slot)
        return new_slots

    try:
        _slots = list(class_.attributes.values())
    except AttributeError:
        _slots = []

    if not include_inherited:
        return _slots
    else:
        return list(reduce(_accumulate, ancestors(class_, schema), _slots))
