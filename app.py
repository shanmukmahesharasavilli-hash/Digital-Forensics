import streamlit as st
from pathlib import Path

from modules.hashing import calculate_sha256, compare_hashes
from modules.metadata import extract_metadata
from modules.image_analysis import analyze_image
from modules.document_analysis import analyze_document
from modules.video_analysis import analyze_video
from modules.audio_analysis import analyze_audio
from modules.assessment import assess_evidence
from modules.chain_of_custody import (
    create_evidence_record,
    add_custody_event
)
from modules.database import (
    initialize_database,
    save_evidence_record,
    get_evidence_by_hash,
    save_custody_event,
    get_custody_history,
    create_investigation_case,
    get_all_cases,
    link_evidence_to_case,
    update_case_status
)
from modules.image_ai_detection import run_ngiml_detection
from modules.audio_ai_detection import run_audio_ai_detection
from reports.report import generate_pdf_report


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Digital Evidence Investigation System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

initialize_database()


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

/* Remove Streamlit's default top header and toolbar */

[data-testid="stHeader"] {
    display: none !important;
    height: 0 !important;
    visibility: hidden !important;
}

[data-testid="stToolbar"] {
    display: none !important;
}

[data-testid="stDecoration"] {
    display: none !important;
}

header {
    display: none !important;
}

/* Main background */

.stApp {
    background: linear-gradient(
        135deg,
        #071426,
        #0b1d35,
        #102b46
    );
    color: #eaf2ff;
}

/* Main content spacing */

.block-container {
    max-width: 1500px;
    padding-top: 1rem !important;
    padding-bottom: 2rem;
}

/* Main hero section */

.hero {
    padding: 28px 32px;
    border-radius: 18px;
    background: linear-gradient(
        110deg,
        #102b4b,
        #123d5a
    );
    border: 1px solid rgba(100, 190, 255, 0.25);
    margin-bottom: 28px;
}

.hero h1 {
    color: white;
    font-size: 30px;
    margin-bottom: 8px;
}

.hero p {
    color: #b9d5ee;
    font-size: 15px;
    margin-bottom: 0;
}

/* Panel headings */

.panel-heading {
    color: #eaf5ff;
    font-size: 21px;
    font-weight: 700;
    margin-bottom: 14px;
}

/* Panels */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(16, 39, 65, 0.72);
    border: 1px solid rgba(100, 190, 255, 0.20);
    border-radius: 16px;
    padding: 18px;
}

/* File uploader */

div[data-testid="stFileUploader"] {
    background: rgba(8, 25, 45, 0.55);
    border-radius: 12px;
    padding: 12px;
}

div[data-testid="stFileUploader"] section {
    border: 1px dashed #3986b9;
    border-radius: 12px;
}

/* Feature cards */

.feature {
    padding: 12px;
    margin-top: 10px;
    border-radius: 10px;
    background: rgba(30, 75, 110, 0.35);
    color: #c8e3f8;
    font-size: 14px;
}

/* Footer */

.footer {
    text-align: center;
    color: #789bb8;
    font-size: 12px;
    margin-top: 30px;
    padding: 15px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>🔍 Digital Evidence Investigation & Verification System</h1>
    <p>
        Multimodal digital forensics platform for investigating
        images, documents, videos and audio evidence.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDE-BY-SIDE PANELS
# --------------------------------------------------

investigation_col, upload_col = st.columns(
    [1, 1.15],
    gap="large"
)


# --------------------------------------------------
# LEFT PANEL: INVESTIGATION WORKSPACE
# --------------------------------------------------

with investigation_col:

    with st.container(border=True):

        st.markdown(
            '<div class="panel-heading">📁 Investigation Workspace</div>',
            unsafe_allow_html=True
        )

        st.markdown("#### Create New Investigation")

        with st.form("create_case_form"):

            case_title = st.text_input(
                "Investigation Title",
                placeholder="Enter investigation title"
            )

            case_description = st.text_area(
                "Description",
                placeholder="Describe the investigation"
            )

            investigator = st.text_input(
                "Investigator Name",
                placeholder="Enter investigator name"
            )

            create_button = st.form_submit_button(
                "Create Investigation",
                use_container_width=True
            )

            if create_button:

                if case_title.strip() and investigator.strip():

                    case_id = create_investigation_case(
                        case_title,
                        case_description,
                        investigator
                    )

                    st.success(
                        f"Investigation created. ID: {case_id}"
                    )

                    st.rerun()

                else:

                    st.warning(
                        "Enter both investigation title and investigator name."
                    )

        st.divider()

        st.markdown("#### Existing Investigations")

        cases = get_all_cases()

        if cases:

            for case in cases:

                with st.expander(
                    f"{case['case_title']} — {case['status']}"
                ):

                    st.write(f"**Case ID:** {case['case_id']}")

                    st.write(
                        f"**Description:** {case['description'] or 'N/A'}"
                    )

                    st.write(
                        f"**Investigator:** {case['investigator']}"
                    )

                    st.write(
                        f"**Created:** {case['created_at']}"
                    )

                    status_options = [
                        "Open",
                        "In Progress",
                        "Closed"
                    ]

                    current_status = case["status"]

                    if current_status not in status_options:
                        current_status = "Open"

                    new_status = st.selectbox(
                        "Investigation Status",
                        status_options,
                        index=status_options.index(current_status),
                        key=f"status_{case['case_id']}"
                    )

                    if st.button(
                        "Update Status",
                        key=f"update_{case['case_id']}"
                    ):

                        update_case_status(
                            case["case_id"],
                            new_status
                        )

                        st.success("Status updated.")
                        st.rerun()

        else:

            st.info("No investigations created yet.")


# --------------------------------------------------
# RIGHT PANEL: EVIDENCE SUBMISSION
# --------------------------------------------------

with upload_col:

    with st.container(border=True):

        st.markdown(
            '<div class="panel-heading">📤 Evidence Submission</div>',
            unsafe_allow_html=True
        )

        st.write(
            "Upload digital evidence to begin forensic investigation."
        )

        uploaded_file = st.file_uploader(
            "Select Evidence File",
            type=[
                "jpg",
                "jpeg",
                "png",
                "pdf",
                "mp4",
                "wav",
                "mp3"
            ]
        )

        st.markdown("""
        <div class="feature">
            🖼️ <b>Image Analysis</b><br>
            Image properties, ELA and AI-based manipulation assessment.
        </div>

        <div class="feature">
            📄 <b>Document Analysis</b><br>
            PDF structure, metadata and suspicious indicators.
        </div>

        <div class="feature">
            🎥 <b>Video Analysis</b><br>
            Frame-level and temporal analysis.
        </div>

        <div class="feature">
            🎙️ <b>Audio Analysis</b><br>
            Audio properties and AI-based speech assessment.
        </div>

        <div class="feature">
            🔐 <b>Evidence Integrity</b><br>
            SHA-256 hashing and chain of custody.
        </div>
        """, unsafe_allow_html=True)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    DIGITAL FORENSICS INVESTIGATION PLATFORM
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# EVIDENCE ANALYSIS
# --------------------------------------------------

if uploaded_file is not None:

    st.divider()

    st.header("🔬 Evidence Analysis")

    file_bytes = uploaded_file.getvalue()

    filename = uploaded_file.name

    file_extension = Path(filename).suffix.lower()

    file_size = len(file_bytes)


    # --------------------------------------------------
    # 1. EVIDENCE INFORMATION
    # --------------------------------------------------

    st.subheader("1. Evidence Information")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("File Name", filename)

    with col2:
        st.metric(
            "File Size",
            f"{file_size / 1024:.2f} KB"
        )

    with col3:
        st.metric(
            "File Type",
            file_extension.upper()
        )


    # --------------------------------------------------
    # 2. HASH VERIFICATION
    # --------------------------------------------------

    st.subheader("2. Evidence Integrity Verification")

    file_hash = calculate_sha256(file_bytes)

    st.write("**SHA-256 Hash**")

    st.code(file_hash)

    reference_hash = st.text_input(
        "Enter trusted reference SHA-256 hash (optional)"
    )

    if reference_hash.strip():

        hash_result = compare_hashes(
            file_hash,
            reference_hash
        )

        if hash_result:

            st.success(
                "The file matches the supplied reference hash."
            )

        else:

            st.warning(
                "The file does not match the supplied reference hash."
            )

    st.caption(
        "A matching hash verifies consistency with the supplied reference, "
        "not the original authenticity of the evidence."
    )


    # --------------------------------------------------
    # 3. EVIDENCE REGISTRATION
    # --------------------------------------------------

    st.subheader("3. Evidence Registration")

    existing_evidence = get_evidence_by_hash(file_hash)

    if existing_evidence:

        evidence_id = existing_evidence["evidence_id"]

        st.info(
            "This evidence already exists in the database."
        )

    else:

        evidence_record = create_evidence_record(
            filename,
            file_hash,
            file_size
        )

        save_evidence_record(evidence_record)

        evidence_id = evidence_record["Evidence ID"]

        st.success(
            "Evidence registered successfully."
        )

    st.write(f"**Evidence ID:** {evidence_id}")


    # --------------------------------------------------
    # 4. CASE ASSIGNMENT
    # --------------------------------------------------

    st.subheader("4. Assign Evidence to Investigation")

    cases = get_all_cases()

    if cases:

        case_options = {
            f"{case['case_title']} ({case['case_id']})":
            case["case_id"]
            for case in cases
        }

        selected_case = st.selectbox(
            "Select Investigation",
            ["None"] + list(case_options.keys()),
            key="evidence_case"
        )

        if selected_case != "None":

            selected_case_id = case_options[selected_case]

            if st.button("Assign Evidence to Investigation"):

                link_evidence_to_case(
                    selected_case_id,
                    evidence_id
                )

                st.success(
                    "Evidence assigned to investigation."
                )

    else:

        st.info(
            "Create an investigation before assigning evidence."
        )


    # --------------------------------------------------
    # 5. METADATA EXTRACTION
    # --------------------------------------------------

    st.subheader("5. Metadata Extraction")

    metadata_results = extract_metadata(
        file_bytes,
        filename
    )

    st.json(metadata_results)


    # --------------------------------------------------
    # 6. FORENSIC ANALYSIS
    # --------------------------------------------------

    st.subheader("6. Forensic Analysis")

    analysis_results = {}


    # IMAGE ANALYSIS

    if file_extension in [".jpg", ".jpeg", ".png"]:

        st.markdown("### 🖼️ Image Analysis")

        traditional_results = analyze_image(file_bytes)

        st.write("**Traditional Image Analysis**")

        st.json(traditional_results)

        with st.spinner("Running NGIML image detection..."):

            ai_results = run_ngiml_detection(
                file_bytes,
                filename
            )

        st.write("**NGIML AI Image Detection**")

        st.json(ai_results)

        if isinstance(ai_results, dict):

            for image_key in [
                "Probability Map",
                "Binary Mask",
                "Overlay"
            ]:

                image_path = ai_results.get(image_key)

                if image_path:

                    image_path = Path(str(image_path))

                    if image_path.is_file():

                        st.write(f"**{image_key}**")

                        st.image(
                            str(image_path),
                            use_container_width=True
                        )

        analysis_results = {
            "Traditional Image Analysis": traditional_results,
            "NGIML AI Detection": ai_results
        }


    # PDF ANALYSIS

    elif file_extension == ".pdf":

        st.markdown("### 📄 Document Analysis")

        document_results = analyze_document(file_bytes)

        st.json(document_results)

        analysis_results = {
            "Document Analysis": document_results
        }


    # VIDEO ANALYSIS

    elif file_extension == ".mp4":

        st.markdown("### 🎥 Video Analysis")

        video_results = analyze_video(file_bytes)

        st.json(video_results)

        analysis_results = {
            "Video Analysis": video_results
        }


    # AUDIO ANALYSIS

    elif file_extension in [".wav", ".mp3"]:

        st.markdown("### 🎙️ Audio Analysis")

        audio_results = analyze_audio(
            file_bytes,
            filename
        )

        st.write("**Traditional Audio Analysis**")

        st.json(audio_results)

        with st.spinner("Running AASIST audio detection..."):

            ai_audio_results = run_audio_ai_detection(
                file_bytes
            )

        st.write("**AASIST AI Audio Detection**")

        st.json(ai_audio_results)

        analysis_results = {
            "Traditional Audio Analysis": audio_results,
            "AASIST AI Detection": ai_audio_results
        }


    # --------------------------------------------------
    # 7. OVERALL ASSESSMENT
    # --------------------------------------------------

    st.subheader("7. Overall Evidence Assessment")

    assessment_results = assess_evidence(
        analysis_results
    )

    verdict = assessment_results.get(
        "Final Verdict",
        "INCONCLUSIVE"
    )

    if verdict == "SAFE":

        st.success(f"Final Verdict: {verdict}")

    elif verdict == "SUSPICIOUS":

        st.warning(f"Final Verdict: {verdict}")

    else:

        st.error(f"Final Verdict: {verdict}")

    st.json(assessment_results)

    report_analysis_results = {
        **analysis_results,
        "Overall Evidence Assessment": assessment_results
    }


    # --------------------------------------------------
    # 8. CHAIN OF CUSTODY
    # --------------------------------------------------

    st.subheader("8. Chain of Custody")

    custody_person = st.text_input(
        "Person Handling Evidence",
        key="custody_person"
    )

    custody_action = st.selectbox(
        "Action",
        [
            "Evidence Uploaded",
            "Evidence Examined",
            "Evidence Transferred",
            "Evidence Reviewed"
        ],
        key="custody_action"
    )

    custody_remarks = st.text_area(
        "Remarks",
        key="custody_remarks"
    )

    if st.button("Add Custody Event"):

        if custody_person.strip():

            custody_record = create_evidence_record(
                filename,
                file_hash,
                file_size
            )

            custody_record = add_custody_event(
                custody_record,
                custody_person,
                custody_action,
                custody_remarks
            )

            event = custody_record["Custody History"][-1]

            save_custody_event(
                evidence_id,
                event
            )

            st.success(
                "Custody event added successfully."
            )

        else:

            st.warning(
                "Enter the name of the person handling the evidence."
            )

    custody_history = get_custody_history(evidence_id)

    if custody_history:

        st.write("**Custody History**")

        st.dataframe(
            custody_history,
            use_container_width=True
        )

    else:

        st.info("No custody events recorded yet.")


    # --------------------------------------------------
    # 9. PDF REPORT
    # --------------------------------------------------

    st.subheader("9. Generate Forensic Report")

    if st.button("Generate PDF Report"):

        try:

            pdf_data = generate_pdf_report(
                filename,
                file_size,
                file_hash,
                metadata_results,
                report_analysis_results
            )

            st.download_button(
                label="Download Forensic Report",
                data=pdf_data,
                file_name="Digital_Forensic_Report.pdf",
                mime="application/pdf"
            )

        except Exception as error:

            st.error(
                f"Report generation failed: {error}"
            )

else:

    st.info(
        "Upload an evidence file using the Evidence Submission panel "
        "to begin forensic analysis."
    )