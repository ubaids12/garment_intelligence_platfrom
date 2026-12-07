
import re


# Garment attribute keywords
ATTRIBUTE_KEYWORDS = {

    "fit": [
        "tight", "loose", "fitting", "fit", "oversized",
        "slim", "baggy", "small", "large", "short",
        "long", "sleeves", "waist", "shoulders"
    ],

    "fabric": [
        "cotton", "polyester", "silk", "denim", "wool",
        "linen", "fabric", "material", "texture",
        "soft", "rough", "smooth", "breathable",
        "lightweight", "heavy", "excellent"
    ],

    "comfort": [
        "comfortable", "uncomfortable", "comfort",
        "itchy", "scratchy", "breathable", "cozy",
        "easy", "wearable", "irritating"
    ],

    "design": [
        "design", "style", "colour", "color", "pattern",
        "print", "beautiful", "attractive", "look",
        "appearance", "fashionable", "neckline"
    ]
}


def extract_attributes(text):

    if not isinstance(text, str) or not text.strip():
        return {}

    text = text.lower()

    extracted_attributes = {}

    for attribute, keywords in ATTRIBUTE_KEYWORDS.items():

        matched_keywords = []

        for keyword in keywords:

            # Match complete words or phrases
            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, text):
                matched_keywords.append(keyword)

        if matched_keywords:
            extracted_attributes[attribute] = matched_keywords

    return extracted_attributes
