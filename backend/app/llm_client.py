import os
import json
import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)

# Gemini API key - MUST be set in environment variable
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is required. Please set it in your .env file.")

def default_auto_prompt(context: Dict[str, Any]) -> str:
    """
    Compose a default instruction for the model when user provides no prompt.
    This enables auto-analyze mode.
    """
    return (
        "You are a data scientist assistant. The user gave no instructions — analyze the dataset context and "
        "return a JSON object with keys 'explanation' and 'actions'. 'explanation' should be a concise "
        "plain-language summary of what you will do. 'actions' should be an array of objects with 'type' and "
        "'params'. Allowed types: drop_columns, impute, cast, encode, scale, feature_engineer, train_model. "
        "Focus on minimal, safe, high-impact steps. Prefer imputation over dropping unless >80% missing. "
        "Suggest encoding for categorical variables and scaling for numeric features if appropriate. "
        "If a clear target column exists, suggest training a baseline model. Keep actions concise and practical."
    )

def call_llm_for_actions(prompt: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calls Gemini LLM and requests structured JSON output conforming to action schema.
    Returns: {"explanation": str, "actions": [{"type": str, "params": dict}]}
    """
    
    # System instructions for the LLM
    system_instruction = """You are a data scientist assistant. Analyze the dataset context and user request.
Return ONLY a JSON object with this exact structure:
{
  "explanation": "Human-readable explanation of what you suggest",
  "actions": [
    {"type": "action_type", "params": {...}}
  ]
}

Allowed action types:
- drop_columns: params: {"columns": ["col1", "col2"]}
- impute: params: {"strategy": "median|mean|mode|zero", "columns": ["col1"]}
- cast: params: {"column": "col1", "dtype": "int|float|str|datetime"}
- encode: params: {"columns": ["col1"], "method": "onehot|label"}
- scale: params: {"columns": ["col1"], "method": "standard|minmax"}
- feature_engineer: params: {"operation": "description", "columns": ["col1"]}
- train_model: params: {"task": "classification|regression", "target": "target_col", "model": "RandomForest|LogisticRegression|XGBoost", "hyperparameters": {}}

Return ONLY valid JSON. Do not include markdown code blocks or explanations outside the JSON."""

    # Build the prompt with context
    context_str = json.dumps(context, default=str, indent=2)
    
    full_prompt = f"""Dataset Context:
{context_str}

User Request: {prompt}

Analyze and return ONLY the JSON response following the schema."""

    try:
        # Use Gemini API with validation
        from google import genai
        from app.schemas.assistant_schema import AssistantResponseSchema
        
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=full_prompt,
            config={
                "temperature": 0.1,  # Lower temperature for more deterministic output
                "max_output_tokens": 2000,
                "system_instruction": system_instruction
            }
        )
        
        # Extract and parse JSON from response
        text = response.text.strip()
        
        # Remove markdown code blocks if present
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        # Parse JSON
        result = json.loads(text)
        
        # Validate with Pydantic schema (ensures only whitelisted actions)
        validated = AssistantResponseSchema.parse_obj(result)
        
        logger.info(f"LLM returned {len(validated.actions)} actions")
        return validated.dict()
        
    except Exception as e:
        # Fallback with safe mock response
        logger.error(f"LLM call error: {str(e)}")
        return {
            "explanation": f"AI assistant encountered an error: {str(e)}. Using safe default: Handle missing values intelligently based on data types.",
            "actions": [
                {"type": "impute", "params": {"strategy": "median", "columns": []}},
            ]
        }
