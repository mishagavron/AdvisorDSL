"""
LLM client for converting natural language to AdvisorDSL.
"""

import json
import re
from pathlib import Path
from typing import Optional

from .semantic_layer import get_semantic_layer_prompt

# Base system prompt - semantic layer is injected dynamically
SYSTEM_PROMPT_BASE = """You are an assistant that converts natural language questions about financial advisory data into AdvisorDSL expressions.

Respond with ONLY valid AdvisorDSL. If the user asks to save/set a variable, include the assignment.
Output format: Return a JSON object with key "dsl" containing the DSL expression. No other text."""


def _build_system_prompt(base_path: Optional[Path] = None) -> str:
    """Build system prompt with semantic layer injected."""
    semantic_block = get_semantic_layer_prompt(base_path, max_clients=35)
    return f"""{SYSTEM_PROMPT_BASE}

{semantic_block}"""

FEW_SHOT_EXAMPLES = [
    ('What are the names of all clients?', 'CLIENT:*.ClientName()'),
    ('What clients have life insurance', 'CLIENT:*.POLICY:LifeInsurance.PolicyName()'),
    ('What is the total insurance value for Smith?', 'CLIENT:Smith.POLICY:*.CoverageAmountTotal()'),
    ('What is the household composition for client Smith?', 'CLIENT:Smith.HouseholdMembers()'),
    ('Household composition for James Smith', 'CLIENT:Smith.HouseholdMembers()'),
    ('Who are the household members for Jones?', 'CLIENT:Jones.HouseholdMembers()'),
    ('What is Smith\'s net worth?', 'CLIENT:Smith.NetWorth()'),
    ('Show me Smith\'s total net worth summed', 'CLIENT:Smith.NetWorth().Sum()'),
    ('Smith\'s income minus expenses', 'CLIENT:Smith.IncomeAmount().Sum() - CLIENT:Smith.ExpenseAmount().Sum()'),
    ('Net worth for Smith and Jones', '[CLIENT:Smith, CLIENT:Jones].NetWorth()'),
    ('Portfolio value for Sample clients', 'CLIENTSET:Sample.PortfolioValue()'),
    ('What are all clients who are older than 20?', 'CLIENT:*.Filter(Age > 20).ClientName()'),
    ('All clients age 65 or older net worth', 'CLIENT:*.Filter(Age >= 65).NetWorth()'),
    ('Conservative clients over 65', 'CLIENT:*.Filter(Age >= 65 AND RiskTolerance = "Conservative").NetWorth()'),
    ('Clients with retirement age 67 or less', 'CLIENT:*.Filter(RetirementAge <= 67).ClientName()'),
    ('Clients advised by A01', 'CLIENT:*.Filter(Advisor = "ADV:A01").NetWorth()'),
    ('Position values for all accounts across all clients', 'CLIENT:*.ACCOUNT:*.Holdings().PositionValue()'),
    ('Smith\'s 401k holdings position values', 'CLIENT:Smith.ACCOUNT:401k-Fidelity.Holdings().PositionValue()'),
    ('List positions in Smith\'s 401k', 'CLIENT:Smith.ACCOUNT:401k-Fidelity.Holdings().Symbols()'),
    ('Save Smith income as income variable', 'income = CLIENT:Smith.IncomeAmount().Sum()'),
    ('Months when Smith net worth above 500000', 'CLIENT:Smith.NetWorth().Where(Value >= 500000)'),
]


def nl_to_dsl(
    message: str,
    api_key: Optional[str] = None,
    model: str = "gpt-4o-mini",
    base_path: Optional[Path] = None,
) -> str:
    """
    Convert natural language to AdvisorDSL using OpenAI.
    Returns the DSL string or raises on error.
    base_path: Project root for loading taxonomy (default: parent of api/)
    """
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("openai package required. Install with: pip install openai")

    client = OpenAI(api_key=api_key)
    system_prompt = _build_system_prompt(base_path)

    user_content = f"User question: {message}\n\nReturn JSON: {{\"dsl\": \"...\"}}"

    messages = [
        {"role": "system", "content": system_prompt},
    ]
    for nl, dsl in FEW_SHOT_EXAMPLES[:10]:
        messages.append({"role": "user", "content": f"User question: {nl}"})
        messages.append({"role": "assistant", "content": json.dumps({"dsl": dsl})})
    messages.append({"role": "user", "content": user_content})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.1,
    )
    text = response.choices[0].message.content.strip()

    # Parse JSON from response (handle markdown code blocks)
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    parsed = json.loads(text)
    dsl = parsed.get("dsl", "").strip()
    if not dsl:
        raise ValueError("LLM did not return valid DSL")
    return dsl
