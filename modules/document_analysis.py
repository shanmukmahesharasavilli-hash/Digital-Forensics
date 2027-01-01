
import fitz
import re


def analyze_document(file_data):

    results = {
        "Analysis": [],
        "Suspicious Indicators": [],
        "Structural Information": {}
    }

    document = None

    try:

        document = fitz.open(
            stream=file_data,
            filetype="pdf"
        )

        # Basic PDF Information

        results["File Type"] = "PDF"

        results["Total Pages"] = document.page_count

        results["Encrypted"] = document.is_encrypted

        results["PDF Version"] = document.metadata.get(
            "format", "Unknown"
        )

        results["PDF Metadata"] = {
            key: str(value)
            for key, value in document.metadata.items()
            if value
        }

        # Page-Level Analysis

        total_images = 0
        total_text_length = 0
        total_annotations = 0
        page_details = []

        for page_number, page in enumerate(document, start=1):

            page_text = page.get_text()

            page_images = page.get_images(full=True)

            annotations = list(page.annots() or [])

            total_images += len(page_images)

            total_text_length += len(page_text)

            total_annotations += len(annotations)

            page_details.append({
                "Page Number": page_number,
                "Text Characters": len(page_text),
                "Embedded Images": len(page_images),
                "Annotations": len(annotations),
                "Page Dimensions": (
                    f"{round(page.rect.width, 2)} x "
                    f"{round(page.rect.height, 2)}"
                )
            })

        results["Total Embedded Images"] = total_images

        results["Total Extracted Text Characters"] = (
            total_text_length
        )

        results["Total Annotations"] = total_annotations

        results["Page Analysis"] = page_details

        # Embedded File Analysis

        embedded_count = document.embfile_count()

        results["Embedded Files"] = embedded_count

        embedded_file_details = []

        for index in range(embedded_count):

            try:

                file_info = document.embfile_info(index)

                embedded_file_details.append({
                    "Filename": file_info.get(
                        "filename", "Unknown"
                    ),
                    "File Size": file_info.get(
                        "size", "Unknown"
                    ),
                    "Description": file_info.get(
                        "description", "Not available"
                    )
                })

            except Exception:

                embedded_file_details.append({
                    "Filename": "Unable to retrieve information"
                })

        results["Embedded File Details"] = (
            embedded_file_details
        )

        # PDF Structural Information

        results["Structural Information"] = {
            "Total PDF Objects": document.xref_length(),
            "Page Count": document.page_count,
            "Embedded Images": total_images,
            "Annotations": total_annotations,
            "Embedded Attachments": embedded_count,
            "Incremental Update Count": document.version_count
        }

        # Suspicious PDF Object Patterns

        suspicious_patterns = {

            "JavaScript": r"/JavaScript\b",

            "JavaScript Action": r"/JS\b",

            "Automatic Open Action": r"/OpenAction\b",

            "Additional Actions": r"/AA\b",

            "Launch Action": r"/Launch\b",

            "Form Submission": r"/SubmitForm\b",

            "Import Data Action": r"/ImportData\b",

            "Remote GoTo Action": r"/GoToR\b",

            "URI Action": r"/URI\b",

            "Rich Media": r"/RichMedia\b",

            "Embedded File Reference": r"/EmbeddedFile\b",

            "XFA Form": r"/XFA\b"

        }

        detected_objects = {
            name: []
            for name in suspicious_patterns
        }

        for xref in range(
            1,
            document.xref_length()
        ):

            try:

                object_data = document.xref_object(xref)

                for name, pattern in suspicious_patterns.items():

                    if re.search(
                        pattern,
                        object_data
                    ):

                        detected_objects[name].append(xref)

            except Exception:

                continue

        for name, object_ids in detected_objects.items():

            if object_ids:

                results["Suspicious Indicators"].append({

                    "Feature": name,

                    "Object References": object_ids,

                    "Object Count": len(object_ids)

                })

        # Document Analysis Observations

        if not results["Suspicious Indicators"]:

            results["Analysis"].append(
                "No targeted suspicious PDF action patterns were detected."
            )

        else:

            results["Analysis"].append(
                "Potentially suspicious PDF structural patterns were detected."
            )

        if total_text_length == 0:

            results["Analysis"].append(
                "No extractable text found. The PDF may contain scanned pages or images."
            )

        else:

            results["Analysis"].append(
                "Text content successfully extracted."
            )

        if total_images > 0:

            results["Analysis"].append(
                "Embedded images detected in the PDF."
            )

        if total_annotations > 0:

            results["Analysis"].append(
                "PDF annotations detected. Their content and purpose require inspection."
            )

        if embedded_count > 0:

            results["Analysis"].append(
                "Embedded files or attachments detected."
            )

        if document.version_count > 1:

            results["Analysis"].append(
                "Multiple incremental PDF updates detected. "
                "Earlier revisions may require examination."
            )

        else:

            results["Analysis"].append(
                "No multiple incremental PDF revisions were reported."
            )

        results["Analysis"].append(
            "Detected structural patterns are indicators for investigation, "
            "not proof of malicious activity or document manipulation."
        )

    except Exception as error:

        results["Error"] = str(error)

        results["Analysis"].append(
            "Unable to analyse this document."
        )

    finally:

        if document is not None:

            document.close()

    return results
