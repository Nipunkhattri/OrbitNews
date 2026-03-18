"""
agents/image_agent.py — Generates a relevant cover image using Google Gemini.

Uses gemini-3.1-flash-image to create a news-appropriate image
based on the article headline, summary and category.
Images are uploaded to Cloudinary for production-ready hosting.
"""

import logging
import base64
import asyncio
import io
from datetime import datetime

from config import settings

logger = logging.getLogger(__name__)


def _configure_cloudinary():
    """Configure Cloudinary SDK with credentials from settings."""
    import cloudinary

    cloudinary.config(
        cloud_name=settings.cloudinary_cloud_name,
        api_key=settings.cloudinary_api_key,
        api_secret=settings.cloudinary_api_secret,
        secure=True,
    )


def _upload_to_cloudinary(img_bytes: bytes, public_id: str) -> str:
    """Upload image bytes to Cloudinary and return the secure URL."""
    import cloudinary.uploader

    _configure_cloudinary()
    result = cloudinary.uploader.upload(
        io.BytesIO(img_bytes),
        public_id=public_id,
        folder="samachar-news",
        resource_type="image",
        overwrite=True,
    )
    return result["secure_url"]


async def generate_news_image(headline: str, summary: str, category: str = "") -> str | None:
    """
    Generates a news cover image using Google Gemini gemini-3.1-flash-image.
    Uploads the image to Cloudinary and returns the secure URL,
    or None if generation fails.
    """
    if not settings.google_api_key:
        logger.warning("GOOGLE_API_KEY not set — skipping image generation")
        return None

    if not settings.cloudinary_cloud_name:
        logger.warning("CLOUDINARY_CLOUD_NAME not set — skipping image upload")
        return None

    prompt = (
        f"Generate a professional editorial news photograph for a news article. "
        f"Category: {category}. "
        f"Headline: {headline}. "
        f"{summary[:300]}. "
        f"Style: photojournalism, cinematic lighting, no text, no logos, "
        f"no watermarks, high resolution, dramatic composition."
    )

    try:
        import google.generativeai as genai

        genai.configure(api_key=settings.google_api_key)

        def _generate() -> str | None:
            model = genai.GenerativeModel("gemini-3.1-flash-image-preview")
            response = model.generate_content(prompt)

            for part in response.candidates[0].content.parts:
                if hasattr(part, "inline_data") and part.inline_data:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    public_id = f"news_{timestamp}"

                    img_bytes = part.inline_data.data
                    if isinstance(img_bytes, str):
                        img_bytes = base64.b64decode(img_bytes)

                    # Upload to Cloudinary
                    url = _upload_to_cloudinary(img_bytes, public_id)
                    return url

            return None

        loop = asyncio.get_event_loop()
        image_url = await loop.run_in_executor(None, _generate)

        if image_url:
            logger.info(f"Image generated and uploaded: {image_url}")
        else:
            logger.warning("gemini-3.1-flash-image returned no image data")

        return image_url

    except Exception as e:
        logger.error(f"Image generation failed: {e}")
        return None
