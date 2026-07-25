import re


def detect_aadhaar_document(ocr_results):


    texts = [
        item["text"].lower()
        for item in ocr_results
    ]


    full_text = " ".join(texts)


    score = 0


    # Aadhaar keywords

    positive_keywords = [

        "aadhaar",
        "aadhar",
        "uidai",
        "unique identification",
        "government of india",
        "year of birth",
        "enrolment",
        "enrollment"

    ]


    for word in positive_keywords:

        if word in full_text:

            score += 1



    # Aadhaar number pattern

    aadhaar_match = re.search(
        r"\d{4}[\s.-]?\d{4}[\s.-]?\d{4}",
        full_text
    )


    if aadhaar_match:

        score += 3



    # Gender presence

    if re.search(
        r"\b(male|female)\b",
        full_text
    ):

        score += 1



    # Decision

    if score >= 3:

        return True, score


    return False, score