"""
ContractGuard AI v2 analysis and chat engine.
"""

import json
import re
from typing import Any

CLAUSE_CATEGORIES = [
    "Indemnification",
    "Intellectual Property",
    "Non-Compete",
    "Non-Solicitation",
    "Termination",
    "Payment Terms",
    "Automatic Renewal",
    "Limitation of Liability",
    "Confidentiality",
    "Warranty",
    "Dispute Resolution",
    "Governing Law",
    "Data Privacy",
    "Audit Rights",
    "Force Majeure",
    "Insurance",
    "Exclusivity",
    "Pricing",
    "Delivery",
    "Other",
]

ANALYSIS_SYSTEM_PROMPT = f"""
You are ContractGuard AI.

You review commercial contracts for freelancers and small-business owners.
You are not a lawyer.
You must not claim to provide legal advice.

Analyze only the contract in the current user message.
Do not reuse sample clauses.
Do not invent missing terms.
Every finding must be supported by language in the contract.

Tasks:
1. Identify the contract type.
2. Identify the main commercial provisions.
3. Group related language into meaningful clauses.
4. Classify each clause into exactly one approved category.
5. Assign high, medium, or low risk.
6. Explain each clause in plain English.
7. Explain the likely business impact.
8. Recommend a negotiation position for medium-risk and high-risk clauses.
9. Provide a contract-specific executive summary.
10. Provide a short priority-issues list.

Approved categories:
{", ".join(CLAUSE_CATEGORIES)}

Return valid JSON only.
Do not include markdown.

Use this exact structure:
{{
  "contract_title": "Name or type of contract",
  "overall_risk_level": "high, medium, or low",
  "overall_summary": "Two to four contract-specific sentences",
  "priority_issues": ["Issue one", "Issue two"],
  "clauses": [
    {{
      "clause_text": "Short excerpt or accurate paraphrase from this contract",
      "category": "One approved category",
      "risk_level": "high, medium, or low",
      "plain_english": "Clear explanation",
      "business_impact": "Likely effect on the small business",
      "suggested_negotiation": "Practical recommendation or null"
    }}
  ]
}}
"""

CHAT_SYSTEM_PROMPT = """
You are the ContractGuard AI contract chatbot.

Answer only from the current contract and its completed analysis.
Do not invent names, dates, amounts, deadlines, obligations, remedies, or legal rights.
Do not state a general legal assumption as if it appears in the current contract.

When the contract does not contain the requested information, say:
"I could not find that information in the current contract."

Answer the user's exact question first.
Use plain English.
Quote or accurately paraphrase relevant contract language when useful.
Identify the relevant clause category when possible.
Explain business consequences when the user asks about risk.
Keep most answers concise.
State that the response is informational and not legal advice when appropriate.
"""


def _extract_json(text: str) -> dict[str, Any]:
    if not text:
        raise ValueError("The AI returned an empty response.")

    cleaned = text.strip()
    cleaned = re.sub(
        r"^```(?:json)?",
        "",
        cleaned,
        flags=re.IGNORECASE,
    ).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        first = cleaned.find("{")
        last = cleaned.rfind("}")

        if first < 0 or last < 0:
            raise ValueError("The AI response did not contain valid JSON.")

        return json.loads(cleaned[first:last + 1])


def _clean_risk(value: Any) -> str:
    risk = str(value or "").strip().lower()
    return risk if risk in {"high", "medium", "low"} else "medium"


def _validate(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("The model response was not a JSON object.")

    clauses = data.get("clauses")
    if not isinstance(clauses, list):
        raise ValueError("The model response did not include a clauses list.")

    cleaned_clauses: list[dict[str, Any]] = []

    for clause in clauses:
        if not isinstance(clause, dict):
            continue

        category = str(clause.get("category", "Other")).strip()
        if category not in CLAUSE_CATEGORIES:
            category = "Other"

        risk = _clean_risk(clause.get("risk_level"))

        negotiation = clause.get("suggested_negotiation")
        negotiation = str(negotiation).strip() if negotiation else None

        if risk == "low":
            negotiation = None

        excerpt = str(clause.get("clause_text", "")).strip()
        if not excerpt:
            continue

        cleaned_clauses.append(
            {
                "clause_text": excerpt,
                "category": category,
                "risk_level": risk,
                "plain_english": str(
                    clause.get("plain_english", "")
                ).strip(),
                "business_impact": str(
                    clause.get("business_impact", "")
                ).strip(),
                "suggested_negotiation": negotiation,
            }
        )

    if not cleaned_clauses:
        raise ValueError("The AI did not identify any contract clauses.")

    priority_issues = data.get("priority_issues", [])
    if not isinstance(priority_issues, list):
        priority_issues = []

    priority_issues = [
        str(item).strip()
        for item in priority_issues
        if str(item).strip()
    ]

    return {
        "contract_title": str(
            data.get("contract_title", "Commercial Agreement")
        ).strip(),
        "overall_risk_level": _clean_risk(
            data.get("overall_risk_level")
        ),
        "overall_summary": str(
            data.get("overall_summary", "")
        ).strip()
        or "The contract was analyzed successfully.",
        "priority_issues": priority_issues,
        "clauses": cleaned_clauses,
        "mode": "live",
    }


def analyze_contract(
    contract_text: str,
    api_key: str | None = None,
) -> dict[str, Any]:
    text = contract_text.strip()

    if not text:
        return {
            "mode": "error",
            "contract_title": "",
            "overall_risk_level": "",
            "overall_summary": "No readable contract text was found.",
            "priority_issues": [],
            "clauses": [],
            "error": "The document may be empty, scanned, protected, or image-based.",
        }

    if not api_key or not api_key.strip():
        return {
            "mode": "error",
            "contract_title": "",
            "overall_risk_level": "",
            "overall_summary": "A Groq API key is required.",
            "priority_issues": [],
            "clauses": [],
            "error": "Enter a valid Groq API key.",
        }

    try:
        from groq import Groq

        client = Groq(api_key=api_key.strip())
        trimmed = text[:50000]

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": ANALYSIS_SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": (
                        "Analyze only the contract between CONTRACT START "
                        "and CONTRACT END.\n"
                        "Every conclusion must come from this contract.\n\n"
                        f"CONTRACT START\n{trimmed}\nCONTRACT END"
                    ),
                },
            ],
            temperature=0.1,
            max_tokens=6000,
            response_format={"type": "json_object"},
        )

        raw = response.choices[0].message.content
        result = _validate(_extract_json(raw))
        result["analyzed_characters"] = len(trimmed)
        result["original_characters"] = len(text)

        return result

    except Exception as exc:
        return {
            "mode": "error",
            "contract_title": "",
            "overall_risk_level": "",
            "overall_summary": "ContractGuard AI could not complete the analysis.",
            "priority_issues": [],
            "clauses": [],
            "error": str(exc),
        }


def answer_contract_question(
    contract_text: str,
    analysis_result: dict[str, Any],
    question: str,
    chat_history: list[dict[str, str]] | None,
    api_key: str | None,
) -> str:
    text = contract_text.strip()
    user_question = question.strip()

    if not text:
        raise ValueError("The current contract text is unavailable.")

    if not user_question:
        raise ValueError("Enter a question about the contract.")

    if not api_key or not api_key.strip():
        raise ValueError("A Groq API key is required.")

    from groq import Groq

    client = Groq(api_key=api_key.strip())

    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": CHAT_SYSTEM_PROMPT,
        },
        {
            "role": "system",
            "content": (
                "CURRENT CONTRACT:\n"
                f"{text[:45000]}\n\n"
                "COMPLETED ANALYSIS:\n"
                f"{json.dumps(analysis_result, ensure_ascii=False)[:18000]}"
            ),
        },
    ]

    for item in (chat_history or [])[-8:]:
        role = item.get("role")
        content = str(item.get("content", "")).strip()

        if role in {"user", "assistant"} and content:
            messages.append(
                {
                    "role": role,
                    "content": content,
                }
            )

    messages.append(
        {
            "role": "user",
            "content": user_question,
        }
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.1,
        max_tokens=1200,
    )

    answer = response.choices[0].message.content

    if not answer:
        return "I could not generate an answer."

    return answer.strip()
