
import pymupdf
import pytesseract
import io

from PIL import Image


def needs_ocr(text):

    text = text.strip()

    # Check whether sufficient meaningful text exists
    if len(text) < 50:
        return True

    # Check the proportion of alphanumeric characters
    meaningful_chars = sum(
        char.isalnum() for char in text
    )

    ratio = meaningful_chars / len(text)

    return ratio < 0.5


def perform_ocr(page):

    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2)
    )

    image_bytes = pix.tobytes("png")

    image = Image.open(
        io.BytesIO(image_bytes)
    )

    text = pytesseract.image_to_string(
        image,
        config="--psm 3"
    )

    return text.strip()


def extract_text_from_pdf(file_path):

    extracted_pages = []

    with pymupdf.open(file_path) as doc:

        for page_number, page in enumerate(doc, start=1):

            # Step 1: Normal extraction
            text = page.get_text("text").strip()

            extraction_method = "text"

            # Step 2: Check extraction quality
            if needs_ocr(text):

                ocr_text = perform_ocr(page)

                if len(ocr_text) > len(text):
                    text = ocr_text
                    extraction_method = "ocr"

            # Step 3: Store page information
            extracted_pages.append({

                "page": page_number,

                "text": text,

                "extraction_method": extraction_method

            })

    return extracted_pages
