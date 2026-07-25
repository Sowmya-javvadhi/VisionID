import re


def get_center(box):
    """
    Returns center (x, y) of an OCR bounding box.
    """

    xs = [point[0] for point in box]
    ys = [point[1] for point in box]

    return (
        sum(xs) / 4,
        sum(ys) / 4
    )


def clean_text(text):
    """
    Normalize OCR text.
    """

    text = text.strip()

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text


def analyze_layout(ocr_results):
    """
    Converts OCR output into layout-aware,
    sorted text blocks.
    """

    blocks = []

    for item in ocr_results:

        text = clean_text(item["text"])

        if len(text) == 0:
            continue

        x, y = get_center(item["bbox"])

        blocks.append(
            {
                "text": text,
                "confidence": item["confidence"],
                "bbox": item["bbox"],
                "x": x,
                "y": y
            }
        )

    # --------------------------
    # Sort Top → Bottom
    # --------------------------

    blocks = sorted(
        blocks,
        key=lambda b: (
            round(b["y"] / 20),
            b["x"]
        )
    )

    return blocks