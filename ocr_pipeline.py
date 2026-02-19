import re
import cv2
import easyocr
from ultralytics import YOLO

# ── EasyOCR reader (loaded once for efficiency) ───────────────────────────────
reader = easyocr.Reader(
    ['ar'],
    gpu=False,
    model_storage_directory='./easyocr_models',
    download_enabled=True,
)

# ── Governorate lookup table ──────────────────────────────────────────────────
GOVERNORATES = {
    '01': 'Cairo',        '02': 'Alexandria',    '03': 'Port Said',
    '04': 'Suez',         '11': 'Damietta',      '12': 'Dakahlia',
    '13': 'Ash Sharqia',  '14': 'Kaliobeya',     '15': 'Kafr El-Sheikh',
    '16': 'Gharbia',      '17': 'Monoufia',      '18': 'El Beheira',
    '19': 'Ismailia',     '21': 'Giza',          '22': 'Beni Suef',
    '23': 'Fayoum',       '24': 'El Menia',      '25': 'Assiut',
    '26': 'Sohag',        '27': 'Qena',          '28': 'Aswan',
    '29': 'Luxor',        '31': 'Red Sea',        '32': 'New Valley',
    '33': 'Matrouh',      '34': 'North Sinai',    '35': 'South Sinai',
    '88': 'Foreign',
}

# Common OCR substitution errors in Arabic names
_OCR_CORRECTIONS = {
    "محمل": "محمد",
    "احمل": "احمد",
    "البر ديسى": "البرديسى",
    "البر ديسي": "البرديسي",
}


# ── Image helpers ─────────────────────────────────────────────────────────────
def preprocess_image(cropped_image):
    """Convert a BGR cropped image to grayscale for OCR."""
    return cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)


def expand_bbox_height(bbox, scale=1.2, image_shape=None):
    """Expand a bounding box vertically by *scale* while keeping it within the image."""
    x1, y1, x2, y2 = bbox
    height = y2 - y1
    center_y = y1 + height // 2
    new_height = int(height * scale)
    new_y1 = max(center_y - new_height // 2, 0)
    new_y2 = min(center_y + new_height // 2, image_shape[0])
    return [x1, new_y1, x2, new_y2]


# ── Text extraction ───────────────────────────────────────────────────────────
def extract_text(image, bbox):
    """Crop the image at *bbox* and run EasyOCR on the resulting patch."""
    x1, y1, x2, y2 = bbox
    cropped = image[y1:y2, x1:x2]
    gray = preprocess_image(cropped)
    results = reader.readtext(gray, detail=0, paragraph=True)
    return ' '.join(results).strip()


def correct_text(text: str) -> str:
    """Apply known OCR corrections for Arabic names."""
    for wrong, right in _OCR_CORRECTIONS.items():
        text = text.replace(wrong, right)
    return text


def remove_numbers(text: str) -> str:
    """Remove all digit characters from *text*."""
    return re.sub(r'\d+', '', text)


# ── National-ID digit detection ───────────────────────────────────────────────
def detect_national_id(cropped_image) -> str:
    """
    Use the digit-detection YOLO model to read a 14-digit national ID
    from a tightly cropped image patch.
    """
    model = YOLO('detect_id.pt')
    results = model(cropped_image)

    detected_digits = []  # list of (class_id, x1, confidence)
    for result in results:
        for box in result.boxes:
            cls  = int(box.cls)
            conf = float(box.conf)
            x1   = int(box.xyxy[0][0])
            detected_digits.append((cls, x1, conf))

    # Keep only the 14 highest-confidence detections when over-detected
    if len(detected_digits) > 14:
        detected_digits.sort(key=lambda d: d[2], reverse=True)
        detected_digits = detected_digits[:14]

    # Sort left-to-right to reconstruct the number in reading order
    detected_digits.sort(key=lambda d: d[1])
    return ''.join(str(d[0]) for d in detected_digits)


# ── ID decoding ───────────────────────────────────────────────────────────────
def decode_egyptian_id(id_number: str) -> dict:
    """
    Parse a 14-character Egyptian national ID string and return a dict with:
    Birth Date, Governorate, and Gender.
    """
    if len(id_number) != 14:
        return {'Birth Date': 'Invalid ID Length', 'Governorate': 'Unknown', 'Gender': 'Unknown'}

    century_digit   = int(id_number[0])
    year            = int(id_number[1:3])
    month           = int(id_number[3:5])
    day             = int(id_number[5:7])
    governorate_code = id_number[7:9]
    gender_code     = int(id_number[12])

    if century_digit == 2:
        full_year = 1900 + year
    elif century_digit == 3:
        full_year = 2000 + year
    else:
        return {'Birth Date': 'Invalid Century Digit', 'Governorate': 'Unknown', 'Gender': 'Unknown'}

    if not (1 <= month <= 12):
        return {'Birth Date': 'Invalid Month', 'Governorate': 'Unknown', 'Gender': 'Unknown'}
    if not (1 <= day <= 31):
        return {'Birth Date': 'Invalid Day', 'Governorate': 'Unknown', 'Gender': 'Unknown'}

    return {
        'Birth Date':   f"{full_year:04d}-{month:02d}-{day:02d}",
        'Governorate':  GOVERNORATES.get(governorate_code, 'Unknown Code'),
        'Gender':       'Male' if gender_code % 2 != 0 else 'Female',
    }


# ── Field processing ──────────────────────────────────────────────────────────
def process_id_fields(cropped_image):
    """
    Run the field-detection YOLO model on *cropped_image* and extract all
    visible ID fields, returning a tuple of eight values.
    """
    model = YOLO('detect_odjects.pt')
    results = model(cropped_image)

    first_name  = ''
    second_name = ''
    nid         = ''
    address     = ''

    for result in results:
        for box in result.boxes:
            bbox       = [int(c) for c in box.xyxy[0].tolist()]
            class_name = result.names[int(box.cls[0].item())]

            if class_name == 'firstName':
                first_name  = correct_text(extract_text(cropped_image, bbox))
            elif class_name == 'lastName':
                second_name = correct_text(extract_text(cropped_image, bbox))
            elif class_name == 'address':
                address     = extract_text(cropped_image, bbox)
            elif class_name == 'nid':
                expanded    = expand_bbox_height(bbox, scale=1.5, image_shape=cropped_image.shape)
                nid_patch   = cropped_image[expanded[1]:expanded[3], expanded[0]:expanded[2]]
                nid         = detect_national_id(nid_patch)

    full_name    = f"{first_name} {second_name}".strip()
    decoded      = decode_egyptian_id(nid)

    return (
        first_name,
        second_name,
        full_name,
        nid,
        address,
        decoded['Birth Date'],
        decoded['Governorate'],
        decoded['Gender'],
    )


# ── Public entry point ────────────────────────────────────────────────────────
def detect_and_process_id_card(image_path: str):
    """
    Detect the ID card region within *image_path*, crop it, then run full
    field extraction.  Returns an 8-tuple:
    (first_name, second_name, full_name, national_id, address,
     birth_date, governorate, gender)
    """
    id_card_model   = YOLO('detect_id_card.pt')
    id_card_results = id_card_model(image_path)
    image           = cv2.imread(image_path)

    cropped_image = None
    for result in id_card_results:
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cropped_image   = image[y1:y2, x1:x2]

    if cropped_image is None:
        raise ValueError("No ID card detected in the provided image.")

    return process_id_fields(cropped_image)
