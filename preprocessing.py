import cv2


def preprocess_image(image_path):

    img = cv2.imread(image_path)

    if img is None:
        raise ValueError("Image not found")


    gray = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2GRAY
    )


    denoised = cv2.fastNlMeansDenoising(
        gray,
        None,
        30,
        7,
        21
    )


    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8,8)
    )


    enhanced = clahe.apply(
        denoised
    )


    thresh = cv2.adaptiveThreshold(
        enhanced,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2
    )


    return thresh