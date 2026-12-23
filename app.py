
from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename
from PIL import Image, UnidentifiedImageError
from studio.services.image_processor import create_white_background
from pathlib import Path
import uuid
import time
import io
import zipfile


app = Flask(__name__)

UPLOAD_FOLDER = Path("uploads")
OUTPUT_FOLDER = Path("outputs")

UPLOAD_FOLDER.mkdir(exist_ok=True)
OUTPUT_FOLDER.mkdir(exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

MAX_BATCH_SIZE = 20
# COST CONTROL CONFIGURATION

MAX_RUN_COST_USD = 1.00

ESTIMATED_COST_PER_IMAGE_USD = 0.11

VERTEX_AI_MODEL = "gemini-3.1-flash-image"

VERTEX_AI_ENABLED = False
# COST CONTROL CONFIGURATION

MAX_RUN_COST_USD = 1.00

# Conservative planning estimate for 2K output
ESTIMATED_COST_PER_IMAGE_USD = 0.11

VERTEX_AI_MODEL = "gemini-3.1-flash-image"

# Solid colour presets
BACKGROUND_COLORS = {
    "white": (255, 255, 255),
    "beige": (245, 235, 220),
    "grey": (235, 235, 235),
    "blue": (220, 235, 250)
}

def estimate_batch_cost(image_count):

    if ESTIMATED_COST_PER_IMAGE_USD is None:
        return None

    return image_count * ESTIMATED_COST_PER_IMAGE_USD


def check_run_cost(image_count):

    estimated_cost = estimate_batch_cost(image_count)

    if estimated_cost is None:
        return True, None

    if estimated_cost > MAX_RUN_COST_USD:
        return False, estimated_cost

    return True, estimated_cost
# RETRY FUNCTION
def process_with_retry(
    input_path,
    output_path,
    background_color,
    aspect_ratio,
    resolution,
    add_shadow,
    background_style
):

    max_attempts = 2

    for attempt in range(1, max_attempts + 1):

        try:

            print(
                f"Processing attempt {attempt}/{max_attempts}"
            )

            create_white_background(
                input_path,
                output_path,
                background_color=background_color,
                aspect_ratio=aspect_ratio,
                resolution=resolution,
                add_shadow=add_shadow,
                background_style=background_style
            )

            print("Image processing successful!")
            return

        except ValueError:
            raise

        except Exception as error:

            app.logger.warning(
                "Processing attempt %s failed: %s",
                attempt,
                error
            )

            if attempt == max_attempts:
                raise

            print("Temporary failure. Retrying in 1 second...")

            time.sleep(1)


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# BATCH IMAGE UPLOAD
@app.route("/upload", methods=["POST"])
def upload():

    files = request.files.getlist("product_images")

    if not files or all(not file.filename for file in files):
        return "Please select at least one image.", 400

    if len(files) > MAX_BATCH_SIZE:
        return "You can upload a maximum of 20 images at a time.", 400

    # Read user selections
    background_style = request.form.get(
        "background_style", "solid"
    )

    color = request.form.get(
        "background_color", "white"
    )

    aspect_ratio = request.form.get(
        "aspect_ratio", "square"
    )

    resolution = request.form.get(
        "resolution", "standard"
    )

    add_shadow = request.form.get("add_shadow") == "on"

    # Validate selections
    if background_style not in {"solid", "studio"}:
        return "Invalid background style.", 400

    if background_style == "solid" and color not in BACKGROUND_COLORS:
        return "Invalid background colour.", 400

    if aspect_ratio not in {"square", "portrait"}:
        return "Invalid aspect ratio.", 400

    if resolution not in {"standard", "high"}:
        return "Invalid resolution.", 400

            # Set background colour
    background_color = (
        BACKGROUND_COLORS[color]
        if background_style == "solid"
        else (255, 255, 255)
    )

    # COST CONTROL
    if VERTEX_AI_ENABLED:

        image_count = sum(
            1 for file in files if file.filename
        )

        allowed, estimated_cost = check_run_cost(image_count)

        if not allowed:
            return (
                f"Batch rejected! Estimated cost is "
                f"${estimated_cost:.2f}, exceeding the "
                f"${MAX_RUN_COST_USD:.2f} per-run limit.",
                400
            )

        print(
            f"Estimated batch cost: ${estimated_cost:.2f}"
        )

    successful_images = []
    results = []

    # Process each image separately
    for index, file in enumerate(files, start=1):

        if not file.filename:
            continue

        filename = secure_filename(file.filename)

        if "." not in filename:
            results.append(
                f"{filename}: FAILED - Invalid filename"
            )
            continue

        extension = filename.rsplit(".", 1)[-1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            results.append(
                f"{filename}: FAILED - Unsupported file type"
            )
            continue

        unique_id = uuid.uuid4().hex

        input_path = UPLOAD_FOLDER / f"{unique_id}.{extension}"

        output_path = OUTPUT_FOLDER / f"{unique_id}.png"

        try:

            print(
                f"\nProcessing image {index}/{len(files)}: {filename}"
            )

            file.save(input_path)

            # Validate uploaded image
            with Image.open(input_path) as img:
                img.verify()

            # Process image with retry
            process_with_retry(
                input_path,
                output_path,
                background_color,
                aspect_ratio,
                resolution,
                add_shadow,
                background_style
            )

            successful_images.append(
                (output_path, filename)
            )

            results.append(
                f"{filename}: SUCCESS"
            )

        except (
            UnidentifiedImageError,
            Image.DecompressionBombError
        ):

            results.append(
                f"{filename}: FAILED - Invalid or unsupported image"
            )

        except Exception as error:

            app.logger.exception(
                "Failed to process %s",
                filename
            )

            results.append(
                f"{filename}: FAILED - {str(error)}"
            )

        finally:

            if input_path.exists():
                input_path.unlink()

    # If all images failed
    if not successful_images:

        return "\n".join(results), 400

    # Create ZIP containing successful images and report
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(
        zip_buffer,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zip_file:

        for output_path, original_name in successful_images:

            safe_name = secure_filename(
                original_name.rsplit(".", 1)[0]
            )

            zip_file.write(
                output_path,
                arcname=f"processed_{safe_name}.png"
            )

        zip_file.writestr(
            "processing_report.txt",
            "\n".join(results)
        )

    zip_buffer.seek(0)

    print("\n----- BATCH PROCESSING REPORT -----")

    for result in results:
        print(result)

    print(
        f"\nSuccessful images: {len(successful_images)}"
    )

    print(
        f"Failed images: {len(results) - len(successful_images)}"
    )

    return send_file(
        zip_buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name="product_images_batch.zip"
    )


# FILE SIZE ERROR
@app.errorhandler(413)
def file_too_large(error):

    return (
        "Upload is too large. Maximum total upload size is 200 MB.",
        413
    )


# RUN APPLICATION
if __name__ == "__main__":

    app.run(debug=True)
