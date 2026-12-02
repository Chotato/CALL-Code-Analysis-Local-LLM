import json
import os
from typing import Any
import httpx

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen3.5:4b")


async def evaluate_with_llm(
    problem: dict[str, Any],
    language: str,
    code: str,
    sandbox_result: dict[str, Any],
) -> dict[str, Any]:
    """Send problem metadata, deterministic test results, and user code to Qwen3.5-4B."""
    prompt = f"""You are an objective, language-agnostic code judge.
Analyze the user's {language} submission for the following problem and return ONLY valid JSON.

Problem: {problem['title']}
Constraints: {problem['constraints']}
Expected Time Complexity: {problem['expected_time_complexity']}
Expected Space Complexity: {problem['expected_space_complexity']}
Reference Optimal Solution:
{problem['optimal_solution']}

Deterministic Sandbox Results:
Passed: {sandbox_result.get('passed', 0)} / {sandbox_result.get('total', 0)}
Average Runtime: {sandbox_result.get('avg_runtime_ms', 0)} ms
Compile Error: {sandbox_result.get('compile_error')}

User Code ({language}):
```{language}
{code}
```

Return a JSON object with these exact keys:
- "estimated_time_complexity": string (e.g. "O(n)")
- "estimated_space_complexity": string (e.g. "O(1)")
- "correctness_score": integer 0-100 (must reflect sandbox pass rate)
- "efficiency_score": integer 0-100 (compare against expected complexity)
- "code_quality_score": integer 0-100 (readability, edge-case handling)
- "overall_score": integer 0-100
- "summary": concise 1-2 sentence objective evaluation
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "format": "json",
        "think": False,
        "stream": False,
        "options": {"temperature": 0.1},
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(OLLAMA_URL, json=payload)
            resp.raise_for_status()
            raw = resp.json().get("response", "{}")
            return json.loads(raw)
    except Exception as exc:
        return {
            "error": f"LLM evaluation failed: {exc}",
            "estimated_time_complexity": "N/A",
            "estimated_space_complexity": "N/A",
            "correctness_score": 0,
            "efficiency_score": 0,
            "code_quality_score": 0,
            "overall_score": 0,
            "summary": "Could not reach local Ollama instance.",
        }
