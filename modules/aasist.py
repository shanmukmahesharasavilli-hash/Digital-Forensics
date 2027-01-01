
import streamlit as st
import re

from pathlib import Path

from modules.hashing import calculate_sha256, verify_sha256
from modules.metadata import extract_metadata
from modules.image_analysis import analyze_image
from modules.image_ai_detection import run_ngiml_detection
from modules.document_analysis import analyze_document
from modules.video_analysis import analyze_video
from modules.audio_analysis import analyze_audio
from modules.audio_ai_detection import run_audio_ai_detection
from modules.assessment import assess_evidence

from modules.chain_of_custody import (
    create_evidence_record,
    add_custody_event
)

from modules.database import (
    initialize_database,
    save_evidence_record,
    save_custody_event,
    get_custody_history,
    get_evidence_by_hash,
    create_investigation_case,
    get_all_cases,
    link_evidence_to_case,
    get_case_evidence,
    update_case_status
)

from reports.report import generate_pdf_report


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    st.title("NEW APP.PY IS RUNNING")
    page_title="Digital Evidence Investigation System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================================
# INITIALIZE DATABASE
# ==========================================================

initialize_database()


# ==========================================================
# CACHED MODEL INFERENCE
# ==========================================================

@st.cache_data(show_spinner=False)
def cached_ngiml_detection(file_data, filename):

    return run_ngiml_detection(
        file_data,
        filename
    )


@st.cache_data(show_spinner=False)
def cached_audio_ai_detection(file_data):

    return run_audio_ai_detection(file_data)


# ==========================================================
# PREMIUM UI STYLING
# ==========================================================

st.markdown("""
<style>

/* APPLICATION BACKGROUND */

.stApp {
    background:
        radial-gradient(
            circle at 10% 10%,
            rgba(14, 116, 144, 0.15),
            transparent 35%
        ),
        linear-gradient(
            135deg,
            #071426 0%,
            #0B1D33 55%,
            #102A43 100%
        );

    color: #EAF4FF;
}


/* MAIN CONTENT */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}


/* HEADER */

.hero {
    background:
        linear-gradient(
            120deg,
            #102B49,
            #123E5C,
            #075985
        );

    padding: 35px;

    border-radius: 22px;

    border: 1px solid rgba(56,189,248,0.35);

    margin-bottom: 28px;

    box-shadow: 0 12px 35px rgba(0,0,0,0.25);
}

.hero h1 {
    color: #F0F9FF;
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #BAE6FD;
    font-size: 16px;
    margin-bottom: 0;
}

.hero-tag {
    color: #67E8F9;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 12px;
}


/* PANELS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(16, 38, 62, 0.85);

    border: 1px solid rgba(56,189,248,0.22);

    border-radius: 20px;

    padding: 18px;

    box-shadow: 0 8px 25px rgba(0,0,0,0.15);
}


/* PANEL HEADINGS */

.panel-heading {
    font-size: 22px;
    font-weight: 750;
    color: #E0F2FE;
    margin-bottom: 5px;
}

.panel-description {
    color: #94AFC8;
    font-size: 13px;
    margin-bottom: 20px;
}


/* FILE UPLOADER */

div[data-testid="stFileUploader"] {
    background:
        linear-gradient(
            145deg,
            #102D49,
            #0B2239
        );

    border: 2px dashed #38BDF8;

    border-radius: 18px;

    padding: 24px 15px;

    transition: all 0.25s ease;
}

div[data-testid="stFileUploader"]:hover {
    border-color: #2DD4BF;

    background:
        linear-gradient(
            145deg,
            #123957,
            #102B45
        );

    box-shadow: 0 0 22px rgba(56,189,248,0.16);
}

div[data-testid="stFileUploader"] section {
    border: none;
}


/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button {
    background:
        linear-gradient(
            100deg,
            #0284C7,
            #0D9488
        );

    color: white;

    border: none;

    border-radius: 10px;

    padding: 10px 18px;

    font-weight: 700;

    transition: all 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background:
        linear-gradient(
            100deg,
            #0EA5E9,
            #14B8A6
        );

    color: white;

    border: none;

    box-shadow: 0 0 16px rgba(45,212,191,0.25);
}


/* INPUT FIELDS */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #0B2036;

    color: #E0F2FE;

    border-color: #28516E;

    border-radius: 9px;
}


/* METRICS */

div[data-testid="stMetric"] {
    background: #102B46;

    padding: 15px;

    border-radius: 12px;

    border: 1px solid #24516D;
}


/* EXPANDERS */

details {
    background: #102B46;

    border: 1px solid #24516D;

    border-radius: 12px;
}


/* DIVIDERS */

hr {
    border-color: rgba(125,180,210,0.2);
}


/* GENERAL TEXT */

.stMarkdown,
p {
    color: #D5E8F7;
}


/* FOOTER */

.footer {
    text-align: center;
    color: #789BB5;
    font-size: 12px;
    margin-top: 25px;
    padding: 15px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# PREMIUM APPLICATION HEADER
# ==========================================================

st.markdown("""
<div class="hero">

    <div class="hero-tag">
        DIGITAL FORENSICS • EVIDENCE INTELLIGENCE
    </div>

    <h1>
        🔍 Digital Evidence Investigation System
    </h1>

    <p>
        Advanced Digital Evidence Investigation & Verification
        <br>
        Analyse. Verify. Investigate. Protect.
    </p>

</div>
""", unsafe_allow_html=True)


# ==========================================================
# OPENING WORKSPACE — TWO PANELS
# ==========================================================

investigation_col, upload_col = st.columns(
    [1, 1.15],
    gap="large"
)


# ==========================================================
# LEFT PANEL — INVESTIGATION MANAGEMENT
# ==========================================================

with investigation_col:

    with st.container(border=True):

        st.markdown("""
        <div class="panel-heading">
            🗂 Investigation Workspace
        </div>

        <div class="panel-description">
            Create and manage your digital evidence investigations.
        </div>
        """, unsafe_allow_html=True)


        st.subheader("Create New Investigation")

        with st.form("create_case_form"):

            case_title = st.text_input(
                "Case Title",
                placeholder="e.g. Digital Media Verification"
            )

            case_description = st.text_area(
                "Case Description",
                placeholder="Describe the investigation...",
                height=100
            )

            investigator = st.text_input(
                "Investigator Name",
                placeholder="Enter investigator name"
            )

            create_case_button = st.form_submit_button(
                "＋ Create Investigation",
                use_container_width=True
            )

            if create_case_button:

                if not case_title.strip() or not investigator.strip():

                    st.error(
                        "Case title and investigator name are required."
                    )

                else:

                    case_id = create_investigation_case(
                        case_title.strip(),
                        case_description.strip(),
                        investigator.strip()
                    )

                    st.success(
                        "Investigation case created successfully!"
                    )

                    st.write("**Case ID:**")
                    st.code(case_id)


        st.divider()

        st.subheader("Existing Investigations")

        cases = get_all_cases()

        if cases:

            for case in cases:

                with st.expander(
                    f'{case["case_title"]} · {case["status"]}'
                ):

                    st.write(
                        "**Case ID:**",
                        case["case_id"]
                    )

                    st.write(
                        "**Investigator:**",
                        case["investigator"]
                    )

                    st.write(
                        "**Description:**",
                        case["description"] or "No description"
                    )

                    st.write(
                        "**Created At:**",
                        case["created_at"]
                    )

                    case_evidence = get_case_evidence(
                        case["case_id"]
                    )

                    st.write(
                        "**Associated Evidence:**",
                        len(case_evidence)
                    )

                    if case_evidence:

                        for item in case_evidence:

                            st.caption(
                                f'{item["filename"]} '
                                f'({item["file_hash"][:12]}...)'
                            )

                    else:

                        st.caption(
                            "No evidence linked to this case yet."
                        )

                    new_status = st.selectbox(
                        "Investigation Status",
                        [
                            "Open",
                            "Under Investigation",
                            "Closed"
                        ],
                        index=[
                            "Open",
                            "Under Investigation",
                            "Closed"
                        ].index(case["status"])
                        if case["status"] in [
                            "Open",
                            "Under Investigation",
                            "Closed"
                        ] else 0,
                        key=f'status_{case["case_id"]}'
                    )

                    if st.button(
                        "Update Status",
                        key=f'update_{case["case_id"]}'
                    ):

                        update_case_status(
                            case["case_id"],
                            new_status
                        )

                        st.success("Case status updated.")

                        st.rerun()

        else:

            st.info(
                "No investigations yet. "
                "Create your first case above."
            )


# ==========================================================
# RIGHT PANEL — EVIDENCE UPLOAD
# ==========================================================

with upload_col:

    with st.container(border=True):

        st.markdown("""
        <div class="panel-heading">
            🔬 Evidence Submission
        </div>

        <div class="panel-description">
            Upload digital evidence for forensic examination.
        </div>

        <div style="
            background:linear-gradient(135deg,#0D3555,#124B68);
            padding:22px;
            border-radius:15px;
            margin-bottom:18px;
            text-align:center;
            border:1px solid #26749A;
        ">

            <div style="font-size:52px;">
                ☁️
            </div>

            <div style="
                font-size:20px;
                font-weight:750;
                color:#E0F2FE;
                margin-top:8px;
            ">
                Upload Digital Evidence
            </div>

            <div style="
                font-size:13px;
                color:#A5D8F3;
                margin-top:8px;
            ">
                Drag and drop your evidence into the area below
            </div>

        </div>
        """, unsafe_allow_html=True)


        uploaded_file = st.file_uploader(
            "Choose your evidence file",
            type=[
                "png",
                "jpg",
                "jpeg",
                "pdf",
                "mp4",
                "wav",
                "mp3"
            ],
            help=(
                "Supported formats: JPG, PNG, PDF, MP4, WAV and MP3"
            )
        )


        st.markdown("""
        <div style="
            display:flex;
            flex-wrap:wrap;
            gap:8px;
            margin-top:12px;
            margin-bottom:18px;
        ">

            <span style="
                background:#173C58;
                color:#7DD3FC;
                padding:7px 12px;
                border-radius:8px;
                font-size:12px;
            ">
                🖼 Images
            </span>

            <span style="
                background:#173C58;
                color:#7DD3FC;
                padding:7px 12px;
                border-radius:8px;
                font-size:12px;
            ">
                📄 Documents
            </span>

            <span style="
                background:#173C58;
                color:#7DD3FC;
                padding:7px 12px;
                border-radius:8px;
                font-size:12px;
            ">
                🎬 Videos
            </span>

            <span style="
                background:#173C58;
                color:#7DD3FC;
                padding:7px 12px;
                border-radius:8px;
                font-size:12px;
            ">
                🎵 Audio
            </span>

        </div>

        <div style="
            background:#0B263D;
            border-left:4px solid #2DD4BF;
            padding:14px;
            border-radius:9px;
            color:#B9D9E9;
            font-size:13px;
            line-height:1.8;
        ">

            <b style="color:#5EEAD4;">
                Investigation Capabilities
            </b>

            <br>
            ✓ SHA-256 integrity verification
            <br>
            ✓ Metadata and forensic analysis
            <br>
            ✓ AI-assisted manipulation assessment
            <br>
            ✓ Evidence tracking and investigation reports

        </div>
        """, unsafe_allow_html=True)


# ==========================================================
# FOOTER
# ==========================================================

st.markdown("""
<div class="footer">
    DIGITAL EVIDENCE INVESTIGATION SYSTEM
    &nbsp; • &nbsp;
    Secure Evidence Analysis Workspace
</div>
""", unsafe_allow_html=True)


# ==========================================================
# EVIDENCE ANALYSIS
# ==========================================================

if uploaded_file is not None:

    file_data = uploaded_file.getvalue()

    file_extension = uploaded_file.name.lower().split(".")[-1]

    analysis_results = {}
    metadata = {}
    assessment = None

    hash_verification = st.session_state.get(
        "hash_verification"
    )

    st.divider()

    st.header("🔍 Evidence Investigation Results")

    st.success("Evidence uploaded successfully!")


    # ======================================================
    # FILE INFORMATION
    # ======================================================

    st.subheader("File Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Filename",
        uploaded_file.name
    )

    col2.metric(
        "File Size",
        f"{uploaded_file.size / 1024:.2f} KB"
    )

    col3.metric(
        "File Type",
        uploaded_file.type or "Unknown"
    )

    st.divider()


    # ======================================================
    # FILE INTEGRITY VERIFICATION
    # ======================================================

    st.subheader("File Integrity Verification")

    file_hash = calculate_sha256(file_data)

    st.write("**SHA-256 Hash:**")

    st.code(file_hash)

    st.caption(
        "This hash can be used to verify whether the file "
        "has changed when compared with a trusted reference hash."
    )


    # ======================================================
    # EVIDENCE REGISTRATION AND RETRIEVAL
    # ======================================================

    if st.session_state.get("evidence_hash") != file_hash:

        existing_record = get_evidence_by_hash(file_hash)

        if existing_record is not None:

            evidence_record = {
                "Evidence ID": existing_record["evidence_id"],
                "Filename": existing_record["filename"],
                "SHA-256 Hash": existing_record["file_hash"],
                "File Size": existing_record["file_size"],
                "Registration Time (UTC)": existing_record[
                    "registration_time"
                ],
                "Custody History": []
            }

            st.info(
                "Previously registered evidence detected. "
                "Existing Evidence ID retrieved."
            )

        else:

            evidence_record = create_evidence_record(
                uploaded_file.name,
                file_hash,
                f"{uploaded_file.size / 1024:.2f} KB"
            )

            save_evidence_record(evidence_record)

            evidence_record = add_custody_event(
                evidence_record,
                "Investigator",
                "Evidence Uploaded",
                "Digital evidence submitted for forensic investigation."
            )

            save_custody_event(
                evidence_record["Evidence ID"],
                evidence_record["Custody History"][-1]
            )

        st.session_state["evidence_hash"] = file_hash

        st.session_state["evidence_record"] = evidence_record

        st.session_state["hash_verification"] = None

        hash_verification = None

    else:

        evidence_record = st.session_state["evidence_record"]


    # ======================================================
    # CASE ASSIGNMENT
    # ======================================================

    st.subheader("Assign Evidence to Investigation Case")

    cases = get_all_cases()

    if cases:

        case_options = {
            f'{case["case_title"]} ({case["case_id"][:8]})':
            case["case_id"]
            for case in cases
        }

        selected_case_label = st.selectbox(
            "Select Investigation Case",
            list(case_options.keys())
        )

        selected_case_id = case_options[selected_case_label]

        if st.button("Link Evidence to Case"):

            link_evidence_to_case(
                selected_case_id,
                evidence_record["Evidence ID"]
            )

            st.success(
                "Evidence successfully linked to the selected case."
            )

            st.rerun()

    else:

        st.info(
            "Create an investigation case above before assigning evidence."
        )

    st.divider()


    # ======================================================
    # TRUSTED REFERENCE HASH VERIFICATION
    # ======================================================

    st.subheader("Trusted Reference Hash Verification")

    reference_hash = st.text_input(
        "Enter the trusted reference SHA-256 hash",
        placeholder="Enter the 64-character SHA-256 hash"
    )

    if st.button("Verify File Integrity"):

        if not reference_hash.strip():

            st.warning("Please enter a reference hash.")

        elif not re.fullmatch(
            r"[a-fA-F0-9]{64}",
            reference_hash.strip()
        ):

            st.error(
                "Invalid SHA-256 hash. Please enter exactly "
                "64 hexadecimal characters."
            )

        else:

            hash_verification = verify_sha256(
                file_data,
                reference_hash
            )

            st.session_state["hash_verification"] = (
                hash_verification
            )

            evidence_record = add_custody_event(
                evidence_record,
                "Investigator",
                "Integrity Verification",
                hash_verification["Message"]
            )

            save_custody_event(
                evidence_record["Evidence ID"],
                evidence_record["Custody History"][-1]
            )

            st.session_state["evidence_record"] = evidence_record


    # DISPLAY VERIFICATION RESULT

    hash_verification = st.session_state.get(
        "hash_verification"
    )

    if hash_verification is not None:

        if hash_verification["Status"] == "Match":

            st.success(hash_verification["Message"])

        else:

            st.error(hash_verification["Message"])

    st.divider()


    # ======================================================
    # METADATA ANALYSIS
    # ======================================================

    st.subheader("Metadata Analysis")

    try:

        metadata = extract_metadata(
            file_data,
            uploaded_file.name
        )

        st.json(metadata)

    except Exception as error:

        st.error(f"Metadata extraction failed: {error}")

    st.divider()


    # ======================================================
    # IMAGE FORENSIC ANALYSIS
    # ======================================================

    if file_extension in ["png", "jpg", "jpeg"]:

        st.subheader("Image Forensic Analysis")

        image_results = {}
        ngiml_results = None

        try:

            image_results = analyze_image(file_data)

            ela_data = image_results.pop(
                "ELA Image",
                None
            )

            st.subheader("Traditional Image Analysis")

            st.json(image_results)

            if ela_data is not None:

                st.subheader(
                    "Error Level Analysis Visualization"
                )

                st.image(
                    ela_data,
                    caption="ELA visualization — inspect differences carefully",
                    use_container_width=True
                )

        except Exception as error:

            st.error(
                f"Traditional image analysis failed: {error}"
            )


        # NGIML AI DETECTION

        st.divider()

        st.subheader(
            "NGIML AI-Based Manipulation Detection"
        )

        st.caption(
            "NGIML uses a deep-learning model to estimate "
            "potentially manipulated image regions."
        )

        try:

            with st.spinner(
                "Running NGIML image analysis. This may take some time..."
            ):

                ngiml_results = cached_ngiml_detection(
                    file_data,
                    uploaded_file.name
                )

            st.success(
                "NGIML inference completed successfully."
            )

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                "Mean Probability",
                f'{ngiml_results["Mean Probability (%)"]}%'
            )

            metric2.metric(
                "Maximum Probability",
                f'{ngiml_results["Maximum Probability (%)"]}%'
            )

            metric3.metric(
                "Predicted Positive Area",
                f'{ngiml_results["Predicted Positive Area (%)"]}%'
            )

            st.write("**Model Information**")

            st.write(
                "Model:",
                ngiml_results["Model"]
            )

            st.write(
                "Checkpoint:",
                ngiml_results["Checkpoint"]
            )

            st.write(
                "Inference Device:",
                ngiml_results["Device"]
            )

            st.write(
                "Inference Mode:",
                ngiml_results["Inference Mode"]
            )

            st.divider()

            st.subheader(
                "AI Manipulation Localization Results"
            )

            probability_path = Path(
                ngiml_results["Probability Map"]
            )

            mask_path = Path(
                ngiml_results["Binary Mask"]
            )

            overlay_path = Path(
                ngiml_results["Overlay"]
            )

            image_col1, image_col2 = st.columns(2)

            with image_col1:

                st.image(
                    str(probability_path),
                    caption="NGIML Probability Map",
                    use_container_width=True
                )

            with image_col2:

                st.image(
                    str(mask_path),
                    caption="Predicted Binary Mask",
                    use_container_width=True
                )

            st.image(
                str(overlay_path),
                caption="Manipulation Localization Overlay",
                use_container_width=True
            )

            st.info(
                "NGIML highlights regions that its model considers "
                "potentially manipulated. Predictions may contain "
                "false positives or miss manipulations. They are not "
                "proof of forgery and require further investigation."
            )

            analysis_results["NGIML AI Detection"] = {
                key: str(value)
                if isinstance(value, Path)
                else value
                for key, value in ngiml_results.items()
            }

        except Exception as error:

            st.error(
                f"NGIML analysis could not be completed: {error}"
            )

            analysis_results["NGIML AI Detection"] = {
                "Status": "Unavailable",
                "Error": str(error)
            }

        if image_results:

            analysis_results["Traditional Image Analysis"] = (
                image_results
            )


    # ======================================================
    # DOCUMENT FORENSIC ANALYSIS
    # ======================================================

    elif file_extension == "pdf":

        st.subheader("Document Forensic Analysis")

        try:

            document_results = analyze_document(file_data)

            analysis_results = document_results

            st.json(document_results)

        except Exception as error:

            st.error(
                f"Document analysis failed: {error}"
            )


    # ======================================================
    # VIDEO FORENSIC ANALYSIS
    # ======================================================

    elif file_extension == "mp4":

        st.subheader("Video Forensic Analysis")

        try:

            video_results = analyze_video(file_data)

            analysis_results = video_results

            st.json(video_results)

        except Exception as error:

            st.error(
                f"Video analysis failed: {error}"
            )


    # ======================================================
    # AUDIO FORENSIC ANALYSIS AND AASIST
    # ======================================================

    elif file_extension in ["wav", "mp3"]:

        st.subheader("Audio Forensic Analysis")

        audio_results = {}


        # TRADITIONAL AUDIO ANALYSIS

        try:

            audio_results = analyze_audio(
                file_data,
                uploaded_file.name
            )

            st.subheader("Traditional Audio Analysis")

            st.json(audio_results)

            analysis_results["Traditional Audio Analysis"] = (
                audio_results
            )

        except Exception as error:

            st.error(
                f"Traditional audio analysis failed: {error}"
            )


        # AASIST AI AUDIO DETECTION

        st.divider()

        st.subheader(
            "AASIST AI-Based Audio Deepfake Detection"
        )

        st.caption(
            "AASIST analyses speech characteristics to estimate "
            "whether the audio resembles bona-fide or spoofed speech."
        )

        try:

            with st.spinner(
                "Running AASIST audio deepfake detection..."
            ):

                aasist_results = cached_audio_ai_detection(
                    file_data
                )

            st.success(
                "AASIST inference completed successfully."
            )

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                "Audio Duration",
                f'{aasist_results["Audio Duration (seconds)"]} sec'
            )

            metric2.metric(
                "Windows Analysed",
                aasist_results["Number of Windows Analysed"]
            )

            metric3.metric(
                "Average Bona-fide Raw Logit",
                aasist_results["Average Bona-fide Raw Logit"]
            )

            st.write(
                "**Model:**",
                aasist_results["Model"]
            )

            st.write(
                "**Sample Rate:**",
                aasist_results["Sample Rate"],
                "Hz"
            )

            st.write(
                "**Window Raw Logits:**",
                aasist_results["Window Raw Logits"]
            )

            st.write(
                "**Model Indication:**",
                aasist_results["Model Indication"]
            )

            st.info(
                aasist_results["Analysis Note"]
            )

            analysis_results["AASIST AI Audio Detection"] = (
                aasist_results
            )

        except Exception as error:

            st.error(
                f"AASIST audio detection could not be completed: {error}"
            )

            analysis_results["AASIST AI Audio Detection"] = {
                "Status": "Unavailable",
                "Error": str(error)
            }


    # ======================================================
    # OVERALL EVIDENCE ASSESSMENT
    # ======================================================

    st.divider()

    st.subheader("Overall Evidence Assessment")

    if analysis_results:

        assessment = assess_evidence(
            analysis_results
        )

        classification = assessment["Classification"]

        if classification == "Potentially Manipulated":

            st.warning(
                f"Assessment: {classification}"
            )

        elif classification == "Likely Genuine":

            st.success(
                f"Assessment: {classification}"
            )

        else:

            st.info(
                f"Assessment: {classification}"
            )

        st.write(
            "**Risk Level:**",
            assessment["Risk Level"]
        )

        st.write("**Reasons:**")

        for reason in assessment["Reason"]:

            st.write(f"- {reason}")

        if assessment.get("Observations"):

            st.write("**Observations:**")

            for observation in assessment["Observations"]:

                st.write(f"- {observation}")

        st.write("**Recommendation:**")

        st.write(
            assessment["Recommendation"]
        )

    else:

        st.warning(
            "Evidence assessment is unavailable because "
            "the analysis was unsuccessful."
        )


    # ======================================================
    # CHAIN OF CUSTODY
    # ======================================================

    st.divider()

    st.subheader("Chain of Custody")

    st.write("**Evidence ID:**")

    st.code(
        evidence_record["Evidence ID"]
    )

    custody_history = get_custody_history(
        evidence_record["Evidence ID"]
    )

    report_custody_history = []

    for event in custody_history:

        report_event = {
            "Event ID": event["event_id"],
            "Person": event["person"],
            "Action": event["action"],
            "Remarks": event["remarks"],
            "Timestamp (UTC)": event["timestamp"]
        }

        report_custody_history.append(
            report_event
        )

        with st.expander(
            f'{event["action"]} - {event["person"]}'
        ):

            st.write(
                "**Timestamp:**",
                event["timestamp"]
            )

            st.write(
                "**Remarks:**",
                event["remarks"]
            )

            st.write(
                "**Event ID:**",
                event["event_id"]
            )


    # ======================================================
    # PDF REPORT GENERATION
    # ======================================================

    st.divider()

    st.subheader(
        "Download Investigation Report"
    )

    if analysis_results:

        try:

            report_results = analysis_results.copy()

            report_results["Overall Evidence Assessment"] = (
                assessment
            )

            report_results["Chain of Custody"] = {
                "Evidence ID": evidence_record["Evidence ID"],
                "Filename": evidence_record["Filename"],
                "SHA-256 Hash": evidence_record["SHA-256 Hash"],
                "File Size": evidence_record["File Size"],
                "Registration Time (UTC)": evidence_record[
                    "Registration Time (UTC)"
                ],
                "Custody History": report_custody_history
            }

            if hash_verification is not None:

                report_results["Hash Verification"] = (
                    hash_verification
                )

            pdf_report = generate_pdf_report(
                filename=uploaded_file.name,
                file_size=f"{uploaded_file.size / 1024:.2f} KB",
                file_hash=file_hash,
                metadata=metadata,
                analysis_results=report_results
            )

            st.download_button(
                label="Download Forensic Report",
                data=pdf_report,
                file_name="Digital_Forensic_Report.pdf",
                mime="application/pdf"
            )

        except Exception as error:

            st.error(
                f"Report generation failed: {error}"
            )

    else:

        st.warning(
            "A complete forensic report cannot be generated "
            "because the analysis was unsuccessful."
        )
