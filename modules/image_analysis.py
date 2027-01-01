
from PIL import Image, ImageChops, ImageEnhance, ImageStat
from io import BytesIO


def analyze_image(file_data):

    original = Image.open(BytesIO(file_data))

    image_format = original.format
    width, height = original.size

    image = original.convert("RGB")

    results = {
        "Image Format": image_format,
        "Image Dimensions": f"{width} x {height}",
        "Image Mode": original.mode,
        "Total Pixels": width * height,
        "File Size": f"{len(file_data) / 1024:.2f} KB",
        "Analysis": []
    }

    # Image Dimension Analysis

    if width < 100 or height < 100:

        results["Analysis"].append(
            "Small image dimensions detected."
        )

    else:

        results["Analysis"].append(
            "Image dimensions are within a normal range."
        )

    # Brightness Analysis

    grayscale_image = image.convert("L")

    statistics = ImageStat.Stat(grayscale_image)

    results["Average Brightness"] = round(
        statistics.mean[0], 2
    )

    results["Brightness Variation"] = round(
        statistics.stddev[0], 2
    )

    results["Analysis"].append(
        "Image brightness and intensity variation analysed."
    )

    # Error Level Analysis (ELA)

    if image_format == "JPEG":

        compressed_buffer = BytesIO()

        image.save(
            compressed_buffer,
            format="JPEG",
            quality=90
        )

        compressed_buffer.seek(0)

        compressed_image = Image.open(
            compressed_buffer
        ).convert("RGB")

        ela_image = ImageChops.difference(
            image,
            compressed_image
        )

        ela_statistics = ImageStat.Stat(
            ela_image
        )

        ela_score = sum(
            ela_statistics.mean
        ) / 3

        results["ELA Average Difference"] = round(
            ela_score, 2
        )

        results["Analysis"].append(
            "Error Level Analysis (ELA) performed."
        )

        results["Analysis"].append(
            "ELA differences require expert interpretation "
            "and are not proof of manipulation."
        )

        ela_image = ImageEnhance.Contrast(
            ela_image
        ).enhance(10)

        ela_buffer = BytesIO()

        ela_image.save(
            ela_buffer,
            format="PNG"
        )

        results["ELA Image"] = ela_buffer.getvalue()

    else:

        results["Analysis"].append(
            "ELA was not performed because the image is not JPEG."
        )

    results["Analysis"].append(
        "Traditional image forensic analysis completed. "
        "AI-based manipulation localization is performed "
        "separately using the NGIML model."
    )

    return results
