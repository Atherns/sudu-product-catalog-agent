
import json

from tools.product_tools import limit_tool_output


# Simulate a large shortlist response.
large_response = {
    "status": "success",
    "items": [
        {
            "product_id": f"P-{i:04d}",
            "name": "Example product with a long description " * 10,
            "code": f"CODE-{i}",
            "quantity": 10,
        }
        for i in range(100)
    ],
    "total_products": 100,
    "total_quantity": 1000,
}


result = limit_tool_output(large_response)

result_length = len(
    json.dumps(result, ensure_ascii=False)
)

print("Output length:", result_length)
print("Output:", result)

assert result_length <= 2000, (
    "Tool output exceeds 2,000 characters!"
)

assert result.get("truncated") is True

print("\nPASS: Tool output stays within 2,000 characters.")


# Test with extremely long product names.
extreme_response = {
    "status": "success",
    "items": [
        {
            "product_id": f"P-{i:04d}",
            "name": "Very long product name " * 500,
            "code": f"CODE-{i}",
            "quantity": 10,
        }
        for i in range(100)
    ],
    "total_products": 100,
    "total_quantity": 1000,
}

extreme_result = limit_tool_output(extreme_response)

extreme_length = len(
    json.dumps(extreme_result, ensure_ascii=False)
)

print("\nExtreme output length:", extreme_length)

assert extreme_length <= 2000

print("PASS: Extreme output also stays within 2,000 characters.")
