from __future__ import annotations


class WikidataTypeMapper:
    """
    Maps important Wikidata ontology IDs to GeoGraphQA types.

    This is intentionally conservative.
    """

    TYPE_MAP = {
        # Geographic/political
        "Q6256": "COUNTRY",
        "Q3624078": "COUNTRY",
        "Q7275": "STATE",

        # Settlements
        "Q515": "CITY",
        "Q3957": "TOWN",

        # Geographic features
        "Q4022": "RIVER",
        "Q165": "SEA",
        "Q9430": "OCEAN",
        "Q8502": "MOUNTAIN",

        # Organizations
        "Q43229": "ORGANIZATION",
        "Q4830453": "ORGANIZATION",
        "Q783794": "COMPANY",

        # Humans
        "Q5": "PERSON",

        # Languages
        "Q34770": "LANGUAGE",

        # Religion
        "Q9174": "RELIGION",

        # Historical/political entities
        "Q48349": "EMPIRE",
        "Q417175": "KINGDOM",
    }

    @classmethod
    def map_types(
        cls,
        instance_of: list[str],
        subclass_of: list[str],
    ) -> set[str]:

        mapped: set[str] = set()

        for wikidata_type in (
            instance_of + subclass_of
        ):

            graph_type = cls.TYPE_MAP.get(
                wikidata_type
            )

            if graph_type:
                mapped.add(graph_type)

        return mapped