
import cv2
import numpy as np
from pathlib import Path


def preprocess_image(image_bytes: bytes, output_dir: Path, image_id: str):
    """
    Preprocess an uploaded rooftop image.

    Steps:
    1. Decode image
    2. Resize image
    3. Convert to grayscale
    4. Apply Gaussian blur
    5. Improve contrast using CLAHE
    6. Detect edges using Canny
    """

    # 1. Decode uploaded image
    image_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Invalid or corrupted image.")

    # 2. Resize while maintaining aspect ratio
    height, width = image.shape[:2]

    max_dimension = 1600
    scale = min(1.0, max_dimension / max(height, width))

    if scale < 1.0:
        new_width = int(width * scale)
        new_height = int(height * scale)

        image = cv2.resize(
            image,
            (new_width, new_height),
            interpolation=cv2.INTER_AREA
        )

    # 3. Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 4. Reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # 5. Improve local contrast
    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(blurred)

    # 6. Detect edges
    edges = cv2.Canny(enhanced, 50, 150)

    # 7. Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    # 8. Save processed images
    enhanced_path = output_dir / f"{image_id}_enhanced.jpg"
    edges_path = output_dir / f"{image_id}_edges.jpg"

    cv2.imwrite(str(enhanced_path), enhanced)
    cv2.imwrite(str(edges_path), edges)

    return {
        "width": image.shape[1],
        "height": image.shape[0],
        "enhanced_image": enhanced_path.name,
        "edge_image": edges_path.name
    }
