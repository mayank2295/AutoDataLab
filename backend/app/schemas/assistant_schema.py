"""
Pydantic schemas for validating LLM responses from the assistant.
Ensures only whitelisted action types and valid structures are accepted.
"""
from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Literal

# Allowed action types (whitelist)
ActionType = Literal["drop_columns", "impute", "cast", "encode", "scale", "feature_engineer", "train_model"]

class ActionSchema(BaseModel):
    """Schema for a single action in the assistant's action plan."""
    type: ActionType = Field(..., description="Type of action to perform")
    params: Dict[str, Any] = Field(default_factory=dict, description="Parameters for the action")
    
    @validator('params')
    def validate_params(cls, v, values):
        """Validate that params are sensible for the action type."""
        action_type = values.get('type')
        
        # Basic validation - can be extended
        if action_type == 'drop_columns' and 'columns' not in v:
            v['columns'] = []
        if action_type == 'impute' and 'strategy' not in v:
            v['strategy'] = 'median'
        if action_type == 'encode' and 'method' not in v:
            v['method'] = 'onehot'
        if action_type == 'scale' and 'method' not in v:
            v['method'] = 'standard'
            
        return v

class AssistantResponseSchema(BaseModel):
    """Schema for the complete LLM response from the assistant."""
    explanation: str = Field(..., min_length=10, description="Human-readable explanation of the action plan")
    actions: List[ActionSchema] = Field(..., min_items=0, description="List of actions to perform")
    
    @validator('actions')
    def validate_actions_list(cls, v):
        """Ensure actions list is reasonable."""
        if len(v) > 20:
            raise ValueError("Too many actions (max 20)")
        return v

    class Config:
        schema_extra = {
            "example": {
                "explanation": "I'll impute missing values with median, encode categorical columns, and train a RandomForest classifier.",
                "actions": [
                    {"type": "impute", "params": {"strategy": "median", "columns": ["age"]}},
                    {"type": "encode", "params": {"columns": ["gender"], "method": "onehot"}},
                    {"type": "train_model", "params": {"task": "classification", "target": "survived", "model": "RandomForest"}}
                ]
            }
        }
