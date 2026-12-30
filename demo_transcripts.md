# Demo Transcripts — Sudu Product Catalog Research Agent

These transcripts demonstrate the main capabilities of the Product Catalog Research Agent. They are representative examples based on the implemented tools and evaluation tests.

## Demo 1: Ambiguous Product Search and Selection

**User:**
> Find hex bolt M12 50.

**Agent:**
> I found multiple possible matches. Please review the product choices and select one.

**Search results:**

| Product ID | Product Name | Product Code |
|---|---|---|
| P-0001 | Hex Bolt M12 x 50mm | FST-HB-M12X50 |
| P-0002 | Hex Bolt M12 x 50mm HD | FST-HB-M12X50-HD |
| P-0009 | Hex Bolt M16 x 80mm | FST-HB-M16X80 |
| P-0003 | Hex Bolt M10 x 40mm | FST-HB-M10X40 |
| P-0004 | Hex Nut M12 | FST-HN-M12 |

**User:**
> I choose P-0001.

**Agent:**
> You selected Hex Bolt M12 x 50mm (P-0001). It belongs to Fasteners.

**Retrieved product details:**

- Product ID: P-0001
- Product Code: FST-HB-M12X50
- Name: Hex Bolt M12 x 50mm
- Category: Fasteners
- Description: Grade 8.8 zinc-plated hexagon head bolt, coarse thread, 50mm shank.
- Price: MYR 1.85
- Stock: 420 PCS

**Demonstrated capabilities:**
- Hybrid product search.
- Ambiguity detection.
- Clarification before selection.
- Retrieval of actual catalogue information.

## Demo 2: Shortlist Management and State Persistence

**User:**
> Add 5 units of P-0001 to my shortlist.

**Agent:**
> Added 5 unit(s) of Hex Bolt M12 x 50mm to the shortlist.

**Shortlist state:**

| Product | Quantity |
|---|---:|
| Hex Bolt M12 x 50mm | 5 |

**User:**
> Add another 3 units of P-0001.

**Agent:**
> Added 3 unit(s) of Hex Bolt M12 x 50mm to the shortlist.

**User:**
> Show my shortlist.

**Agent:**
> Your shortlist contains:

| Product ID | Product Name | Quantity |
|---|---|---:|
| P-0001 | Hex Bolt M12 x 50mm | 8 |

Total products: 1

Total quantity: 8

**Demonstrated capabilities:**
- Adding products to the shortlist.
- Merging quantities for duplicate product IDs.
- Maintaining state across multiple turns using the same thread ID and agent instance.

## Demo 3: Error Handling and Input Validation

**Case A: Invalid product ID**

**User:**
> Add 2 units of INVALID-ID.

**Agent:**
> Sorry, that product ID could not be found. Please search for a valid product first.

**Result:** The shortlist remains empty.

**Case B: Invalid quantity**

**User:**
> Add 0 units of P-0001.

**Result:** The tool rejects the quantity, and the shortlist remains empty.

**User:**
> Add -5 units of P-0001.

**Result:** The tool rejects the quantity, and the shortlist remains empty.

**Demonstrated capabilities:**
- Product ID validation against the catalogue.
- Rejection of zero and negative quantities.
- Preventing invalid requests from changing the shortlist.

## Demo Notes

The automated tests use a fake model to produce deterministic tool calls and responses. This allows the agent's tool integration, state updates, clarification handling and validation logic to be tested without requiring a live model API.

For a live demonstration, a supported language model provider and its API credentials are required.