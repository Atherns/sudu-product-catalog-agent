
import json

from catalog.service import CatalogService
from services.hybrid_search import HybridSearch


def evaluate(name, search_engine, queries):

    top1_correct = 0
    auto_correct = 0
    auto_incorrect = 0
    clarification_count = 0
    no_result_count = 0

    ranking_failures = []
    incorrect_auto_selections = []
    clarification_queries = []

    print("\n" + "=" * 65)
    print(name)
    print("=" * 65)

    for item in queries:

        query = item["query"]
        expected_id = item["expected_id"]

        result = search_engine.search(query, top_k=5)

        results = result.get("results", [])

        top_score = results[0]["score"] if results else 0.0

        second_score = (
            results[1]["score"]
            if len(results) > 1
            else 0.0
        )

        margin = top_score - second_score

        predicted_id = (
            results[0]["product"]["id"]
            if results else None
        )

        selected_product = result.get("selected_product")
        selected_id = (
            selected_product["id"]
            if selected_product else None
        )

        # 1. Evaluate ranking accuracy
        if predicted_id == expected_id:
            top1_correct += 1
            ranking_status = "PASS"
        else:
            ranking_status = "FAIL"

            ranking_failures.append({
                "query": query,
                "expected": expected_id,
                "predicted": predicted_id,
            })

        # 2. Evaluate automatic selection
        if result["status"] == "selected":

            if selected_id == expected_id:
                auto_correct += 1
                selection_status = "CORRECT AUTO-SELECT"

            else:
                auto_incorrect += 1
                selection_status = "WRONG AUTO-SELECT"

                incorrect_auto_selections.append({
                    "query": query,
                    "expected": expected_id,
                    "selected": selected_id,
                })

        elif result["status"] == "needs_clarification":

            clarification_count += 1
            selection_status = "NEEDS CLARIFICATION"

            clarification_queries.append({
                "query": query,
                "expected": expected_id,
                "top1": predicted_id,
            })

        else:

            no_result_count += 1
            selection_status = "NO RESULTS"

        print(
            f"[{ranking_status}] {query} | "
            f"Expected: {expected_id} | "
            f"Top-1: {predicted_id} | "
            f"Score: {top_score:.4f} | "
            f"Margin: {margin:.4f} | "
            f"Selection: {selection_status}"
        )

    total = len(queries)

    top1_accuracy = top1_correct / total * 100
    auto_accuracy = auto_correct / total * 100
    auto_selection_rate = (
        (auto_correct + auto_incorrect) / total * 100
    )

    print("\n" + "-" * 65)
    print("EVALUATION SUMMARY")
    print("-" * 65)

    print(f"Total queries: {total}")
    print(f"Correct top-1 rankings: {top1_correct}/{total}")
    print(f"Top-1 accuracy: {top1_accuracy:.2f}%")

    print(f"\nCorrect automatic selections: {auto_correct}")
    print(f"Incorrect automatic selections: {auto_incorrect}")
    print(f"Clarification required: {clarification_count}")
    print(f"No results: {no_result_count}")

    print(f"\nAutomatic selection rate: {auto_selection_rate:.2f}%")
    print(f"Correct auto-selection rate: {auto_accuracy:.2f}%")

    print("\nRanking failures:")
    print(ranking_failures or "None")

    print("\nIncorrect automatic selections:")
    print(incorrect_auto_selections or "None")

    print("\nQueries requiring clarification:")
    print(clarification_queries or "None")

    return {
        "top1_accuracy": top1_accuracy,
        "auto_correct": auto_correct,
        "auto_incorrect": auto_incorrect,
        "clarifications": clarification_count,
        "no_results": no_result_count,
        "auto_selection_rate": auto_selection_rate,
        "ranking_failures": ranking_failures,
        "incorrect_auto_selections": incorrect_auto_selections,
    }


def main():

    with open(
        "eval/queries.json",
        "r",
        encoding="utf-8"
    ) as file:
        queries = json.load(file)

    catalog = CatalogService()

    search_engine = HybridSearch(catalog=catalog)

    evaluate(
        "REVISED HYBRID SEARCH EVALUATION",
        search_engine,
        queries,
    )


if __name__ == "__main__":
    main()
