
import re
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from catalog.service import CatalogService
from services.product_aliases import PRODUCT_ALIASES


class HybridSearch:
    def __init__(
        self,
        catalog: CatalogService | None = None,
        semantic_weight: float = 0.40,
        keyword_weight: float = 0.40,
        code_bonus: float = 0.25,
        name_bonus: float = 0.10,
        agreement_bonus: float = 0.05,
        measurement_bonus: float = 0.12,
        confidence_threshold: float = 0.68,
        lower_confidence_threshold: float = 0.55,
        strong_margin_threshold: float = 0.15,
        margin_threshold: float = 0.08,
    ):
        self.catalog = catalog or CatalogService()

        self.semantic_weight = semantic_weight
        self.keyword_weight = keyword_weight
        self.code_bonus = code_bonus
        self.name_bonus = name_bonus
        self.agreement_bonus = agreement_bonus
        self.measurement_bonus = measurement_bonus

        self.confidence_threshold = confidence_threshold
        self.lower_confidence_threshold = lower_confidence_threshold
        self.strong_margin_threshold = strong_margin_threshold
        self.margin_threshold = margin_threshold

        self.products = self.catalog.all_products()

        # Prepare product text, including approved alternative terms.
        self.product_texts = []

        for product in self.products:
            aliases = PRODUCT_ALIASES.get(product["id"], [])

            text = " ".join([
                product["name"],
                product["code"],
                product["description"],
                " ".join(aliases),
            ])

            self.product_texts.append(text)

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            token_pattern=r"(?u)\b[a-zA-Z0-9][a-zA-Z0-9.-]*\b",
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.product_texts
        )

    @staticmethod
    def normalize(text: str) -> str:
        return re.sub(
            r"[^a-z0-9]+",
            " ",
            text.lower()
        ).strip()

    @staticmethod
    def tokenize(text: str) -> set[str]:
        return set(re.findall(r"[a-z0-9]+", text.lower()))

    @staticmethod
    def extract_measurements(text: str) -> set[tuple[float, str]]:
        """
        Extract common numeric measurements, such as:
        6mm, 6.0mm, 40A, 230V, 210Nm.
        """
        pattern = (
            r"(\d+(?:\.\d+)?)\s*"
            r"(mm|cm|nm|ka|kw|w|a|v)\b"
        )

        matches = re.findall(pattern, text.lower())

        return {
            (float(number), unit)
            for number, unit in matches
        }

    def keyword_score(
        self,
        query: str,
        product: dict[str, Any],
    ) -> float:

        query_tokens = self.tokenize(query)

        if not query_tokens:
            return 0.0

        aliases = PRODUCT_ALIASES.get(product["id"], [])

        product_text = " ".join([
            product["name"],
            product["code"],
            product["description"],
            " ".join(aliases),
        ])

        product_tokens = self.tokenize(product_text)

        overlap = len(query_tokens & product_tokens)

        return overlap / len(query_tokens)

    def exact_match(
        self,
        query: str,
        product: dict[str, Any],
    ) -> tuple[bool, bool]:

        normalized_query = self.normalize(query)
        normalized_name = self.normalize(product["name"])
        normalized_code = self.normalize(product["code"])

        exact_code = normalized_query == normalized_code
        exact_name = normalized_query == normalized_name

        return exact_code, exact_name

    def measurement_match(
        self,
        query: str,
        product: dict[str, Any],
    ) -> bool:

        query_measurements = self.extract_measurements(query)

        if not query_measurements:
            return False

        product_text = " ".join([
            product["name"],
            product["description"],
        ])

        product_measurements = self.extract_measurements(
            product_text
        )

        return bool(query_measurements & product_measurements)

    def search(
        self,
        query: str,
        category: str | None = None,
        top_k: int = 5,
    ) -> dict[str, Any]:

        if not query or not query.strip():
            return {
                "status": "no_results",
                "message": "Please enter a product name or code.",
                "results": [],
            }

        query = query.strip()

        candidates = [
            product for product in self.products
            if not category or product["category"] == category
        ]

        if not candidates:
            return {
                "status": "no_results",
                "message": "No products found in this category.",
                "results": [],
            }

        query_vector = self.vectorizer.transform([query])

        semantic_scores = cosine_similarity(
            query_vector,
            self.tfidf_matrix,
        )[0]

        ranked = []

        for index, product in enumerate(self.products):

            if product not in candidates:
                continue

            semantic = float(semantic_scores[index])

            keyword = self.keyword_score(query, product)

            exact_code, exact_name = self.exact_match(
                query,
                product,
            )

            agreement = semantic > 0 and keyword > 0

            measurement = self.measurement_match(
                query,
                product,
            )

            score = (
                self.semantic_weight * semantic
                + self.keyword_weight * keyword
                + self.code_bonus * int(exact_code)
                + self.name_bonus * int(exact_name)
                + self.agreement_bonus * int(agreement)
                + self.measurement_bonus * int(measurement)
            )

            if score > 0:
                ranked.append({
                    "product": product,
                    "score": round(score, 4),
                    "semantic_score": round(semantic, 4),
                    "keyword_score": round(keyword, 4),
                    "exact_code": exact_code,
                    "exact_name": exact_name,
                    "measurement_match": measurement,
                    "agreement": agreement,
                })

        ranked.sort(
            key=lambda item: (
                -item["score"],
                item["product"]["id"],
            )
        )

        if not ranked:
            return {
                "status": "no_results",
                "message": (
                    "No matching products found. "
                    "Try a product name, code or alternative keyword."
                ),
                "results": [],
            }

        # P-0042 is a legacy brand-only record without specifications.
        # Do not automatically select it as a purchasable product.
        selectable = [
            item for item in ranked
            if item["product"]["id"] != "P-0042"
        ]

        if not selectable:
            return {
                "status": "needs_clarification",
                "message": (
                    "I found a catalogue brand listing, "
                    "but no fully specified product. "
                    "Please provide more details."
                ),
                "results": ranked[:top_k],
            }

        top_score = selectable[0]["score"]

        second_score = (
            selectable[1]["score"]
            if len(selectable) > 1
            else 0.0
        )

        margin = top_score - second_score

        normal_confidence = (
            top_score >= self.confidence_threshold
            and margin >= self.margin_threshold
        )

        strong_winner = (
            top_score >= self.lower_confidence_threshold
            and margin >= self.strong_margin_threshold
        )

        top_results = selectable[:top_k]

        if normal_confidence or strong_winner:
            return {
                "status": "selected",
                "selected_product": selectable[0]["product"],
                "confidence": top_score,
                "results": top_results,
            }

        return {
            "status": "needs_clarification",
            "message": (
                "I found several possible products. "
                "Which one do you mean?"
            ),
            "results": top_results,
        }
