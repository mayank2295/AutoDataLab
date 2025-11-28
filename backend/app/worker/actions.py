"""
Executor that maps structured actions to real data pipeline operations.
"""
from typing import List, Dict, Any
import pandas as pd
from pathlib import Path
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.model_selection import train_test_split
import joblib

def apply_actions_to_dataframe(df: pd.DataFrame, actions: List[Dict[str, Any]]) -> tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Apply actions to dataframe and return modified df and execution log.
    """
    logs = []
    model_info = None
    
    for idx, action in enumerate(actions):
        typ = action.get("type")
        params = action.get("params", {})
        
        try:
            if typ == "drop_columns":
                cols = params.get("columns", [])
                existing_cols = [c for c in cols if c in df.columns]
                if existing_cols:
                    df = df.drop(columns=existing_cols)
                    logs.append(f"Dropped columns: {existing_cols}")
                    
            elif typ == "impute":
                strategy = params.get("strategy", "median")
                cols = params.get("columns", [])
                
                # If no columns specified, apply to all numeric columns with missing values
                if not cols:
                    cols = df.select_dtypes(include=['number']).columns[df.isnull().any()].tolist()
                
                for col in cols:
                    if col in df.columns and df[col].isnull().any():
                        if df[col].dtype.kind in 'biufc':  # numeric
                            if strategy == "median":
                                fill_val = df[col].median()
                            elif strategy == "mean":
                                fill_val = df[col].mean()
                            elif strategy == "mode":
                                fill_val = df[col].mode()[0] if not df[col].mode().empty else 0
                            elif strategy == "zero":
                                fill_val = 0
                            else:
                                fill_val = params.get("fill_value", 0)
                            df[col].fillna(fill_val, inplace=True)
                            logs.append(f"Imputed {col} with {strategy}: {fill_val}")
                        else:
                            fill_val = params.get("fill_value", "unknown")
                            df[col].fillna(fill_val, inplace=True)
                            logs.append(f"Imputed {col} (categorical) with: {fill_val}")
                            
            elif typ == "cast":
                col = params.get("column")
                dtype = params.get("dtype", "str")
                if col in df.columns:
                    try:
                        if dtype == "int":
                            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)
                        elif dtype == "float":
                            df[col] = pd.to_numeric(df[col], errors='coerce')
                        elif dtype == "datetime":
                            df[col] = pd.to_datetime(df[col], errors='coerce')
                        else:
                            df[col] = df[col].astype(str)
                        logs.append(f"Cast {col} to {dtype}")
                    except Exception as e:
                        logs.append(f"Failed to cast {col}: {str(e)}")
                        
            elif typ == "encode":
                cols = params.get("columns", [])
                method = params.get("method", "onehot")
                existing_cols = [c for c in cols if c in df.columns]
                
                if method == "onehot" and existing_cols:
                    df = pd.get_dummies(df, columns=existing_cols, dummy_na=False, drop_first=True)
                    logs.append(f"One-hot encoded: {existing_cols}")
                elif method == "label" and existing_cols:
                    for col in existing_cols:
                        df[col] = pd.Categorical(df[col]).codes
                    logs.append(f"Label encoded: {existing_cols}")
                    
            elif typ == "scale":
                cols = params.get("columns", [])
                method = params.get("method", "standard")
                
                # If no columns specified, scale all numeric columns
                if not cols:
                    cols = df.select_dtypes(include=['number']).columns.tolist()
                
                existing_cols = [c for c in cols if c in df.columns]
                if existing_cols:
                    if method == "standard":
                        scaler = StandardScaler()
                    else:
                        scaler = MinMaxScaler()
                    df[existing_cols] = scaler.fit_transform(df[existing_cols])
                    logs.append(f"Scaled {existing_cols} using {method}")
                    
            elif typ == "feature_engineer":
                operation = params.get("operation", "")
                cols = params.get("columns", [])
                logs.append(f"Feature engineering: {operation} on {cols}")
                # Custom feature engineering would go here
                
            elif typ == "train_model":
                task = params.get("task", "classification")
                target = params.get("target")
                model_name = params.get("model", "RandomForest")
                hyperparams = params.get("hyperparameters", {})
                
                if target and target in df.columns:
                    # Prepare data
                    X = df.drop(columns=[target])
                    y = df[target]
                    
                    # Only use numeric columns for X
                    X = X.select_dtypes(include=['number'])
                    
                    if len(X.columns) > 0 and len(y) > 0:
                        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
                        
                        # Select model
                        if task == "classification":
                            if model_name == "RandomForest":
                                model = RandomForestClassifier(**hyperparams) if hyperparams else RandomForestClassifier()
                            else:
                                model = LogisticRegression(**hyperparams) if hyperparams else LogisticRegression(max_iter=1000)
                        else:
                            if model_name == "RandomForest":
                                model = RandomForestRegressor(**hyperparams) if hyperparams else RandomForestRegressor()
                            else:
                                model = LinearRegression(**hyperparams) if hyperparams else LinearRegression()
                        
                        # Train model
                        model.fit(X_train, y_train)
                        score = model.score(X_test, y_test)
                        
                        model_info = {
                            "model_type": model_name,
                            "task": task,
                            "target": target,
                            "score": float(score),
                            "features": X.columns.tolist()
                        }
                        logs.append(f"Trained {model_name} for {task} on {target}, score: {score:.4f}")
                    else:
                        logs.append(f"Cannot train model: insufficient numeric features or empty target")
                else:
                    logs.append(f"Cannot train model: target column '{target}' not found")
                    
        except Exception as e:
            logs.append(f"Action {idx} ({typ}) failed: {str(e)}")
    
    return df, {"logs": logs, "model_info": model_info}
