
import os
from io import BytesIO

import fitz
from PIL import Image


def extract_metadata(file_data, filename):

    extension = os.path.splitext(filename)[1].lower()

    metadata = {
        "Filename": filename,
        "File Size": f"{len(file_data) / 1024:.2f} KB",
        "File Extension": extension
    }

    # Image Metadata

    if extension in [".jpg", ".jpeg", ".png"]:

        try:

            image = Image.open(BytesIO(file_data))

            metadata["Format"] = image.format
            metadata["Dimensions"] = (
                f"{image.width} x {image.height}"
            )
            metadata["Color Mode"] = image.mode

            exif_data = image.getexif()

            if exif_data:

                metadata["EXIF Metadata"] = {
                    str(key): str(value)
                    for key, value in exif_data.items()
                }

            else:

                metadata["EXIF Metadata"] = (
                    "No EXIF metadata found"
                )

        except Exception as error:

            metadata["Error"] = str(error)

    # PDF Metadata

    elif extension == ".pdf":

        document = None

        try:

            document = fitz.open(
                stream=file_data,
                filetype="pdf"
            )

            metadata["Format"] = "PDF"
            metadata["Total Pages"] = document.page_count
            metadata["Encrypted"] = document.is_encrypted

            pdf_metadata = document.metadata

            metadata["PDF Metadata"] = {
                key: str(value)
                for key, value in pdf_metadata.items()
                if value
            }

        except Exception as error:

            metadata["Error"] = str(error)

        finally:

            if document is not None:
                document.close()

    # Other File Types

    else:

        metadata["Format"] = "Metadata extraction not available"

    return metadata
