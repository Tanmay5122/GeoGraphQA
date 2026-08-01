from __future__ import annotations

import logging
import time
from typing import Any

import requests

from backend.wikidata.wikidata_rate_limiter import WikidataRateLimiter


logger = logging.getLogger(__name__)


class WikidataClient:
    """
    Client responsible for communication with the Wikidata API.

    Features:
        - Search
        - Entity retrieval
        - P31 / P279 extraction
        - In-memory entity caching
        - Rate limiting
        - Retry handling
        - HTTP 429 backoff
    """

    API_URL = "https://www.wikidata.org/w/api.php"

    def __init__(
        self,
        timeout: int = 15,
        max_retries: int = 5,
        requests_per_second: float = 0.5,
    ) -> None:

        self.timeout = timeout
        self.max_retries = max_retries

        # --------------------------------------------------
        # Rate limiter
        # --------------------------------------------------

        self.rate_limiter = WikidataRateLimiter(
            requests_per_second=requests_per_second,
        )

        # --------------------------------------------------
        # HTTP session
        # --------------------------------------------------

        self.session = requests.Session()

        self.session.headers.update(
            {
                "User-Agent": (
                    "GeoGraphQA/2.0 "
                    "(educational research project)"
                )
            }
        )

        # --------------------------------------------------
        # In-memory Wikidata entity cache
        # --------------------------------------------------

        self._entity_cache: dict[
            str,
            dict[str, Any] | None,
        ] = {}

    # ======================================================
    # SEARCH
    # ======================================================

    def search(
        self,
        name: str,
        limit: int = 5,
    ) -> list[dict[str, Any]]:

        params = {
            "action": "wbsearchentities",
            "search": name,
            "language": "en",
            "uselang": "en",
            "format": "json",
            "limit": limit,
        }

        data = self._request(
            params
        )

        if data is None:
            return []

        return data.get(
            "search",
            [],
        )

    # ======================================================
    # ENTITY RETRIEVAL
    # ======================================================

    def get_entity(
        self,
        wikidata_id: str,
    ) -> dict[str, Any] | None:

        # --------------------------------------------------
        # Cache lookup
        # --------------------------------------------------

        if wikidata_id in self._entity_cache:

            return self._entity_cache[
                wikidata_id
            ]

        # --------------------------------------------------
        # API request
        # --------------------------------------------------

        params = {
            "action": "wbgetentities",
            "ids": wikidata_id,
            "languages": "en",
            "props": (
                "labels|descriptions|aliases|claims"
            ),
            "format": "json",
        }

        data = self._request(
            params
        )

        if data is None:

            self._entity_cache[
                wikidata_id
            ] = None

            return None

        entity = (
            data
            .get("entities", {})
            .get(wikidata_id)
        )

        # --------------------------------------------------
        # Cache response
        # --------------------------------------------------

        self._entity_cache[
            wikidata_id
        ] = entity

        return entity

    # ======================================================
    # SEMANTIC TYPES
    # ======================================================

    def get_types(
        self,
        wikidata_id: str,
    ) -> dict[str, list[str]]:

        entity = self.get_entity(
            wikidata_id
        )

        if not entity:

            return {
                "instance_of": [],
                "subclass_of": [],
            }

        claims = entity.get(
            "claims",
            {},
        )

        instance_of = self._extract_item_ids(
            claims.get(
                "P31",
                [],
            )
        )

        subclass_of = self._extract_item_ids(
            claims.get(
                "P279",
                [],
            )
        )

        return {
            "instance_of": instance_of,
            "subclass_of": subclass_of,
        }

    # ======================================================
    # CLAIM EXTRACTION
    # ======================================================

    @staticmethod
    def _extract_item_ids(
        claims: list[dict[str, Any]],
    ) -> list[str]:

        values: list[str] = []

        for claim in claims:

            try:

                value = (
                    claim["mainsnak"]
                    ["datavalue"]
                    ["value"]
                )

                if not isinstance(
                    value,
                    dict,
                ):
                    continue

                entity_id = value.get(
                    "id"
                )

                if entity_id:

                    values.append(
                        entity_id
                    )

            except (
                KeyError,
                TypeError,
                AttributeError,
            ):

                continue

        # Remove duplicates while
        # preserving original order.
        return list(
            dict.fromkeys(values)
        )

    # ======================================================
    # HTTP REQUEST
    # ======================================================

    def _request(
        self,
        params: dict[str, Any],
    ) -> dict[str, Any] | None:

        for attempt in range(
            self.max_retries
        ):

            try:

                # ------------------------------------------
                # Rate limiting
                # ------------------------------------------

                self.rate_limiter.wait()

                response = self.session.get(
                    self.API_URL,
                    params=params,
                    timeout=self.timeout,
                )

                # ------------------------------------------
                # Wikidata rate limit
                # ------------------------------------------

                if response.status_code == 429:

                    logger.warning(
                        "Wikidata rate limit. "
                        "Retry %d/%d",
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

                        time.sleep(
                            delay
                        )

                    else:

                        self.rate_limiter.backoff(
                            attempt
                        )

                    continue

                # ------------------------------------------
                # Other HTTP errors
                # ------------------------------------------

                response.raise_for_status()

                return response.json()

            except requests.RequestException as exc:

                logger.warning(
                    "Wikidata request failed: %s",
                    exc,
                )

                if (
                    attempt
                    < self.max_retries - 1
                ):

                    self.rate_limiter.backoff(
                        attempt
                    )

            except ValueError as exc:

                logger.warning(
                    "Invalid Wikidata JSON response: %s",
                    exc,
                )

                return None

        logger.error(
            "Wikidata request failed "
            "after %d attempts.",
            self.max_retries,
        )

        return None

    # ======================================================
    # CACHE
    # ======================================================

    def clear_memory_cache(
        self,
    ) -> None:

        self._entity_cache.clear()

    @property
    def cache_size(
        self,
    ) -> int:

        return len(
            self._entity_cache
        )

    # ======================================================
    # CLEANUP
    # ======================================================

    def close(
        self,
    ) -> None:

        self.session.close()

    def __enter__(
        self,
    ) -> "WikidataClient":

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ) -> None:

        self.close()