import os
import uuid
from PIL import Image
from typing import List, Optional, Tuple

STATIC_DIR = os.getenv("STATIC_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static"))
FIGURES_DIR = os.path.join(STATIC_DIR, "figures")
os.makedirs(FIGURES_DIR, exist_ok=True)

def crop_figure_from_image(image_path: str, bbox: List[float], padding: int = 10) -> Optional[str]:
    """
    Crops a figure from the target image given normalized bounding box coordinates [ymin, xmin, ymax, xmax].
    Coordinates can be in range 0..1000 (Gemini default) or 0.0..1.0.
    Returns relative URL path to the saved figure snippet.
    Raises RuntimeError with a descriptive message on failure (instead of silently returning None).
    """
    if not os.path.exists(image_path):
        raise RuntimeError(f"Image file not found on server: {image_path}")

    if len(bbox) < 4:
        raise RuntimeError(f"bbox must have 4 values [ymin, xmin, ymax, xmax], got: {bbox}")

    with Image.open(image_path) as img:
        img.load()  # force-load so we catch corrupt images early
        width, height = img.size
        ymin, xmin, ymax, xmax = bbox[0], bbox[1], bbox[2], bbox[3]

        # Detect coordinate scale (0..1000 vs 0.0..1.0)
        if ymax > 1.0 or xmax > 1.0 or ymin > 1.0 or xmin > 1.0:
            # Scale 0..1000
            top    = int((ymin / 1000.0) * height)
            left   = int((xmin / 1000.0) * width)
            bottom = int((ymax / 1000.0) * height)
            right  = int((xmax / 1000.0) * width)
        else:
            # Scale 0.0..1.0
            top    = int(ymin * height)
            left   = int(xmin * width)
            bottom = int(ymax * height)
            right  = int(xmax * width)

        # Apply padding
        left   = max(0, left   - padding)
        top    = max(0, top    - padding)
        right  = min(width,  right  + padding)
        bottom = min(height, bottom + padding)

        # Sanity checks
        if right <= left or bottom <= top:
            raise RuntimeError(
                f"Crop box is invalid after clamping (left={left}, top={top}, right={right}, bottom={bottom}). "
                f"Raw bbox={bbox}, image size={width}x{height}."
            )
        if (right - left) < 5 or (bottom - top) < 5:
            raise RuntimeError(
                f"Crop area is too small ({right - left}x{bottom - top} px). "
                "Please draw a larger selection."
            )

        cropped = img.crop((left, top, right, bottom))

        # JPEG does not support alpha channels — convert RGBA/P → RGB
        if cropped.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", cropped.size, (255, 255, 255))
            if cropped.mode == "P":
                cropped = cropped.convert("RGBA")
            background.paste(cropped, mask=cropped.split()[-1] if cropped.mode in ("RGBA", "LA") else None)
            cropped = background
        elif cropped.mode != "RGB":
            cropped = cropped.convert("RGB")

        # Save cropped figure
        filename = f"fig_{uuid.uuid4().hex[:10]}.jpg"
        output_path = os.path.join(FIGURES_DIR, filename)
        cropped.save(output_path, "JPEG", quality=92)

        # Automatically upload to Supabase Storage if environment variables are configured
        try:
            supabase_url = os.getenv("SUPABASE_URL")
            supabase_key = os.getenv("SUPABASE_ANON_KEY")
            if supabase_url and supabase_key and supabase_url != "YOUR_SUPABASE_URL_HERE":
                from backend.services.supabase_service import upload_figure
                public_url = upload_figure(output_path)
                if public_url:
                    print(f"[Cropper] Successfully uploaded crop to Supabase: {public_url}")
                    return public_url
        except Exception as e:
            print(f"[Cropper] Auto-upload to Supabase failed, falling back to local path: {e}")

        return f"/static/figures/{filename}"
