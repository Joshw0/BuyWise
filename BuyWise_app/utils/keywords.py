import re

def extract_keywords(product_name):
    """Extract meaningful keywords from product name"""
    if not product_name:
        return []

    # Lowercase, remove special chars
    text = product_name.lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)

    # Split words
    words = text.split()

    # Remove stopwords (common words that don't matter)
    stopwords = {"for", "with", "and", "the", "a", "of", "in", "on", "new"}
    keywords = [w for w in words if w not in stopwords and len(w) > 1]

    return keywords