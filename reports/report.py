
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    KeepTogether
)


def generate_pdf_report(
    filename,
    file_size,
    file_hash,
    metadata,
    analysis_results
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=18,
        leading=23,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#1F4E79"),
        spaceBefore=14,
        spaceAfter=9
    )

    normal_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        "BulletText",
        parent=normal_style,
        leftIndent=14,
        firstLineIndent=-9,
        spaceAfter=5
    )

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=normal_style,
        fontSize=8,
        leading=11,
        wordWrap="CJK"
    )

    image_caption_style = ParagraphStyle(
        "ImageCaption",
        parent=normal_style,
        fontSize=9,
        leading=12,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1F4E79"),
        spaceBefore=5,
        spaceAfter=12
    )

    story = []

    # Report Title

    story.append(
        Paragraph(
            "DIGITAL EVIDENCE INVESTIGATION REPORT",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Evidence Analysis and Verification Summary",
            subtitle_style
        )
    )

    # Evidence Information

    story.append(
        Paragraph("1. Evidence Information", heading_style)
    )

    evidence_data = [
        [
            Paragraph("<b>Filename</b>", table_cell_style),
            Paragraph(escape(str(filename)), table_cell_style)
        ],
        [
            Paragraph("<b>File Size</b>", table_cell_style),
            Paragraph(escape(str(file_size)), table_cell_style)
        ],
        [
            Paragraph("<b>SHA-256 Hash</b>", table_cell_style),
            Paragraph(escape(str(file_hash)), table_cell_style)
        ]
    ]

    evidence_table = Table(
        evidence_data,
        colWidths=[1.35 * inch, 5.25 * inch]
    )

    evidence_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1),
             colors.HexColor("#DCE6F1")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(evidence_table)

    # Metadata

    story.append(
        Paragraph("2. Extracted Metadata", heading_style)
    )

    metadata_data = [
        [
            Paragraph("<b>Property</b>", table_cell_style),
            Paragraph("<b>Extracted Value</b>", table_cell_style)
        ]
    ]

    for key, value in metadata.items():

        if isinstance(value, dict):

            metadata_data.append([
                Paragraph(
                    f"<b>{escape(str(key))}</b>",
                    table_cell_style
                ),
                Paragraph("", table_cell_style)
            ])

            for sub_key, sub_value in value.items():

                metadata_data.append([
                    Paragraph(
                        f"    {escape(str(sub_key))}",
                        table_cell_style
                    ),
                    Paragraph(
                        escape(str(sub_value)),
                        table_cell_style
                    )
                ])

        else:

            metadata_data.append([
                Paragraph(
                    escape(str(key)),
                    table_cell_style
                ),
                Paragraph(
                    escape(str(value)),
                    table_cell_style
                )
            ])

    metadata_table = Table(
        metadata_data,
        colWidths=[1.7 * inch, 4.9 * inch],
        repeatRows=1
    )

    metadata_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#DCE6F1")),
            ("BACKGROUND", (0, 1), (0, -1),
             colors.HexColor("#F3F6F9")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(metadata_table)

    # Forensic Analysis Results

    story.append(
        Paragraph("3. Forensic Analysis Results", heading_style)
    )

    image_labels = {
        "Probability Map": "NGIML Probability Map",
        "Binary Mask": "NGIML Predicted Binary Mask",
        "Overlay": "NGIML Manipulation Localization Overlay"
    }

    def add_result(key, value):

        # Embed NGIML Visualization Images

        if key in image_labels:

            image_path = Path(str(value))

            if image_path.is_file():

                try:

                    story.append(
                        Paragraph(
                            f"<b>{image_labels[key]}</b>",
                            normal_style
                        )
                    )

                    forensic_image = Image(
                        str(image_path),
                        width=5.8 * inch,
                        height=4.0 * inch,
                        kind="proportional"
                    )

                    story.append(
                        KeepTogether([
                            forensic_image,
                            Paragraph(
                                image_labels[key],
                                image_caption_style
                            )
                        ])
                    )

                except Exception as error:

                    story.append(
                        Paragraph(
                            f"Visualization could not be embedded: "
                            f"{escape(str(error))}",
                            bullet_style
                        )
                    )

            else:

                story.append(
                    Paragraph(
                        f"{escape(image_labels[key])}: "
                        "Image file unavailable.",
                        bullet_style
                    )
                )

            return

        # Nested Dictionary

        if isinstance(value, dict):

            story.append(
                Paragraph(
                    f"<b>{escape(str(key))}</b>",
                    normal_style
                )
            )

            if not value:

                story.append(
                    Paragraph("• No items detected.", bullet_style)
                )

            for sub_key, sub_value in value.items():

                add_result(sub_key, sub_value)

        # List

        elif isinstance(value, list):

            story.append(
                Paragraph(
                    f"<b>{escape(str(key))}</b>",
                    normal_style
                )
            )

            if not value:

                story.append(
                    Paragraph("• No items detected.", bullet_style)
                )

            for item in value:

                if isinstance(item, (dict, list)):

                    add_result("Details", item)

                else:

                    story.append(
                        Paragraph(
                            f"• {escape(str(item))}",
                            bullet_style
                        )
                    )

        # Normal Values

        else:

            story.append(
                Paragraph(
                    f"• <b>{escape(str(key))}:</b> "
                    f"{escape(str(value))}",
                    bullet_style
                )
            )

    for key, value in analysis_results.items():

        add_result(key, value)

        story.append(Spacer(1, 5))

    # Interpretation Note

    story.append(
        Paragraph(
            "4. Important Interpretation Note",
            heading_style
        )
    )

    note = (
        "This report presents the results of automated forensic checks. "
        "NGIML provides model-based predictions of potentially manipulated "
        "image regions. These predictions may contain false positives or "
        "miss manipulated regions and must not be treated as proof of forgery. "
        "Traditional forensic indicators also require expert interpretation. "
        "The absence of suspicious indicators does not establish that "
        "evidence is genuine. SHA-256 verifies file integrity only when "
        "compared with a trusted reference hash. Final conclusions require "
        "further forensic examination."
    )

    story.append(
        Paragraph(note, normal_style)
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Generated by Digital Evidence Investigation & Verification System",
            subtitle_style
        )
    )

    document.build(story)

    pdf_data = buffer.getvalue()

    buffer.close()

    return pdf_data
