import easyocr


reader = easyocr.Reader(
    ['en'],
    gpu=False
)


def extract_text(image_path):

    results = reader.readtext(
        image_path,
        detail=1
    )


    extracted_data = []


    for result in results:

        bbox = result[0]
        text = result[1]
        confidence = result[2]


        extracted_data.append(
            {
                "text": text,
                "bbox": bbox,
                "confidence": confidence
            }
        )


    return extracted_data