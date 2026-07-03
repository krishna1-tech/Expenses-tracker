"""
categorizer.py
Rule-based auto-categorization + anomaly detection (core Python logic).
"""

CATEGORY_RULES = {
    "Food":          ["swiggy", "zomato", "restaurant", "cafe", "dinner", "lunch",
                      "breakfast", "food", "pizza", "coffee", "starbucks", "dominos", "mcdonald"],
    "Transport":     ["uber", "ola", "petrol", "fuel", "bus", "train", "cab",
                      "auto", "metro", "rapido", "diesel"],
    "Shopping":      ["amazon", "flipkart", "myntra", "mall", "shopping", "ajio", "nykaa", "store"],
    "Bills":         ["electricity", "recharge", "wifi", "internet", "bill", "rent",
                      "broadband", "emi", "insurance"],
    "Entertainment": ["movie", "netflix", "spotify", "game", "bookmyshow", "prime", "hotstar", "pvr"],
    "Health":        ["medicine", "hospital", "doctor", "pharmacy", "clinic", "apollo", "medplus"],
}

UNUSUAL_MULTIPLIER = 1.8
MIN_HISTORY       = 2


def categorize(description: str) -> str:
    text = description.lower()
    for category, keywords in CATEGORY_RULES.items():
        if any(k in text for k in keywords):
            return category
    return "Other"


def is_unusual(amount: float, history: list) -> bool:
    if len(history) < MIN_HISTORY:
        return False
    avg = sum(history) / len(history)
    return amount > avg * UNUSUAL_MULTIPLIER
