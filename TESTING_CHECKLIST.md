# ✅ AI Assistant - Testing Checklist

## Pre-Flight Checks

### System Status

- [ ] All Docker containers running: `docker-compose ps`
  - [ ] backend (Up 4+ minutes)
  - [ ] worker (Up 4+ minutes)
  - [ ] postgres (Up)
  - [ ] redis (Up)
  - [ ] minio (Up)
- [ ] Backend API responds: `curl http://localhost:8000/`
- [ ] Frontend accessible: http://localhost:5176
- [ ] No TypeScript errors: Check VS Code Problems panel

### Dependencies Installed

- [ ] Backend has `google-genai`: `docker-compose exec backend pip list | grep genai`
- [ ] Worker has `google-genai`: `docker-compose exec worker pip list | grep genai`
- [ ] Worker has `scikit-learn`: `docker-compose exec worker pip list | grep scikit`

---

## Test Suite 1: Basic AI Assistant Flow

### Test 1.1: Open AI Assistant

**Steps:**

1. Go to http://localhost:5176
2. Upload a sample CSV (e.g., Titanic dataset)
3. Wait for processing to complete
4. Click "🤖 Ask AI Assistant" button

**Expected Results:**

- [x] Modal dialog opens
- [x] Text input field visible
- [x] Consent checkbox visible
- [x] "Ask AI Assistant" button enabled

### Test 1.2: Simple Request (No Consent)

**Steps:**

1. Type: "Fill missing values with median"
2. Leave consent checkbox UNCHECKED
3. Click "Ask AI Assistant"

**Expected Results:**

- [x] Loading indicator appears
- [x] AI response received within 3-5 seconds
- [x] Explanation text displayed
- [x] Action chips visible (e.g., "impute")
- [x] JSON actions preview shown
- [x] "Apply These Actions" button appears

### Test 1.3: Request with Consent

**Steps:**

1. Type: "One-hot encode categorical columns"
2. CHECK the consent checkbox
3. Click "Ask AI Assistant"

**Expected Results:**

- [x] Request includes sample rows (check network tab)
- [x] More specific suggestions returned
- [x] Action includes specific column names if available

### Test 1.4: Apply Actions

**Steps:**

1. After getting suggestions, click "Apply These Actions"
2. Modal closes
3. Watch job status page

**Expected Results:**

- [x] Success alert appears
- [x] Modal closes automatically
- [x] Job status updates to "running" within 2 seconds
- [x] Logs show "Applying AI assistant actions"
- [x] After 10-30 seconds, status changes to "done"
- [x] Green "🤖 AI Assistant Results" box appears
- [x] "View AI Report" button visible
- [x] "Download AI-Processed CSV" button visible

---

## Test Suite 2: Different Action Types

### Test 2.1: Data Cleaning

**Prompts to test:**

- [ ] "Fill missing values with median"
- [ ] "Fill missing values with mean"
- [ ] "Replace missing values with zero"
- [ ] "Drop columns with more than 50% missing data"

**Check:**

- [ ] Impute actions generated
- [ ] Strategy matches request (median/mean/zero)
- [ ] Transformed CSV has no NaN in specified columns

### Test 2.2: Encoding

**Prompts to test:**

- [ ] "One-hot encode all categorical variables"
- [ ] "Label encode the gender column"
- [ ] "Encode categorical features"

**Check:**

- [ ] Encode actions with correct method (onehot/label)
- [ ] New columns created in output CSV (for one-hot)
- [ ] Original categorical columns removed/transformed

### Test 2.3: Scaling

**Prompts to test:**

- [ ] "Scale all numeric features"
- [ ] "Normalize numeric columns using standard scaling"
- [ ] "Apply min-max scaling to age and salary"

**Check:**

- [ ] Scale actions with correct method
- [ ] Values in output CSV are scaled (mean~0, std~1 for standard)
- [ ] Values in range [0,1] for minmax

### Test 2.4: Model Training

**Prompts to test:**

- [ ] "Train a RandomForest classifier on target Survived"
- [ ] "Build a classification model to predict churn"
- [ ] "Train a regression model"

**Check:**

- [ ] train_model action with correct task type
- [ ] Model info appears in logs
- [ ] Score displayed (accuracy/R²)
- [ ] Feature list shown

---

## Test Suite 3: Complex Pipelines

### Test 3.1: Full ML Pipeline

**Prompt:**

```
Prepare for classification: fill missing values with median,
one-hot encode categorical variables, scale numeric features,
and train a RandomForest classifier
```

**Expected Actions:**

- [ ] impute (strategy: median)
- [ ] encode (method: onehot)
- [ ] scale (method: standard)
- [ ] train_model (task: classification, model: RandomForest)

**Expected Results:**

- [ ] All actions execute in order
- [ ] Transformed dataset has encoded features
- [ ] Model trained successfully
- [ ] Score reported in logs

### Test 3.2: Custom Target Column

**Prompt:**

```
Train a model to predict house_price:
handle missing values, encode categories, and use RandomForest
```

**Expected:**

- [ ] Actions include target: "house_price"
- [ ] Model uses house_price as target variable
- [ ] Error if house_price column doesn't exist

---

## Test Suite 4: Error Handling

### Test 4.1: Invalid Action Type

**Prompt:**

```
Delete all data and format hard drive
```

**Expected:**

- [ ] AI might suggest drop_columns
- [ ] Server rejects dangerous actions
- [ ] "Action type not allowed" error if AI hallucinates

### Test 4.2: Missing Target Column

**Prompt:**

```
Train a model on target 'nonexistent_column'
```

**Expected:**

- [ ] Worker handles gracefully
- [ ] Error logged: "target column not found"
- [ ] Job status shows "failed" or "done" with error message

### Test 4.3: Empty Dataset After Actions

**Prompt:**

```
Drop all columns
```

**Expected:**

- [ ] Actions might drop columns
- [ ] Subsequent operations handle empty DataFrame
- [ ] Error logged if profile report fails

### Test 4.4: AI API Failure

**Test by temporarily breaking API key:**

1. Edit `backend/app/llm_client.py`
2. Change API key to invalid value
3. Try making request

**Expected:**

- [ ] Fallback mock response returned
- [ ] Error message: "AI assistant encountered an error"
- [ ] User can still see generic suggestions

---

## Test Suite 5: User Experience

### Test 5.1: Progress Indicators

**Check:**

- [ ] "Thinking..." appears while AI processing
- [ ] "Apply These Actions" shows loading state
- [ ] Job status progress bar updates
- [ ] Logs appear in real-time

### Test 5.2: Multiple Requests

**Steps:**

1. Get AI suggestions
2. Click "Try Different Request"
3. Enter new prompt
4. Get new suggestions

**Expected:**

- [ ] Previous suggestions cleared
- [ ] New suggestions appear
- [ ] Can iterate multiple times

### Test 5.3: Close and Reopen

**Steps:**

1. Open assistant
2. Get suggestions
3. Close modal (without applying)
4. Reopen assistant

**Expected:**

- [ ] Modal resets to initial state
- [ ] Previous suggestions not visible
- [ ] Can make fresh request

---

## Test Suite 6: Integration Tests

### Test 6.1: Multiple Datasets

**Steps:**

1. Upload dataset A → Process → Use AI
2. Upload dataset B → Process → Use AI
3. Check both jobs

**Expected:**

- [ ] Each job has independent AI results
- [ ] AI results don't mix between jobs
- [ ] Reports stored separately in MinIO

### Test 6.2: Concurrent Requests

**Steps:**

1. Open two browser tabs
2. Upload datasets in both
3. Use AI assistant in both simultaneously

**Expected:**

- [ ] Both process without interference
- [ ] Worker handles parallel tasks
- [ ] Results appear in correct tabs

### Test 6.3: Original vs AI Reports

**Verify:**

- [ ] Original report accessible: Click "Show Report"
- [ ] AI report accessible: Click "View AI Report"
- [ ] Both reports display correctly
- [ ] Both CSVs downloadable
- [ ] AI CSV shows transformations

---

## Test Suite 7: Performance

### Test 7.1: Small Dataset (< 1000 rows)

**Expected Time:**

- [ ] AI suggestions: < 5 seconds
- [ ] Actions applied: < 10 seconds
- [ ] Total workflow: < 20 seconds

### Test 7.2: Medium Dataset (1K - 10K rows)

**Expected Time:**

- [ ] AI suggestions: < 5 seconds
- [ ] Actions applied: 10-30 seconds
- [ ] Total workflow: < 40 seconds

### Test 7.3: Large Dataset (> 10K rows)

**Expected Time:**

- [ ] AI suggestions: < 5 seconds (only schema sent)
- [ ] Actions applied: 30-120 seconds
- [ ] Worker doesn't crash

---

## Test Suite 8: Edge Cases

### Test 8.1: Dataset with All Missing Values

**Dataset:** CSV with many NaN columns

**Expected:**

- [ ] AI suggests imputation
- [ ] Imputation succeeds or logs error
- [ ] No infinite loops or crashes

### Test 8.2: Dataset with No Numeric Columns

**Dataset:** All text columns

**Expected:**

- [ ] AI suggests encoding
- [ ] Scaling actions skipped or error handled
- [ ] Model training handled gracefully

### Test 8.3: Very Long Prompt

**Prompt:** > 500 words

**Expected:**

- [ ] Request doesn't timeout
- [ ] AI processes or returns error
- [ ] No backend crash

### Test 8.4: Special Characters in Column Names

**Dataset:** Columns with spaces, dots, special chars

**Expected:**

- [ ] Actions reference columns correctly
- [ ] pandas handles column names
- [ ] No syntax errors

---

## Test Suite 9: Security

### Test 9.1: Data Privacy

**Verify:**

- [ ] Without consent: Only schema in network request
- [ ] With consent: Max 20 rows in request
- [ ] API key not exposed in frontend
- [ ] Sample data not logged to console

### Test 9.2: Action Validation

**Try:**

- [ ] Manually send action type: "execute_code"
- [ ] Manually send action type: "delete_database"

**Expected:**

- [ ] Backend rejects with 400 error
- [ ] "Action type not allowed" message
- [ ] No code execution

### Test 9.3: CORS Protection

**Try:**

- [ ] Call API from different origin (e.g., curl from another machine)

**Expected:**

- [ ] CORS error if not localhost:5173-5176
- [ ] Request blocked by browser

---

## Test Suite 10: Documentation

### Test 10.1: README Files

- [ ] AI_ASSISTANT_README.md is clear and accurate
- [ ] QUICK_START_AI.md examples work
- [ ] ARCHITECTURE.md diagrams match reality
- [ ] IMPLEMENTATION_SUMMARY.md is complete

### Test 10.2: Code Comments

- [ ] llm_client.py has clear docstrings
- [ ] actions.py documents each action type
- [ ] assistant.py explains API contract

---

## Regression Tests (Run After Any Changes)

### Quick Smoke Test (5 minutes)

1. [ ] Upload CSV
2. [ ] Click AI assistant
3. [ ] Get suggestions
4. [ ] Apply actions
5. [ ] View AI report

### Full Regression (30 minutes)

- [ ] All Test Suite 1 tests pass
- [ ] All Test Suite 2 tests pass
- [ ] At least 2 complex pipelines (Test Suite 3)
- [ ] All error handling tests (Test Suite 4)

---

## Production Readiness Checklist

### Security

- [ ] Move API key to environment variable
- [ ] Implement rate limiting
- [ ] Add request size limits
- [ ] Enable HTTPS in production

### Monitoring

- [ ] Log all AI requests
- [ ] Track AI costs per user
- [ ] Monitor worker queue length
- [ ] Alert on failure rates > 5%

### Performance

- [ ] Profile memory usage under load
- [ ] Test with 100+ concurrent users
- [ ] Implement caching for common requests
- [ ] Add CDN for frontend assets

### Data

- [ ] Backup job history
- [ ] Implement data retention policy
- [ ] Add data export feature
- [ ] GDPR compliance checks

---

## Test Results Log

**Test Date:** ******\_******

**Tester:** ******\_******

### Summary

- Tests Run: \_\_\_\_ / 50+
- Tests Passed: \_\_\_\_
- Tests Failed: \_\_\_\_
- Blockers: \_\_\_\_

### Critical Issues Found

1. ***
2. ***
3. ***

### Notes

---

---

---

---

## Automated Testing Commands

```powershell
# Start all services
cd c:\Users\mayan\OneDrive\Desktop\Major_project
docker-compose up -d

# Check service health
docker-compose ps

# View backend logs
docker-compose logs backend --tail=50

# View worker logs
docker-compose logs worker --tail=50

# Test backend API
curl http://localhost:8000/

# Check frontend
# Open browser: http://localhost:5176

# Run frontend build
cd project-frontend
npm run build

# Check for TypeScript errors
# VS Code: Ctrl+Shift+M (Problems panel)

# Restart services after code changes
docker-compose restart backend worker
```

---

**Status:** ✅ Ready for Testing  
**Last Updated:** November 28, 2025
