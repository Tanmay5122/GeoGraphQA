from __future__ import annotations

import logging
import re
import time
from typing import Any

import requests

from backend.extraction.entity_cache import EntityCache
from backend.models.entity_resolution_models import ResolvedEntity
from backend.models.graph_models import GraphNode
from backend.graph.id_utils import create_node_id
from backend.wikidata.wikidata_rate_limiter import WikidataRateLimiter


logger = logging.getLogger(__name__)


class EntityResolver:
    """
    Resolves extracted entities against Wikidata.

    Resolution pipeline:

        GraphNode
            ↓
        Local cache
            ↓
        Wikidata candidate search
            ↓
        Candidate ranking
            ├── exact label match
            ├── alias match
            ├── search ranking
            ├── entity-type compatibility
            └── article-context compatibility
            ↓
        Canonical ResolvedEntity
    """

    SEARCH_URL = "https://www.wikidata.org/w/api.php"

    def __init__(
        self,
        timeout: int = 15,
        max_retries: int = 5,
        requests_per_second: float = 0.5,
    ) -> None:

        self.timeout = timeout
        self.max_retries = max_retries

        self.cache = EntityCache()

        self.rate_limiter = WikidataRateLimiter(
            requests_per_second=requests_per_second,
        )

        self.session = requests.Session()

        self.session.headers.update(
            {
                "User-Agent": (
                    "GeoGraphQA/2.0 "
                    "(educational research project)"
                )
            }
        )

    # ==========================================================
    # PUBLIC API
    # ==========================================================

    def resolve(
        self,
        entity: GraphNode,
        context: str | None = None,
    ) -> ResolvedEntity:

        # ------------------------------------------------------
        # 1. Cache lookup
        # ------------------------------------------------------

        cached = self.cache.get(
            entity.name,
            entity.node_type,
        )

        if cached:
            return ResolvedEntity(**cached)

        # ------------------------------------------------------
        # 2. Wikidata candidate search
        # ------------------------------------------------------

        candidates = self._search(
            entity.name
        )

        # ------------------------------------------------------
        # 3. Candidate ranking
        # ------------------------------------------------------

        result = self._select_candidate(
            entity,
            candidates,
            context=context,
        )

        # ------------------------------------------------------
        # 4. Build resolved/unresolved entity
        # ------------------------------------------------------

        if result is None:

            resolved = self._unresolved(
                entity
            )

        else:

            resolved = self._build_resolved(
                entity,
                result,
            )

        # ------------------------------------------------------
        # 5. Cache result
        # ------------------------------------------------------

        self.cache.set(
            entity.name,
            entity.node_type,
            self._to_dict(resolved),
        )

        return resolved

    # ==========================================================
    # WIKIDATA SEARCH
    # ==========================================================

    def _search(
        self,
        name: str,
    ) -> list[dict[str, Any]]:

        params = {
            "action": "wbsearchentities",
            "search": name,
            "language": "en",
            "uselang": "en",
            "format": "json",
            "limit": 5,
        }

        for attempt in range(
            self.max_retries
        ):

            try:

                # Respect Wikidata API limits
                self.rate_limiter.wait()

                response = self.session.get(
                    self.SEARCH_URL,
                    params=params,
                    timeout=self.timeout,
                )

                # --------------------------------------------------
                # HTTP 429
                # --------------------------------------------------

                if response.status_code == 429:

                    logger.warning(
                        "Wikidata rate limit for '%s'. "
                        "Retry %d/%d",
                        name,
                        attempt + 1,
                        self.max_retries,
                    )

                    retry_after = (
                        response.headers.get(
                            "Retry-After"
                        )
                    )

                    if retry_after:

                        try:

                            delay = float(
                                retry_after
                            )

                        except ValueError:

                            delay = 2.0

                        time.sleep(delay)

                    else:

                        self.rate_limiter.backoff(
                            attempt
                        )

                    continue

                # --------------------------------------------------
                # Other HTTP errors
                # --------------------------------------------------

                response.raise_for_status()

                data = response.json()

                return data.get(
                    "search",
                    [],
                )

            except requests.RequestException as exc:

                logger.warning(
                    "Wikidata request failed "
                    "for '%s': %s",
                    name,
                    exc,
                )

                if (
                    attempt
                    < self.max_retries - 1
                ):

                    self.rate_limiter.backoff(
                        attempt
                    )

        logger.error(
            "Unable to resolve '%s' "
            "after %d attempts.",
            name,
            self.max_retries,
        )

        return []

    # ==========================================================
    # CANDIDATE SELECTION
    # ==========================================================

    def _select_candidate(
        self,
        entity: GraphNode,
        candidates: list[dict[str, Any]],
        context: str | None = None,
    ) -> dict[str, Any] | None:

        if not candidates:
            return None

        best_candidate = None
        best_score = -1.0

        entity_name = (
            entity.name
            .casefold()
            .strip()
        )

        for index, candidate in enumerate(
            candidates
        ):

            score = 0.0

            label = (
                candidate
                .get("label", "")
                .casefold()
                .strip()
            )

            description = (
                candidate
                .get("description", "")
                .casefold()
            )

            aliases = candidate.get(
                "aliases",
                [],
            )

            normalized_aliases = {
                alias.casefold().strip()
                for alias in aliases
                if isinstance(alias, str)
            }

            # --------------------------------------------------
            # Exact label match
            # --------------------------------------------------

            if label == entity_name:

                score += 5.0

            # --------------------------------------------------
            # Alias match
            # --------------------------------------------------

            elif entity_name in normalized_aliases:

                score += 4.0

            # --------------------------------------------------
            # Partial label match
            # --------------------------------------------------

            elif (
                entity_name in label
                or label in entity_name
            ):

                score += 2.0

            # --------------------------------------------------
            # Wikidata search rank
            # --------------------------------------------------

            score += max(
                0.0,
                1.0 - (index * 0.2),
            )

            # --------------------------------------------------
            # spaCy-type compatibility
            # --------------------------------------------------

            score += self._type_score(
                entity.node_type,
                description,
            )

            # --------------------------------------------------
            # Article-context compatibility
            # --------------------------------------------------

            score += self._context_score(
                description,
                context,
            )

            if score > best_score:

                best_score = score
                best_candidate = candidate

        if best_candidate is None:
            return None

        # Never mutate original API response
        best_candidate = (
            best_candidate.copy()
        )

        best_candidate[
            "_resolution_score"
        ] = best_score

        return best_candidate

    # ==========================================================
    # TYPE SCORING
    # ==========================================================

    @staticmethod
    def _type_score(
        node_type: str,
        description: str,
    ) -> float:

        keywords = {

            "COUNTRY": (
                "country",
                "sovereign state",
                "state in",
            ),

            "OCEAN": (
                "ocean",
            ),

            "SEA": (
                "sea",
                "body of water",
            ),

            "LANGUAGE": (
                "language",
                "linguistic",
            ),

            "RELIGION": (
                "religion",
                "religious",
            ),

            "PERSON": (
                "person",
                "politician",
                "writer",
                "actor",
                "scientist",
                "leader",
                "monarch",
                "king",
                "emperor",
            ),

            "ORGANIZATION": (
                "organization",
                "organisation",
                "company",
                "institution",
                "corporation",
                "association",
            ),

            "REGION": (
                "region",
                "geographical",
                "area",
                "territory",
            ),

            "LOCATION": (
                "location",
                "place",
                "region",
                "river",
                "city",
                "state",
                "territory",
                "empire",
                "kingdom",
                "country",
            ),

            "EVENT": (
                "event",
                "war",
                "conflict",
                "battle",
                "revolution",
                "uprising",
            ),
        }

        expected_keywords = keywords.get(
            node_type,
            (),
        )

        for keyword in expected_keywords:

            if keyword in description:

                return 3.0

        return 0.0

    # ==========================================================
    # CONTEXT SCORING
    # ==========================================================

    @staticmethod
    def _context_score(
        description: str,
        context: str | None,
    ) -> float:
        """
        Measures lexical overlap between the Wikidata
        description and the article context.

        This helps disambiguate entities such as:

            Bharat
            Kashmir
            Indus
            Hindustan

        without manually hardcoding mappings.
        """

        if not context or not description:
            return 0.0

        description_words = (
            EntityResolver._tokenize(
                description
            )
        )

        context_words = (
            EntityResolver._tokenize(
                context
            )
        )

        if not description_words:
            return 0.0

        overlap = (
            description_words
            & context_words
        )

        return min(
            len(overlap) * 0.5,
            3.0,
        )

    # ==========================================================
    # TOKENIZATION
    # ==========================================================

    @staticmethod
    def _tokenize(
        text: str,
    ) -> set[str]:

        words = re.findall(
            r"\b[\w'-]+\b",
            text.casefold(),
        )

        stopwords = {
            "this",
            "that",
            "with",
            "from",
            "into",
            "about",
            "have",
            "has",
            "were",
            "was",
            "been",
            "being",
            "their",
            "there",
            "which",
            "where",
            "when",
            "what",
            "also",
            "than",
            "then",
            "such",
            "between",
            "through",
        }

        return {
            word
            for word in words
            if (
                len(word) > 3
                and word not in stopwords
            )
        }

    # ==========================================================
    # BUILD RESOLVED ENTITY
    # ==========================================================

    def _build_resolved(
        self,
        entity: GraphNode,
        result: dict[str, Any],
    ) -> ResolvedEntity:

        canonical_name = result.get(
            "label",
            entity.name,
        )

        wikidata_id = result.get(
            "id"
        )

        description = result.get(
            "description"
        )

        aliases = result.get(
            "aliases",
            [],
        )

        score = result.get(
            "_resolution_score",
            0.0,
        )

        # Current scoring model has roughly:
        #
        # label       = 5
        # search rank = 1
        # type        = 3
        # context     = 3
        #
        # Maximum ≈ 12
        confidence = min(
            score / 12.0,
            1.0,
        )

        if wikidata_id:

            entity_id = (
                f"wikidata:{wikidata_id}"
            )

        else:

            entity_id = create_node_id(
                canonical_name,
                entity.node_type,
            )

        return ResolvedEntity(
            original_name=entity.name,
            canonical_name=canonical_name,
            entity_type=entity.node_type,
            entity_id=entity_id,
            wikidata_id=wikidata_id,
            wikipedia_title=None,
            description=description,
            confidence=confidence,
            aliases=aliases,
            resolved=True,
        )

    # ==========================================================
    # UNRESOLVED ENTITY
    # ==========================================================

    @staticmethod
    def _unresolved(
        entity: GraphNode,
    ) -> ResolvedEntity:

        return ResolvedEntity(
            original_name=entity.name,
            canonical_name=entity.name,
            entity_type=entity.node_type,
            entity_id=entity.node_id,
            wikidata_id=None,
            wikipedia_title=None,
            description=None,
            confidence=0.0,
            aliases=[],
            resolved=False,
        )

    # ==========================================================
    # SERIALIZATION
    # ==========================================================

    @staticmethod
    def _to_dict(
        entity: ResolvedEntity,
    ) -> dict[str, Any]:

        return {
            "original_name":
                entity.original_name,

            "canonical_name":
                entity.canonical_name,

            "entity_type":
                entity.entity_type,

            "entity_id":
                entity.entity_id,

            "wikidata_id":
                entity.wikidata_id,

            "wikipedia_title":
                entity.wikipedia_title,

            "description":
                entity.description,

            "confidence":
                entity.confidence,

            "aliases":
                entity.aliases,

            "resolved":
                entity.resolved,
        }

    # ==========================================================
    # CLEANUP
    # ==========================================================

    def close(self) -> None:

        self.session.close()

    def __enter__(self) -> "EntityResolver":

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ) -> None:

        self.close()