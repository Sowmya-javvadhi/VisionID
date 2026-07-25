import cv2


def check_image_quality(image_path):

    img = cv2.imread(image_path)

    if img is None:
        return False, "Invalid image"


    height, width = img.shape[:2]


    # Check resolution
    if width < 500 or height < 300:
        return False, "Image resolution is too low"


    # Blur detection
    gray = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2GRAY
    )

    blur_score = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()


    if blur_score < 50:
        return False, "Image is blurry. Upload a clearer image"


    return True, "Image quality acceptable"