
import joblib
import os

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "models",
    "job_scam_model.pkl"
)

model = None

if os.path.exists(MODEL_PATH):
    model = joblib.load(MODEL_PATH)


def predict_job(job_description):

    if model is None:
        raise FileNotFoundError(
            "Trained model not found. Run train_model.py first."
        )

    prediction = model.predict([job_description])[0]

    probabilities = model.predict_proba([job_description])[0]

    classes = list(model.classes_)
    fake_index = classes.index(1)

    fake_probability = probabilities[fake_index] * 100

    if prediction == 1:
        result = "Potentially Fake Job"
    else:
        result = "Likely Genuine Job"

    return result, round(fake_probability, 2)
