
import cv2
import numpy as np
import tempfile
import os


def analyze_video(file_data):

    results = {
        "Analysis": [],
        "Frame Analysis": {},
        "Temporal Analysis": {},
        "Scene Transition Analysis": {},
        "Keyframes": []
    }

    temp_path = None
    video = None

    try:

        # Save Uploaded Video Temporarily

        with tempfile.NamedTemporaryFile(
            suffix=".mp4",
            delete=False
        ) as temp_file:

            temp_file.write(file_data)
            temp_path = temp_file.name

        video = cv2.VideoCapture(temp_path)

        if not video.isOpened():

            raise ValueError(
                "Unable to open video file."
            )

        # Video Properties

        frame_count = int(
            video.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        fps = video.get(cv2.CAP_PROP_FPS)

        width = int(
            video.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        height = int(
            video.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        duration = (
            frame_count / fps
            if fps > 0 else 0
        )

        results["Total Frames"] = frame_count

        results["Frame Rate (FPS)"] = round(
            fps, 2
        )

        results["Resolution"] = (
            f"{width} x {height}"
        )

        results["Duration (Seconds)"] = round(
            duration, 2
        )

        if frame_count <= 0:

            raise ValueError(
                "No video frames found."
            )

        # Frame Sampling

        max_samples = 120

        sample_count = min(
            frame_count,
            max_samples
        )

        sample_positions = np.linspace(
            0,
            frame_count - 1,
            sample_count,
            dtype=int
        )

        previous_frame = None

        duplicate_frames = 0
        black_frames = 0
        blurry_frames = 0
        scene_changes = 0

        difference_scores = []
        brightness_scores = []
        sharpness_scores = []

        keyframe_positions = []

        # Process Sampled Frames

        for position in sample_positions:

            video.set(
                cv2.CAP_PROP_POS_FRAMES,
                int(position)
            )

            success, frame = video.read()

            if not success:
                continue

            gray = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2GRAY
            )

            resized = cv2.resize(
                gray,
                (64, 64)
            )

            # Brightness Analysis

            brightness = float(
                np.mean(gray)
            )

            brightness_scores.append(
                brightness
            )

            if brightness < 5:

                black_frames += 1

            # Sharpness Analysis

            sharpness = float(
                cv2.Laplacian(
                    gray,
                    cv2.CV_64F
                ).var()
            )

            sharpness_scores.append(
                sharpness
            )

            if sharpness < 20:

                blurry_frames += 1

            # Frame Difference Analysis

            if previous_frame is not None:

                difference = float(
                    np.mean(
                        cv2.absdiff(
                            previous_frame,
                            resized
                        )
                    )
                )

                difference_scores.append(
                    difference
                )

                if difference < 0.5:

                    duplicate_frames += 1

                # Scene Transition Detection

                if difference > 35:

                    scene_changes += 1

            previous_frame = resized

            # Select Keyframes

            if (
                len(keyframe_positions) < 5
                and (
                    len(keyframe_positions) == 0
                    or int(position) - keyframe_positions[-1]
                    >= max(1, frame_count // 5)
                )
            ):

                keyframe_positions.append(
                    int(position)
                )

        # Frame Analysis Results

        results["Frame Analysis"] = {

            "Frames Sampled": len(brightness_scores),

            "Duplicate Consecutive Sampled Frames": (
                duplicate_frames
            ),

            "Nearly Black Sampled Frames": (
                black_frames
            ),

            "Potentially Blurry Sampled Frames": (
                blurry_frames
            ),

            "Average Frame Difference": round(
                float(np.mean(difference_scores)), 2
            ) if difference_scores else 0,

            "Average Brightness": round(
                float(np.mean(brightness_scores)), 2
            ) if brightness_scores else 0,

            "Brightness Variation": round(
                float(np.std(brightness_scores)), 2
            ) if brightness_scores else 0,

            "Average Sharpness": round(
                float(np.mean(sharpness_scores)), 2
            ) if sharpness_scores else 0

        }

        # Temporal Consistency Analysis

        results["Temporal Analysis"] = {

            "Frame Difference Variation": round(
                float(np.std(difference_scores)), 2
            ) if difference_scores else 0,

            "Minimum Frame Difference": round(
                float(np.min(difference_scores)), 2
            ) if difference_scores else 0,

            "Maximum Frame Difference": round(
                float(np.max(difference_scores)), 2
            ) if difference_scores else 0,

            "Brightness Consistency": (
                "High variation"
                if brightness_scores
                and np.std(brightness_scores) > 60
                else "No unusually high brightness variation detected"
            )

        }

        # Scene Transition Analysis

        results["Scene Transition Analysis"] = {

            "Potential Scene Changes": scene_changes,

            "Detection Method": (
                "Mean absolute difference between consecutive "
                "sampled grayscale frames"
            )

        }

        # Keyframe Information

        results["Keyframes"] = [

            {
                "Frame Number": position,
                "Timestamp (Seconds)": round(
                    position / fps, 2
                ) if fps > 0 else 0
            }

            for position in keyframe_positions

        ]

        # Observations

        results["Analysis"].append(
            "Video properties extracted successfully."
        )

        results["Analysis"].append(
            "Sampled frames analysed for brightness, sharpness and similarity."
        )

        results["Analysis"].append(
            "Temporal consistency and potential scene transitions examined."
        )

        results["Analysis"].append(
            "Representative keyframe positions identified for further inspection."
        )

        results["Analysis"].append(
            "Unusual frame differences, brightness changes, duplicate frames "
            "or low sharpness may result from normal recording conditions "
            "or legitimate editing."
        )

        results["Analysis"].append(
            "These statistical checks do not independently establish "
            "video authenticity or manipulation."
        )

        results["Analysis"].append(
            "Dedicated AI-based video deepfake detection and "
            "frame-level manipulation localization are not currently "
            "integrated into this module."
        )

    except Exception as error:

        results["Error"] = str(error)

        results["Analysis"].append(
            "Unable to analyse this video."
        )

    finally:

        if video is not None:

            video.release()

        if temp_path and os.path.exists(temp_path):

            os.remove(temp_path)

    return results
