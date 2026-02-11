import pandas as pd
from datetime import datetime

LEADS_CSV = "leads.csv"


def save_lead(email, industry, product_type, score, feedback):

    lead = {
        "timestamp": datetime.now(),
        "email": email,
        "industry": industry,
        "product_type": product_type,
        "score": score,
        "feedback": feedback
    }

    df = pd.DataFrame([lead])

    try:
        existing = pd.read_csv(LEADS_CSV)
        df = pd.concat([existing, df], ignore_index=True)
    except FileNotFoundError:
        pass

    df.to_csv(LEADS_CSV, index=False)
