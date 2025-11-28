# AI Assistant Feature - Setup & Usage Guide

## Overview

The AI Assistant allows users to interact with their datasets using natural language. It leverages Google's Gemini AI to suggest and apply data transformations, feature engineering, and even train machine learning models.

## Features

- 🤖 Natural language interface for dataset operations
- 🔒 Privacy-conscious: requires explicit consent to send data samples
- 📊 Supports multiple action types: imputation, encoding, scaling, feature engineering, model training
- ✅ Preview suggestions before applying
- 📈 Generates new reports after applying transformations

## Setup

### 1. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

This will install the `google-genai` package along with scikit-learn for ML operations.

### 2. API Key (Already Configured)

The Gemini API key is already configured in `backend/app/llm_client.py`:

```python
GEMINI_API_KEY = "AIzaSyDUrDTxPSTN8QZaeu0m1afauTN3pfs8L2I"
```

For production, move this to environment variables:

```bash
export GEMINI_API_KEY="your-key-here"
```

### 3. Restart Services

After installing dependencies, restart Docker services:

```bash
docker-compose down
docker-compose up -d --build
```

Or if running locally:

```bash
# In backend terminal
python -m app.main

# In worker terminal
celery -A app.worker.tasks worker --loglevel=info
```

## Usage

### 1. Upload and Process Dataset

- Upload a CSV file through the web interface
- Wait for initial processing to complete

### 2. Open AI Assistant

- Click the "🤖 Ask AI Assistant" button on the job status page
- The assistant modal will open

### 3. Make a Request

Examples of what you can ask:

**Data Cleaning:**

- "Fill missing values with median for numeric columns"
- "Impute missing values with mean and drop columns with >50% missing data"
- "Handle missing values using mode for categorical columns"

**Feature Engineering:**

- "One-hot encode all categorical variables"
- "Scale all numeric features using standard scaling"
- "Encode categorical columns and scale numeric features"

**Model Training:**

- "Train a RandomForest classifier to predict [target_column]"
- "Build a classification model optimized for recall on target 'churn'"
- "Train a regression model to predict house prices"

**Combined Operations:**

- "Fill missing values, encode categories, scale features, and train a RandomForest classifier on target 'Survived'"
- "Prepare the dataset for classification: impute missing values, one-hot encode, and train a model"

### 4. Review Suggestions

The AI will return:

- Human-readable explanation of what it suggests
- List of structured actions it will perform
- JSON representation of the action pipeline

### 5. Apply Actions

- Check the consent box if you want to send sample rows (recommended for better suggestions)
- Click "Apply These Actions" to start processing
- The worker will apply all transformations and generate a new report
- Results appear in the "AI Assistant Results" section

## Action Types

The AI can suggest these action types:

| Action Type        | Description                  | Example Params                                                           |
| ------------------ | ---------------------------- | ------------------------------------------------------------------------ |
| `drop_columns`     | Remove specified columns     | `{"columns": ["id", "name"]}`                                            |
| `impute`           | Fill missing values          | `{"strategy": "median", "columns": ["age"]}`                             |
| `cast`             | Convert column type          | `{"column": "date", "dtype": "datetime"}`                                |
| `encode`           | Encode categorical variables | `{"columns": ["gender"], "method": "onehot"}`                            |
| `scale`            | Scale numeric features       | `{"columns": ["age", "salary"], "method": "standard"}`                   |
| `feature_engineer` | Custom feature creation      | `{"operation": "create age bins", "columns": ["age"]}`                   |
| `train_model`      | Train ML model               | `{"task": "classification", "target": "churn", "model": "RandomForest"}` |

## Privacy & Security

### Data Privacy

- By default, only dataset schema and summary statistics are sent to the AI
- Sample rows (max 20) are sent ONLY if you check the consent box
- No data is stored by the AI service

### Action Whitelisting

- Only predefined action types are allowed
- Server validates all actions before execution
- No arbitrary code execution from AI responses

### Rate Limiting

For production, consider:

- Rate limiting per user
- Quota tracking for API costs
- Logging all AI interactions

## Architecture

```
User Request → Frontend → Backend API (/api/v1/assistant)
                              ↓
                        Build Context (schema + stats + optional sample)
                              ↓
                        Call Gemini AI (llm_client.py)
                              ↓
                        Parse JSON Actions
                              ↓
                        Return to Frontend for Review
                              ↓
User Confirms → Apply Actions (/api/v1/assistant/apply)
                              ↓
                        Enqueue Celery Task (apply_ai_actions)
                              ↓
                        Worker Applies Actions (actions.py)
                              ↓
                        Generate New Report
                              ↓
                        Upload to MinIO
                              ↓
                        Update Job Status
```

## Files Added/Modified

### Backend

- `app/api/assistant.py` - API endpoints for AI assistant
- `app/llm_client.py` - Gemini AI integration
- `app/worker/actions.py` - Action executor for data transformations
- `app/worker/tasks.py` - Added `apply_ai_actions` Celery task
- `app/main.py` - Registered assistant router
- `requirements.txt` - Added `google-genai`

### Frontend

- `src/api/assistant.ts` - API client functions
- `src/components/AssistantChat.tsx` - AI assistant UI modal
- `src/features/Home/UploadJob/Uploadstatus.tsx` - Added assistant button and results display
- `src/hooks/useJobStatus.ts` - Updated type to include `ai_result`

## Troubleshooting

### AI Not Responding

- Check if `google-genai` is installed: `pip list | grep genai`
- Verify API key is valid
- Check backend logs for errors

### Actions Failing

- Check worker logs: `docker-compose logs worker`
- Verify action structure matches expected schema
- Check if columns referenced in actions exist in dataset

### Model Training Errors

- Ensure target column exists in dataset
- Verify sufficient numeric features available
- Check for data quality issues (NaN, infinite values)

## Next Steps

Potential enhancements:

1. Add conversation history (chat log)
2. Support for custom action types
3. Cost tracking and budgets per user
4. Model versioning and comparison
5. Advanced feature engineering templates
6. Integration with MLflow for experiment tracking

## Example Interactions

### Example 1: Basic Cleaning

**User:** "Handle missing values in numeric columns using median"

**AI Response:**

```json
{
  "explanation": "I'll impute all numeric columns with missing values using the median strategy.",
  "actions": [
    { "type": "impute", "params": { "strategy": "median", "columns": [] } }
  ]
}
```

### Example 2: Full Pipeline

**User:** "Prepare for classification on Survived: fill missing, encode, scale, train RandomForest"

**AI Response:**

```json
{
  "explanation": "I'll prepare the dataset for classification by imputing missing values, encoding categorical variables, scaling numeric features, and training a RandomForest classifier.",
  "actions": [
    { "type": "impute", "params": { "strategy": "median", "columns": [] } },
    {
      "type": "encode",
      "params": { "columns": ["Sex", "Embarked"], "method": "onehot" }
    },
    { "type": "scale", "params": { "columns": [], "method": "standard" } },
    {
      "type": "train_model",
      "params": {
        "task": "classification",
        "target": "Survived",
        "model": "RandomForest",
        "hyperparameters": { "n_estimators": 100 }
      }
    }
  ]
}
```

## Support

For issues or questions, check:

- Backend logs: `docker-compose logs backend`
- Worker logs: `docker-compose logs worker`
- Frontend console: Browser DevTools
