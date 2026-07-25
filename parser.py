import re


def parse_aadhaar_details(layout_blocks):

    details = {
        "Name": None,
        "DOB": None,
        "Gender": None,
        "Aadhaar Number": None
    }

    # ---------------------------------------
    # OCR blocks are already sorted by
    # layout_analyzer.py
    # ---------------------------------------

    filtered_blocks = [
        block
        for block in layout_blocks
        if block["confidence"] >= 0.30
    ]

    texts = [
        block["text"].strip()
        for block in filtered_blocks
    ]

    raw_text = " ".join(
        block["text"]
        for block in layout_blocks
    )

    # =====================================================
    # Aadhaar Number
    # =====================================================

    blacklist = [
        "enrolment",
        "enrollment",
        "vid",
        "virtual",
        "eid"
    ]

    for block in filtered_blocks:

        text = block["text"]

        lower = text.lower()

        if any(word in lower for word in blacklist):
            continue

        digits = re.sub(r"\D", "", text)

        if len(digits) >= 12:

            digits = digits[:12]

            details["Aadhaar Number"] = (
                digits[:4]
                + " "
                + digits[4:8]
                + " "
                + digits[8:12]
            )

            break

    # =====================================================
    # DOB / Year of Birth
    # =====================================================

    dob_y = None

    for block in filtered_blocks:

        text = block["text"]

        match = re.search(
            r"\d{2}[./-]\d{2}[./-]\d{4}",
            text
        )

        if match:

            details["DOB"] = (
                match.group()
                .replace("/", "-")
                .replace(".", "-")
            )

            dob_y = block["y"]

            break

    if details["DOB"] is None:

        for i, block in enumerate(filtered_blocks):

            lower = block["text"].lower()

            if (
                "year" in lower
                or "birth" in lower
                or "yob" in lower
            ):

                for nxt in filtered_blocks[i:i+3]:

                    year = re.search(
                        r"\b(19|20)\d{2}\b",
                        nxt["text"]
                    )

                    if year:

                        details["DOB"] = year.group()

                        dob_y = nxt["y"]

                        break

                if details["DOB"] is not None:
                    break

    # =====================================================
    # Gender
    # =====================================================

    gender = re.search(

        r"\b(MALE|FE[\s\-]*MALE|TRANS[\s\-]*GENDER)\b",

        raw_text,

        re.IGNORECASE

    )

    if gender:

        g = gender.group().lower()

        if "fe" in g:

            details["Gender"] = "Female"

        elif "trans" in g:

            details["Gender"] = "Transgender"

        else:

            details["Gender"] = "Male"

    # =====================================================
    # Name
    # =====================================================

    def valid_name(text):

        clean = re.sub(
            r"[^A-Za-z\s]",
            "",
            text
        ).strip()

        if len(clean) < 3:
            return False

        if len(clean.split()) < 2:
            return False

        ignore = [

            "government",
            "india",
            "aadhaar",
            "aadhar",
            "uidai",
            "authority",
            "unique",
            "identification",
            "year",
            "birth",
            "male",
            "female",
            "transgender",
            "dob",
            "vid",
            "enrolment",
            "enrollment",
            "virtual",
            "identity"

        ]

        lower = clean.lower()

        if any(word in lower for word in ignore):
            return False

        if lower.startswith(("s/o", "d/o", "w/o", "c/o")):
            return False

        return True

    candidates = []

    if dob_y is not None:

        for block in filtered_blocks:

            if not valid_name(block["text"]):
                continue

            distance = dob_y - block["y"]

            if 0 < distance < 250:

                candidates.append(

                    (
                        block["confidence"],
                        distance,
                        block["text"]
                    )

                )

    if candidates:

        candidates.sort(
            key=lambda x: (
                -x[0],
                x[1]
            )
        )

        details["Name"] = (
            candidates[0][2]
            .title()
            .strip()
        )

    else:

        fallback = []

        for block in filtered_blocks:

            if valid_name(block["text"]):

                fallback.append(

                    (
                        block["confidence"],
                        block["text"]
                    )

                )

        if fallback:

            fallback.sort(reverse=True)

            details["Name"] = (
                fallback[0][1]
                .title()
                .strip()
            )

    return details