import cv2
import numpy as np


def preprocess_for_ocr(
    image_bytes: bytes,
    dpi_scale: float = 1.0,
    grayscale: bool = True,
    denoise: bool = False,
    threshold: bool = False,
) -> np.ndarray:
    encoded = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("The PDF page image could not be decoded.")

    if dpi_scale != 1.0:
        width = max(1, int(image.shape[1] * dpi_scale))
        height = max(1, int(image.shape[0] * dpi_scale))
        image = cv2.resize(image, (width, height), interpolation=cv2.INTER_CUBIC)

    if grayscale:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    if denoise:
        if grayscale:
            image = cv2.fastNlMeansDenoising(image)
        else:
            image = cv2.fastNlMeansDenoisingColored(image)

    if threshold:
        if len(image.shape) != 2:
            raise ValueError("Thresholding requires grayscale input.")
        _, image = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    return image
