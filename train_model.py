
import pandas as pd
import os
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# --------------------------------
# 1. Dataset Location
# --------------------------------

DATASET_PATH = "dataset/fake_job_postings.csv"

print("Loading dataset...")

if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}"
    )

df = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully!")
print("Total records:", len(df))
print("Columns:", df.columns.tolist())

# --------------------------------
# 2. Check Required Column
# --------------------------------

if "fraudulent" not in df.columns:
    raise ValueError(
        "Dataset must contain 'fraudulent' column."
    )

# --------------------------------
# 3. Prepare Job Description Text
# --------------------------------

text_columns = [
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits"
]

available_columns = [
    col for col in text_columns
    if col in df.columns
]

if not available_columns:
    raise ValueError("No required text columns found.")

df[available_columns] = (
    df[available_columns].fillna("")
)

df["job_text"] = (
    df[available_columns]
    .astype(str)
    .agg(" ".join, axis=1)
)

# Remove rows with empty job text
df = df[df["job_text"].str.strip() != ""]

X = df["job_text"]
y = df["fraudulent"]

# --------------------------------
# 4. Split Dataset
# --------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nDataset Split Completed!")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# --------------------------------
# 5. Create ML Pipeline
# --------------------------------

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            stop_words="english",
            max_features=50000,
            ngram_range=(1, 2),
            min_df=2
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
    )
])

# --------------------------------
# 6. Train Model
# --------------------------------

print("\nTraining Machine Learning Model...")

model.fit(X_train, y_train)

print("Model training completed successfully!")

# --------------------------------
# 7. Evaluate Model
# --------------------------------

print("\nEvaluating Machine Learning Model...")

predictions = model.predict(X_test)

accuracy = accuracy_score(
    y_test,
    predictions
)

print("\n========== MODEL PERFORMANCE ==========")

print(
    "Accuracy:",
    round(accuracy * 100, 2),
    "%"
)

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["Genuine Job", "Fake Job"],
        zero_division=0
    )
)

# --------------------------------
# 8. Confusion Matrix
# --------------------------------

cm = confusion_matrix(
    y_test,
    predictions,
    labels=[0, 1]
)

print("\nConfusion Matrix:")
print(cm)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=[
        "Genuine Job",
        "Fake Job"
    ]
)

display.plot(
    cmap="Blues",
    values_format="d"
)

plt.title(
    "AI-Based Job Scam Detection - Confusion Matrix"
)

plt.tight_layout()

# --------------------------------
# 9. Save Model and Confusion Matrix
# --------------------------------

os.makedirs("models", exist_ok=True)

joblib.dump(
    model,
    "models/job_scam_model.pkl"
)

plt.savefig(
    "models/confusion_matrix.png",
    dpi=300,
    bbox_inches="tight"
)

print("\nModel saved successfully!")
print("Model path: models/job_scam_model.pkl")

print(
    "Confusion Matrix saved: models/confusion_matrix.png"
)

plt.show()

print("\n========== PROJECT MODEL TRAINING COMPLETED ==========")
