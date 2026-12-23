import numpy as np
from rembg import remove
from PIL import Image, ImageFilter, ImageDraw
from io import BytesIO



def create_studio_background(width, height):

    from PIL import Image, ImageDraw, ImageFilter
    import math

    # Create studio canvas
    background = Image.new(
        "RGB",
        (width, height),
        (225, 228, 234)
    )

    draw = ImageDraw.Draw(background)

    # Wall and floor separation
    horizon = int(height * 0.70)

    # WALL: vertical gradient
    for y in range(horizon):

        ratio = y / horizon

        r = int(242 - ratio * 22)
        g = int(244 - ratio * 22)
        b = int(248 - ratio * 20)

        draw.line(
            (0, y, width, y),
            fill=(r, g, b)
        )

    # FLOOR: separate darker studio floor
    for y in range(horizon, height):

        ratio = (y - horizon) / (height - horizon)

        r = int(210 - ratio * 24)
        g = int(215 - ratio * 24)
        b = int(223 - ratio * 24)

        draw.line(
            (0, y, width, y),
            fill=(r, g, b)
        )

    # Soft transition between wall and floor
    background = background.filter(
        ImageFilter.GaussianBlur(radius=3)
    )

    # Add visible spotlight
    spotlight = Image.new(
        "RGBA",
        (width, height),
        (0, 0, 0, 0)
    )

    spotlight_draw = ImageDraw.Draw(spotlight)

    spotlight_draw.ellipse(
        (
            int(width * 0.12),
            int(height * 0.04),
            int(width * 0.88),
            int(height * 0.82)
        ),
        fill=(255, 255, 255, 110)
    )

    spotlight = spotlight.filter(
        ImageFilter.GaussianBlur(
            radius=int(width * 0.12)
        )
    )

    background = Image.alpha_composite(
        background.convert("RGBA"),
        spotlight
    )

    return background



def create_white_background(
    input_path,
    output_path,
    background_color=(255, 255, 255),
    aspect_ratio="square",
    resolution="standard",
    add_shadow=False,
    background_style="solid"
):

    # STEP 1: Read original product
    original = Image.open(input_path).convert("RGB")

    # STEP 2: Generate product mask
    with open(input_path, "rb") as file:
        image_bytes = file.read()

    result = remove(image_bytes)

    # STEP 3: Extract transparency
    segmented = Image.open(BytesIO(result)).convert("RGBA")

    if segmented.size != original.size:
        segmented = segmented.resize(original.size)

    mask = segmented.getchannel("A")

    # STEP 4: Preserve original product pixels
    product = original.convert("RGBA")
    product.putalpha(mask)

    # STEP 5: Aspect ratio
    ratios = {
        "square": (1, 1),
        "portrait": (4, 5)
    }

    if aspect_ratio not in ratios:
        raise ValueError("Invalid aspect ratio")

    ratio_w, ratio_h = ratios[aspect_ratio]

    # STEP 6: Resolution
    resolutions = {
        "standard": 800,
        "high": 1600
    }

    if resolution not in resolutions:
        raise ValueError("Invalid resolution")

    width = resolutions[resolution]
    height = int(width * ratio_h / ratio_w)

    # STEP 7: Fit product inside canvas
    product.thumbnail((width - 100, height - 100))

    # STEP 8: Select background
    if background_style == "studio":

        background = create_studio_background(
            width,
            height
        )

    elif background_style == "solid":

        background = Image.new(
            "RGBA",
            (width, height),
            background_color + (255,)
        )
    elif background_style == "solid":

        background = Image.new(
            "RGBA",
            (width, height),
            background_color + (255,)
        )

    else:
        raise ValueError("Invalid background style")

    # STEP 9: Calculate product position
    x = (width - product.width) // 2
    y = (height - product.height) // 2

    # STEP 10: Generate shadow
    if add_shadow:

        shadow_mask = Image.new("L", (width, height), 0)

        shadow_mask.paste(
            product.getchannel("A"),
            (x + 15, y + 30)
        )

        shadow_mask = shadow_mask.filter(
            ImageFilter.GaussianBlur(radius=30)
        )

        shadow_mask = shadow_mask.point(
            lambda pixel: int(pixel * 0.45)
        )

        shadow_layer = Image.new(
            "RGBA",
            (width, height),
            (50, 50, 50, 0)
        )

        shadow_layer.putalpha(shadow_mask)

        background = Image.alpha_composite(
            background,
            shadow_layer
        )

    # STEP 11: Place original product
    background.alpha_composite(product, (x, y))
    
    
    # STEP 12: Verify product preservation

    product_array = np.array(product.convert("RGB"))

    mask_array = np.array(product.getchannel("A"))

    # Extract the area containing the product
    output_region = background.crop(
        (x, y, x + product.width, y + product.height)
    )

    output_array = np.array(output_region.convert("RGB"))

    # Check fully opaque product pixels
    opaque_pixels = mask_array == 255

    if not np.any(opaque_pixels):
        raise ValueError("No fully opaque product pixels found")

    unchanged = np.array_equal(
        product_array[opaque_pixels],
        output_array[opaque_pixels]
    )

    print("\n----- PRESERVATION CHECK -----", flush=True)
    print("Product preservation check:", unchanged, flush=True)

    if not unchanged:
        raise ValueError("Product preservation check failed")


    # STEP 12: Save output
    final_image = background.convert("RGB")

    final_image.save(output_path, format="PNG")

    print("Background style:", background_style)
    print("Shadow enabled:", add_shadow)
    print("Aspect ratio:", aspect_ratio)
    print("Resolution:", resolution)
    print("Output dimensions:", final_image.size)

    return output_path
