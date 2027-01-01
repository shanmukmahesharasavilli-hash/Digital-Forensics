
def assess_evidence(analysis_results):

    assessment = {
        "Final Verdict": "SAFE",
        "Classification": "Inconclusive",
        "Risk Level": "Low",
        "Reason": [],
        "Observations": [],
        "Recommendation": ""
    }

    suspicious_findings = []
    confirmed_manipulation = []
    fraud_indicators = []

    # --------------------------------------------------
    # 1. PDF STRUCTURAL ANALYSIS
    # --------------------------------------------------

    suspicious_indicators = analysis_results.get(
        "Suspicious Indicators", []
    )

    if suspicious_indicators:

        for indicator in suspicious_indicators:

            if isinstance(indicator, dict):

                feature = indicator.get(
                    "Feature", "Unknown indicator"
                )

            else:

                feature = str(indicator)

            suspicious_findings.append(
                f"Suspicious PDF structural indicator: {feature}"
            )

            assessment["Observations"].append(
                f"PDF indicator detected: {feature}"
            )

    # --------------------------------------------------
    # 2. TRADITIONAL IMAGE ANALYSIS
    # --------------------------------------------------

    image_data = analysis_results.get(
        "Traditional Image Analysis", analysis_results
    )

    if isinstance(image_data, dict):

        if "ELA Average Difference" in image_data:

            assessment["Observations"].append(
                "Image ELA score: "
                + str(image_data["ELA Average Difference"])
            )

            assessment["Observations"].append(
                "ELA differences require expert interpretation."
            )

    # --------------------------------------------------
    # 3. NGIML IMAGE AI ANALYSIS
    # --------------------------------------------------

    ngiml_data = analysis_results.get(
        "NGIML AI Detection",
        analysis_results.get(
            "NGIML AI Image Detection", {}
        )
    )

    if isinstance(ngiml_data, dict) and ngiml_data:

        mean_score = ngiml_data.get(
            "Mean Probability (%)"
        )

        max_score = ngiml_data.get(
            "Maximum Probability (%)"
        )

        positive_area = ngiml_data.get(
            "Predicted Positive Area (%)"
        )

        if mean_score is not None:

            assessment["Observations"].append(
                f"NGIML mean model output: {mean_score}%"
            )

        if max_score is not None:

            assessment["Observations"].append(
                f"NGIML maximum model output: {max_score}%"
            )

        if positive_area is not None:

            assessment["Observations"].append(
                f"NGIML predicted positive area: {positive_area}%"
            )

        try:

            if (
                mean_score is not None
                and max_score is not None
                and positive_area is not None
                and float(max_score) >= 50
                and float(positive_area) > 0
            ):

                suspicious_findings.append(
                    "NGIML identified regions with elevated "
                    "manipulation prediction scores."
                )

        except (ValueError, TypeError):

            assessment["Observations"].append(
                "NGIML numerical results could not be interpreted."
            )

        assessment["Observations"].append(
            "NGIML predictions require visual verification "
            "and do not independently prove manipulation."
        )

    # --------------------------------------------------
    # 4. VIDEO ANALYSIS
    # --------------------------------------------------

    video_data = analysis_results.get(
        "Frame Analysis", {}
    )

    if isinstance(video_data, dict) and video_data:

        assessment["Observations"].append(
            "Video frame sampling and temporal analysis completed."
        )

        duplicate_frames = video_data.get(
            "Duplicate Consecutive Sampled Frames"
        )

        if duplicate_frames is not None:

            assessment["Observations"].append(
                "Similar consecutive sampled frames: "
                + str(duplicate_frames)
            )

        black_frames = video_data.get(
            "Nearly Black Sampled Frames"
        )

        if black_frames is not None:

            assessment["Observations"].append(
                "Nearly black sampled frames: "
                + str(black_frames)
            )

        assessment["Observations"].append(
            "Video frame anomalies are indicators for investigation, "
            "not proof of manipulation."
        )

    # --------------------------------------------------
    # 5. TRADITIONAL AUDIO ANALYSIS
    # --------------------------------------------------

    audio_data = analysis_results.get(
        "Traditional Audio Analysis", analysis_results
    )

    if isinstance(audio_data, dict):

        signal_data = audio_data.get(
            "Signal Analysis", {}
        )

        if isinstance(signal_data, dict) and signal_data:

            assessment["Observations"].append(
                "Traditional audio signal measurements were extracted."
            )

            if "Low-Energy Sections (%)" in signal_data:

                assessment["Observations"].append(
                    "Low-energy sections: "
                    + str(
                        signal_data["Low-Energy Sections (%)"]
                    )
                    + "%"
                )

    # --------------------------------------------------
    # 6. AASIST AUDIO AI ANALYSIS
    # --------------------------------------------------

    aasist_data = analysis_results.get(
        "AASIST AI Audio Detection", {}
    )

    if isinstance(aasist_data, dict) and aasist_data:

        raw_logit = aasist_data.get(
            "Average Bona-fide Raw Logit"
        )

        if raw_logit is not None:

            assessment["Observations"].append(
                "AASIST average bona-fide raw logit: "
                + str(raw_logit)
            )

            assessment["Observations"].append(
                "AASIST model indication: "
                + str(
                    aasist_data.get(
                        "Model Indication", "Unavailable"
                    )
                )
            )

            assessment["Observations"].append(
                "AASIST scores are raw model outputs, "
                "not calibrated probabilities."
            )

            assessment["Observations"].append(
                "Audio deepfake predictions require validation "
                "against known genuine and spoofed samples."
            )

        elif aasist_data.get("Status") == "Unavailable":

            assessment["Observations"].append(
                "AASIST detection unavailable: "
                + str(
                    aasist_data.get(
                        "Error", "Unknown error"
                    )
                )
            )

    # --------------------------------------------------
    # 7. GENERAL ANALYSIS OBSERVATIONS
    # --------------------------------------------------

    general_analysis = analysis_results.get(
        "Analysis", []
    )

    if isinstance(general_analysis, list):

        for item in general_analysis:

            assessment["Observations"].append(
                str(item)
            )

    # --------------------------------------------------
    # 8. FINAL VERDICT
    # --------------------------------------------------

    if fraud_indicators:

        assessment["Final Verdict"] = "FRAUDULENT"
        assessment["Classification"] = "Potentially Fraudulent"
        assessment["Risk Level"] = "Critical"

        assessment["Reason"].extend(
            fraud_indicators
        )

        assessment["Recommendation"] = (
            "Preserve the evidence and conduct a formal investigation "
            "into the suspected fraudulent activity."
        )

    elif confirmed_manipulation:

        assessment["Final Verdict"] = "FAKE"
        assessment["Classification"] = "Manipulation Confirmed"
        assessment["Risk Level"] = "High"

        assessment["Reason"].extend(
            confirmed_manipulation
        )

        assessment["Recommendation"] = (
            "Preserve the original evidence and document the "
            "confirmed manipulation findings."
        )

    elif suspicious_findings:

        assessment["Final Verdict"] = "SUSPICIOUS"
        assessment["Classification"] = "Potentially Manipulated"
        assessment["Risk Level"] = "Elevated"

        assessment["Reason"].extend(
            suspicious_findings
        )

        assessment["Recommendation"] = (
            "Inspect the highlighted regions and compare the evidence "
            "with trusted original sources before reaching a conclusion."
        )

    else:

        assessment["Final Verdict"] = "SAFE"
        assessment["Classification"] = "No Significant Indicators Detected"
        assessment["Risk Level"] = "Low"

        assessment["Reason"].append(
            "No significant suspicious indicators were detected "
            "by the currently implemented forensic checks."
        )

        assessment["Recommendation"] = (
            "No significant indicators were detected. However, "
            "verify the evidence against trusted sources because "
            "automated checks cannot guarantee authenticity."
        )

    # --------------------------------------------------
    # 9. FINAL LIMITATION
    # --------------------------------------------------

    assessment["Reason"].append(
        "Automated forensic and AI predictions do not independently "
        "establish authenticity, intent or fraudulent activity."
    )

    return assessment
