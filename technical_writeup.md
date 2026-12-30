# Technical Write-up — Sudu Product Catalog Research Agent

## 1. Search Scoring, Thresholds and Selection Strategy

I implemented a hybrid search approach combining TF-IDF similarity and keyword matching to identify products from the catalogue.

The scoring system uses the following components:

| Component | Weight / Bonus |
|---|---:|
| TF-IDF semantic similarity | 0.40 |
| Keyword matching | 0.40 |
| Exact product-code match | 0.25 |
| Exact product-name match | 0.10 |
| Agreement bonus | 0.05 |
| Measurement match | 0.12 |

Product aliases are also incorporated into the searchable text to support alternative names and common terminology.

The initial automatic selection thresholds were a confidence score of 0.68 and a ranking margin of 0.08. After testing, I introduced an additional condition: a product can also be selected when its confidence score is at least 0.55 and its ranking margin is at least 0.15.

The normal condition handles high-confidence results with a sufficient margin, while the strong-winner condition allows a slightly lower confidence score when the leading product is clearly ahead of competing results. This helps avoid unnecessary clarification for distinctive queries.

This adjustment increased automatic selection coverage while retaining clarification for ambiguous queries.

The main trade-off is between automation and accuracy. Lower thresholds can increase automatic selections but may also increase incorrect selections. Therefore, the agent requests clarification when confidence is insufficient or competing results are too close.

One potential failure case is an unseen product alias or an incomplete query that produces misleading similarity scores. In such cases, the agent may return an incorrect ranking or request clarification unnecessarily.

## 2. CatalogService Verification

I inspected and tested all five public methods provided by `CatalogService`:

- `search()`
- `search_async()`
- `get_product()`
- `list_categories()`
- `all_products()`

Testing confirmed that the catalogue contains 63 products across 10 categories, product lookup works, invalid product IDs raise `ProductNotFound`, and asynchronous search returns the same results as synchronous search.

I also discovered a category-filtering issue in `search()`. Although the method filters rows by category, it subsequently performs keyword lookup against the original index rather than the filtered rows.

I confirmed this by searching for "Hex Bolt M12 x 50mm" with the category set to "Adhesives & Sealants". The results still included products from Fasteners and Electricals.

I left the supplied catalogue service unchanged, as required. Instead, I applied category filtering within my own hybrid search implementation.

## 3. Evaluation Results

I evaluated the hybrid search using all 20 queries supplied in `eval/queries.json`.

### Initial evaluation

The initial implementation achieved 50% top-1 accuracy (10/20). Several queries involving alternative product names, abbreviations and technical terminology were not ranked correctly.

### Subsequent improvements

I introduced product aliases, exact product-code and product-name matching, measurement matching and revised the confidence thresholds. I also experimented with changing the relative weights of semantic and keyword matching.

The final evaluation produced the following results:

| Metric | Initial implementation | Improved implementation |
|---|---:|---:|
| Top-1 accuracy | 50% (10/20) | 100% (20/20) |
| Correct automatic selections | 8/20 | 13/20 |
| Incorrect automatic selections | 0 | 0 |
| Clarification requests | 12/20 | 7/20 |

The improved implementation correctly ranked the expected product first for all 20 queries. There were no ranking failures.

However, 7 queries still required clarification:

- hex bolt m12 50
- wd40
- elcb
- hard hat with vents
- rust loosener can
- dynabolt
- tape measure 5m

These were not retrieval failures. In every case, the expected product was ranked first, but the confidence or ranking margin was insufficient for automatic selection.

The final automatic selection coverage was 65% (13/20), with zero incorrect automatic selections in the supplied evaluation set.

A limitation is that the alias dictionary was developed after examining the supplied evaluation queries and failed results. Therefore, the 100% top-1 accuracy may reflect some overfitting to the provided dataset. Independent test queries are needed to evaluate generalisation.

## 4. Preventing Invented Product IDs

The `add_to_shortlist` tool validates the supplied product ID by calling `CatalogService.get_product()` before adding anything to the shortlist.

If the product ID does not exist, the catalogue raises `ProductNotFound`, and the tool returns an error without updating the shortlist.

I tested this using `INVALID-ID`, and confirmed that the shortlist remained empty.

However, catalogue validation alone does not guarantee that the selected ID is the product the user intended. A model could still supply a valid but unintended product ID.

A further improvement would be to require the product ID to match the previously selected or clarified product before allowing it to be added.

## 5. Future Improvement

One improvement would be to introduce an independent evaluation dataset containing unseen product queries, alternative terminology, abbreviations and misspellings.

This would help measure whether the hybrid search system generalises beyond the supplied evaluation queries.

I would also consider using a more advanced embedding-based retrieval method and a persistent database-backed checkpoint to improve search quality and preserve conversation state across application restarts.

The current implementation uses LangGraph MemorySaver, which preserves state between turns when the same agent instance and thread ID are reused. However, state is not preserved after the application process or agent instance is restarted. A database-backed checkpointer would provide longer-term persistence.

Overall, the project demonstrates hybrid product retrieval, clarification handling, tool integration, state management and validation using the supplied catalogue.