# 🤖 Quick Start Guide - AI Assistant

## What Can the AI Assistant Do?

The AI Assistant helps you work with your datasets using plain English. No coding required!

### Common Tasks You Can Ask For:

#### 1. **Data Cleaning**

```
"Fill missing values with median"
"Remove columns with more than 50% missing data"
"Replace missing ages with mean value"
```

#### 2. **Data Transformation**

```
"Convert the date column to datetime format"
"One-hot encode all categorical variables"
"Scale numeric features using standard scaling"
```

#### 3. **Feature Engineering**

```
"Create age bins from the age column"
"Combine first name and last name into full name"
"Extract year from the date column"
```

#### 4. **Machine Learning**

```
"Train a RandomForest classifier to predict Survived"
"Build a regression model to predict house prices"
"Create a classification model optimized for recall"
```

#### 5. **Full Pipelines**

```
"Prepare my data for machine learning: clean missing values, encode categories, scale features, and train a model"

"I want to predict customer churn: fill missing values with median, one-hot encode gender and location, scale numeric columns, and train a RandomForest with 200 estimators"

"Get this dataset ready for classification: drop ID column, impute age with median, encode categorical variables, and train a logistic regression model"
```

## Step-by-Step Usage

### Step 1: Upload Your Dataset

1. Go to http://localhost:5176
2. Click "Upload CSV"
3. Select your dataset file
4. Wait for initial processing (takes 5-10 seconds)

### Step 2: Open AI Assistant

1. After processing completes, you'll see job status page
2. Click the **"🤖 Ask AI Assistant"** button (next to Download CSV)
3. A dialog will open

### Step 3: Make Your Request

1. Type what you want to do in the text box
   - Example: "Fill missing values and train a classifier on Survived column"
2. (Optional) Check the consent box to send sample data for better suggestions
   - This helps the AI understand your data structure
   - Only 20 rows are sent, never your full dataset
3. Click **"Ask AI Assistant"**

### Step 4: Review Suggestions

The AI will show you:

- **Explanation**: What it plans to do in plain English
- **Action Chips**: Visual tags for each step
- **JSON Actions**: Technical details (you can ignore this)

### Step 5: Apply or Adjust

- **If you like the suggestion**: Click **"Apply These Actions"**
- **If not**: Click "Try Different Request" and rephrase your question

### Step 6: Wait for Results

- A message will confirm actions are being applied
- The dialog closes automatically
- Wait 10-30 seconds for processing

### Step 7: View Results

- A green "🤖 AI Assistant Results" box appears
- Shows how many actions were applied
- Two buttons:
  - **View AI Report**: See the new analysis report
  - **Download AI-Processed CSV**: Get the transformed dataset

## Example Scenario: Titanic Dataset

### Initial Request

**You ask:** "Prepare the Titanic dataset for predicting survival: handle missing values, encode gender, and train a model"

### AI Suggests

```
Explanation:
I'll prepare the dataset for classification by:
1. Imputing missing numeric values with median
2. One-hot encoding the Sex column
3. Training a RandomForest classifier on the Survived target

Actions:
• impute (median for numeric columns)
• encode (one-hot for Sex)
• train_model (RandomForest on Survived)
```

### You Apply

Click "Apply These Actions"

### Result

After 20 seconds:

- New report shows transformed data
- CSV with encoded columns available
- Model trained with accuracy score shown in logs

## Tips for Better Results

### ✅ DO:

- Be specific about column names if you know them
- Mention the target variable for ML tasks
- Use simple, clear language
- Check the consent box for better context

### ❌ DON'T:

- Ask for multiple unrelated tasks at once
- Use technical jargon unnecessarily
- Expect it to understand domain-specific terms without context

## Common Questions

### Q: What if the AI makes a mistake?

**A:** Review the suggestions before clicking Apply. You can always try rephrasing your request.

### Q: Will it delete my original data?

**A:** No! Your original data is safe. The AI creates new versions with transformations.

### Q: How much does it cost?

**A:** The Gemini API has a free tier. For this project, typical usage is well within free limits.

### Q: Is my data private?

**A:** Yes. Only schema/summary stats are sent by default. Sample rows require your explicit consent.

### Q: Can I undo actions?

**A:** Not yet, but your original data is preserved. You can always re-upload to start fresh.

## Action Reference

| What You Want        | What to Ask                                 | What Happens                 |
| -------------------- | ------------------------------------------- | ---------------------------- |
| Remove columns       | "Drop the ID and Name columns"              | Columns deleted from dataset |
| Fill missing numbers | "Fill missing values with median"           | NaN values replaced          |
| Fill missing text    | "Replace missing categories with 'unknown'" | Empty strings filled         |
| Change data type     | "Convert age to integer"                    | Type casting applied         |
| Encode categories    | "One-hot encode gender and location"        | New binary columns created   |
| Scale numbers        | "Normalize all numeric features"            | Values scaled to 0-1         |
| Train model          | "Train RandomForest on target"              | Model built and scored       |

## Troubleshooting

### "AI assistant encountered an error"

- Check that dataset has been fully processed first
- Try simpler request
- Ensure column names are correct

### "Action type not allowed"

- You requested something not in the whitelist
- Rephrase using standard data operations

### "Job not found"

- Wait for initial processing to complete
- Refresh the page

### Processing takes too long

- Large datasets (>100k rows) may take 1-2 minutes
- Check worker logs: `docker-compose logs worker`

## Need Help?

1. **Check the logs**: Look at browser console for frontend errors
2. **Review suggestions carefully**: Make sure they match your intent
3. **Try rephrasing**: AI works best with clear, specific requests
4. **Read AI_ASSISTANT_README.md**: For technical details

## Fun Experiments to Try

### Beginner

1. "Show me which columns have missing data and fill them with zeros"
2. "Remove any duplicate rows"
3. "Convert all text columns to lowercase"

### Intermediate

1. "Prepare for classification: clean, encode, scale, and train"
2. "Create a model with 90% recall on the positive class"
3. "Handle missing values intelligently based on data types"

### Advanced

1. "Build an ensemble model with optimized hyperparameters for my target column"
2. "Engineer features from the datetime column and train a regression model"
3. "Apply SMOTE for class imbalance and train with cross-validation"

---

**Ready to try?** Upload a dataset and click that 🤖 button!
