from dataclasses import dataclass

@dataclass(frozen=True)
class CategoryDef:
    display: str
    slug: str

    @staticmethod
    def make(display: str) -> "CategoryDef":
        return CategoryDef(display=display, slug=display.strip().casefold())


PREDEFINED: list[CategoryDef] = [
    CategoryDef.make("Еда"),
    CategoryDef.make("Транспорт"),
    CategoryDef.make("ЖКХ"),
    CategoryDef.make("Связь"),
    CategoryDef.make("Другое"),
]

SLUG_TO_DEF = {c.slug: c for c in PREDEFINED}

def resolve(user_input: str) -> CategoryDef | None:
    """Принимает 'еда', 'ЕДА', ' Еда ' -> CategoryDef('Еда', 'еда'). None если не из списка."""
    slug = user_input.strip().casefold()
    return SLUG_TO_DEF.get(slug)