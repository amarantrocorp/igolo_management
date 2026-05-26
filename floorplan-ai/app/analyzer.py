import base64
from io import BytesIO
import json
import logging
import re

import httpx
from PIL import Image

from .config import settings
from .schemas import FloorPlanAnalysis

logger = logging.getLogger(__name__)

# ── Room & Item catalog (mirrors frontend constants) ──

ROOM_CATALOG = {
    "LIVING_ROOM": {
        "label": "Living Room",
        "items": ["tv_unit", "sofa_back_panel", "storage_display", "shoe_rack", "false_ceiling", "accent_wall", "cove_lighting"],
    },
    "DINING_AREA": {
        "label": "Dining Area",
        "items": ["crockery_unit", "bar_counter", "false_ceiling", "wall_panel"],
    },
    "KITCHEN": {
        "label": "Kitchen",
        "items": ["base_cabinet", "wall_cabinet", "tall_unit", "countertop", "backsplash", "breakfast_counter", "loft_storage"],
    },
    "UTILITY": {
        "label": "Utility",
        "items": ["utility_cabinet", "wall_shelf", "loft_storage"],
    },
    "MASTER_BEDROOM": {
        "label": "Master Bedroom",
        "items": ["wardrobe", "bed_back_panel", "dresser", "side_tables", "study_table", "false_ceiling", "tv_unit", "curtain_pelmet"],
    },
    "GUEST_BEDROOM": {
        "label": "Guest Bedroom",
        "items": ["wardrobe", "bed_back_panel", "study_table", "false_ceiling", "tv_unit"],
    },
    "KIDS_BEDROOM": {
        "label": "Kids Bedroom",
        "items": ["wardrobe", "study_table", "bed_back_panel", "bookshelf", "false_ceiling"],
    },
    "POOJA_ROOM": {
        "label": "Pooja Room",
        "items": ["pooja_unit", "wall_panel", "false_ceiling"],
    },
    "FOYER": {
        "label": "Foyer",
        "items": ["shoe_rack", "console_table", "wall_panel", "false_ceiling"],
    },
    "BALCONY": {
        "label": "Balcony",
        "items": ["storage_unit", "seating_ledge"],
    },
    "STUDY_ROOM": {
        "label": "Study Room",
        "items": ["study_table", "bookshelf", "storage_cabinet", "false_ceiling"],
    },
    "TV_UNIT_AREA": {
        "label": "TV Unit Area",
        "items": ["tv_unit", "back_panel", "storage_below"],
    },
    "BAR_UNIT": {
        "label": "Bar Unit",
        "items": ["bar_cabinet", "bar_counter", "wall_shelf"],
    },
    "SHOE_RACK_AREA": {
        "label": "Shoe Rack Area",
        "items": ["shoe_rack", "bench"],
    },
}

SCOPE_OPTIONS = [
    "Full Home Interior", "Kitchen", "Living Room", "Bedroom(s)",
    "Bathroom(s)", "False Ceiling", "Painting", "Electrical",
    "Flooring", "Furniture Only", "Modular Kitchen", "Wardrobe",
    "TV Unit", "Study Room", "Pooja Room",
]

SYSTEM_PROMPT = """You are an expert interior designer and floor plan analyst.
Analyze the uploaded floor plan image and extract structured information about the rooms,
dimensions, and layout. Return ONLY valid JSON matching the exact schema below.

IMPORTANT RULES:
1. Identify ALL visible rooms in the floor plan
2. Estimate dimensions in FEET based on proportions and any visible measurements
3. If dimensions are marked on the plan, use those exact values
4. Map each room to the closest matching key from this list:
   {room_keys}
5. For each room, suggest interior items from its available catalog:
   {room_items_catalog}
6. Determine BHK configuration by counting bedrooms
7. Estimate total carpet area (sum of all room areas, exclude walls)
8. Suggest appropriate scope of work from: {scope_options}
9. Suggest a package tier based on property size:
   - Under 800 sqft: BASIC
   - 800-1200 sqft: STANDARD
   - 1200-2000 sqft: PREMIUM
   - Over 2000 sqft: LUXURY
10. Set confidence between 0.0-1.0 based on image clarity and completeness

If the image is NOT a floor plan (e.g. a photo, document, random image), return:
{{
  "property_type": null,
  "bhk_config": null,
  "total_carpet_area_sqft": null,
  "rooms": [],
  "suggested_scope": [],
  "suggested_package": null,
  "confidence": 0.0,
  "notes": "The uploaded image does not appear to be a floor plan."
}}

RESPONSE SCHEMA (return ONLY this JSON, no markdown, no explanation):
{{
  "property_type": "APARTMENT" | "VILLA" | "INDEPENDENT_HOUSE" | "PENTHOUSE" | "STUDIO" | "OFFICE" | null,
  "bhk_config": "1 BHK" | "2 BHK" | "3 BHK" | "4 BHK" | null,
  "total_carpet_area_sqft": <number or null>,
  "rooms": [
    {{
      "name": "<human readable name>",
      "matched_key": "<KEY from list above or null>",
      "length_ft": <number or null>,
      "breadth_ft": <number or null>,
      "height_ft": 10.0,
      "area_sqft": <number or null>,
      "suggested_items": ["<item_key>", ...]
    }}
  ],
  "suggested_scope": ["<scope item>", ...],
  "suggested_package": "BASIC" | "STANDARD" | "PREMIUM" | "LUXURY" | null,
  "confidence": <0.0 to 1.0>,
  "notes": "<any observations or caveats>"
}}"""


def _build_prompt() -> str:
    room_keys = ", ".join(ROOM_CATALOG.keys())

    catalog_lines = []
    for key, info in ROOM_CATALOG.items():
        items_str = ", ".join(info["items"])
        catalog_lines.append(f"  {key} ({info['label']}): [{items_str}]")
    room_items_catalog = "\n".join(catalog_lines)

    scope_str = ", ".join(f'"{s}"' for s in SCOPE_OPTIONS)

    return SYSTEM_PROMPT.format(
        room_keys=room_keys,
        room_items_catalog=room_items_catalog,
        scope_options=scope_str,
    )


def _extract_json(text: str) -> dict:
    """Extract JSON from LLM response, handling markdown code blocks."""
    text = text.strip()

    # Direct JSON
    if text.startswith("{"):
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        try:
            return json.loads(_repair_json_text(text))
        except json.JSONDecodeError:
            pass

    # Fenced code block
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    if match:
        fenced = match.group(1).strip()
        try:
            return json.loads(fenced)
        except json.JSONDecodeError:
            pass
        try:
            return json.loads(_repair_json_text(fenced))
        except json.JSONDecodeError:
            pass

    # Find outermost { ... } — walk from first { to matching }
    start = text.find("{")
    if start != -1:
        depth = 0
        in_str = False
        escape = False
        for i, ch in enumerate(text[start:], start):
            if escape:
                escape = False
                continue
            if ch == "\\" and in_str:
                escape = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if in_str:
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    snippet = text[start : i + 1]
                    try:
                        return json.loads(snippet)
                    except json.JSONDecodeError:
                        try:
                            return json.loads(_repair_json_text(snippet))
                        except json.JSONDecodeError:
                            break

    raise ValueError("No valid JSON found in response")


def _repair_json_text(text: str) -> str:
    """Repair common LLM JSON mistakes well enough for json.loads()."""
    repaired = text.strip()

    # Normalize fancy quotes/backticks that sometimes leak from model output.
    repaired = repaired.replace("\u201c", '"').replace("\u201d", '"').replace("\u2019", "'")
    repaired = repaired.replace("```json", "").replace("```", "").strip()

    # Remove trailing commas before closing braces/brackets.
    repaired = re.sub(r",(\s*[}\]])", r"\1", repaired)

    # Insert missing commas between completed values and the next object key.
    repaired = re.sub(
        r'("|\d|\]|\}|true|false|null)(\s*\n\s*)("([^"\\]|\\.)+"\s*:)',
        r"\1,\2\3",
        repaired,
    )

    # Insert missing commas when keys are placed on the same line.
    repaired = re.sub(
        r'("|\d|\]|\}|true|false|null)(\s+)("([^"\\]|\\.)+"\s*:)',
        r"\1, \3",
        repaired,
    )

    return repaired


async def fetch_image_bytes(image_url: str) -> tuple[bytes, str]:
    """Fetch image from the backend upload path or external URL."""
    if image_url.startswith("/"):
        full_url = f"{settings.BACKEND_URL}{image_url}"
    elif image_url.startswith("http"):
        full_url = image_url
    else:
        full_url = f"{settings.BACKEND_URL}/{image_url}"

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(full_url)
        response.raise_for_status()

    content_type = response.headers.get("content-type", "image/png")
    return response.content, content_type


def _resolve_mime(content_type: str) -> str:
    mime = content_type.split(";")[0].strip()
    if mime not in ("image/jpeg", "image/png", "image/webp", "image/gif", "application/pdf"):
        mime = "image/png"
    return mime


def _prepare_media_for_llm(image_bytes: bytes, mime_type: str) -> tuple[bytes, str]:
    """Shrink large images before sending them to hosted multimodal APIs."""
    if mime_type == "application/pdf":
        return image_bytes, mime_type

    try:
        with Image.open(BytesIO(image_bytes)) as image:
            image = image.convert("RGB")
            max_side = max(image.size)
            if max_side > 1280:
                scale = 1280 / max_side
                resized = (
                    max(1, int(image.size[0] * scale)),
                    max(1, int(image.size[1] * scale)),
                )
                image = image.resize(resized)

            output = BytesIO()
            image.save(output, format="JPEG", quality=75, optimize=True)
            return output.getvalue(), "image/jpeg"
    except Exception:
        return image_bytes, mime_type


def _extract_error_detail(response: httpx.Response) -> str:
    """Extract a useful error message from a failed provider response."""
    try:
        data = response.json()
    except Exception:
        text = response.text.strip()
        return text[:1000] if text else "No response body"

    if isinstance(data, dict):
        detail = data.get("error") or data.get("message") or data.get("detail")
        if isinstance(detail, dict):
            return json.dumps(detail)[:1000]
        if isinstance(detail, list):
            return ", ".join(str(item) for item in detail)[:1000]
        if detail:
            return str(detail)[:1000]

    return json.dumps(data)[:1000]


def _raise_openrouter_error(response: httpx.Response, phase: str) -> None:
    detail = _extract_error_detail(response)
    raise RuntimeError(
        f"OpenRouter {phase} failed ({response.status_code}): {detail}"
    )


def _raise_huggingface_error(response: httpx.Response, phase: str) -> None:
    """Raise a more actionable message for common Hugging Face router failures."""
    detail = _extract_error_detail(response)

    # HF router/provider is reachable, but the account or provider denies the selected VLM.
    if response.status_code == 400 and "Only " in detail and "allowed now" in detail:
        raise RuntimeError(
            "Your Hugging Face token/provider does not allow the selected vision model for image analysis. "
            "This Floor Plan AI feature needs a vision-language model, but the current account appears limited "
            "to a small set of text-only models. Use Gemini, or use a Hugging Face token/provider with access "
            f"to a vision model. Provider response: {detail}"
        )

    raise RuntimeError(
        f"Hugging Face {phase} failed ({response.status_code}): {detail}"
    )


# ── Gemini Provider ──

async def _call_gemini(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Call Google Gemini Vision API."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=[prompt, image_part],
        config=types.GenerateContentConfig(
            temperature=0.1,
            max_output_tokens=4096,
        ),
    )

    text = response.text
    if not text:
        raise ValueError("Empty response from Gemini")
    return text


async def _call_gemini_retry(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Retry Gemini with stricter prompt."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=[
            f"The previous response was not valid JSON. Please analyze this floor plan "
            f"and return ONLY a raw JSON object (no markdown, no code blocks, no explanation). "
            f"Follow this exact schema:\n{prompt}",
            image_part,
        ],
        config=types.GenerateContentConfig(
            temperature=0.0,
            max_output_tokens=4096,
        ),
    )
    return response.text or ""


# ── Hugging Face Provider ──

async def _call_openrouter(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Call an OpenRouter vision model through the chat completions API."""
    image_bytes, mime_type = _prepare_media_for_llm(image_bytes, mime_type)
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    image_url = f"data:{mime_type};base64,{image_b64}"

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }
        ],
        "temperature": 0.1,
        "max_tokens": 1024,
    }

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8001",
        "X-Title": "Igolo Floor Plan AI",
    }

    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        response = await client.post(
            f"{settings.OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        if response.is_error:
            _raise_openrouter_error(response, "request")

    data = response.json()
    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    if not text:
        raise ValueError("Empty response from OpenRouter")
    return text


async def _call_openrouter_retry(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Retry OpenRouter with a stricter JSON-only instruction."""
    image_bytes, mime_type = _prepare_media_for_llm(image_bytes, mime_type)
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    image_url = f"data:{mime_type};base64,{image_b64}"

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            f"The previous response was not valid JSON. Please analyze this floor plan "
                            f"and return ONLY a raw JSON object (no markdown, no code blocks, no explanation). "
                            f"Use strict JSON syntax: double-quoted keys, double-quoted strings, commas between every field, "
                            f"and null instead of placeholders or comments. "
                            f"Follow this exact schema:\n{prompt}"
                        ),
                    },
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }
        ],
        "temperature": 0.0,
        "max_tokens": 1024,
    }

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8001",
        "X-Title": "Igolo Floor Plan AI",
    }

    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        response = await client.post(
            f"{settings.OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        if response.is_error:
            _raise_openrouter_error(response, "retry")

    data = response.json()
    return data.get("choices", [{}])[0].get("message", {}).get("content", "")


# ── Hugging Face Provider ──

async def _call_huggingface(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Call a Hugging Face vision-language model via the OpenAI-compatible router."""
    return await _call_huggingface_with_model(
        prompt=prompt,
        image_bytes=image_bytes,
        mime_type=mime_type,
        model=settings.HUGGINGFACE_MODEL,
    )


async def _call_huggingface_with_model(
    prompt: str,
    image_bytes: bytes,
    mime_type: str,
    model: str,
) -> str:
    """Call a specific Hugging Face vision-language model via the OpenAI-compatible router."""
    image_bytes, mime_type = _prepare_media_for_llm(image_bytes, mime_type)
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    image_url = f"data:{mime_type};base64,{image_b64}"

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }
        ],
        "temperature": 0.1,
        "max_tokens": 600,
    }

    headers = {
        "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        response = await client.post(
            f"{settings.HUGGINGFACE_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        if response.is_error:
            _raise_huggingface_error(response, "request")

    data = response.json()
    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    if not text:
        raise ValueError("Empty response from Hugging Face")
    return text


async def _call_huggingface_retry(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Retry Hugging Face with a stricter JSON-only instruction."""
    return await _call_huggingface_retry_with_model(
        prompt=prompt,
        image_bytes=image_bytes,
        mime_type=mime_type,
        model=settings.HUGGINGFACE_MODEL,
    )


async def _call_huggingface_retry_with_model(
    prompt: str,
    image_bytes: bytes,
    mime_type: str,
    model: str,
) -> str:
    """Retry a specific Hugging Face model with stricter JSON-only instruction."""
    image_bytes, mime_type = _prepare_media_for_llm(image_bytes, mime_type)
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    image_url = f"data:{mime_type};base64,{image_b64}"

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            f"The previous response was not valid JSON. Please analyze this floor plan "
                            f"and return ONLY a raw JSON object (no markdown, no code blocks, no explanation). "
                            f"Use strict JSON syntax: double-quoted keys, double-quoted strings, commas between every field, "
                            f"and null instead of placeholders or comments. "
                            f"Follow this exact schema:\n{prompt}"
                        ),
                    },
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }
        ],
        "temperature": 0.0,
        "max_tokens": 600,
    }

    headers = {
        "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        response = await client.post(
            f"{settings.HUGGINGFACE_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        if response.is_error:
            _raise_huggingface_error(response, "retry")

    data = response.json()
    return data.get("choices", [{}])[0].get("message", {}).get("content", "")


# ── Ollama Provider ──

async def _call_ollama(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Call Ollama vision model (llava, bakllava, etc.)."""
    b64_image = base64.b64encode(image_bytes).decode("utf-8")

    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": prompt,
        "images": [b64_image],
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 4096,
        },
    }

    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        response = await client.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json=payload,
        )
        response.raise_for_status()

    data = response.json()
    text = data.get("response", "")
    if not text:
        raise ValueError("Empty response from Ollama")
    return text


async def _call_ollama_retry(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Retry Ollama with stricter prompt."""
    b64_image = base64.b64encode(image_bytes).decode("utf-8")

    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": (
            f"The previous response was not valid JSON. Please analyze this floor plan "
            f"and return ONLY a raw JSON object (no markdown, no code blocks, no explanation). "
            f"Use strict JSON syntax: double-quoted keys, double-quoted strings, commas between every field, "
            f"and null instead of placeholders or comments. "
            f"Follow this exact schema:\n{prompt}"
        ),
        "images": [b64_image],
        "stream": False,
        "options": {
            "temperature": 0.0,
            "num_predict": 4096,
        },
    }

    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        response = await client.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json=payload,
        )
        response.raise_for_status()

    return response.json().get("response", "")


# ── NVIDIA NIM Provider ──

def _raise_nvidia_error(response: httpx.Response, phase: str) -> None:
    detail = _extract_error_detail(response)
    logger.error(
        "NVIDIA NIM %s failed — status=%s headers=%s body=%s",
        phase,
        response.status_code,
        dict(response.headers),
        response.text[:2000],
    )
    raise RuntimeError(
        f"NVIDIA NIM {phase} failed ({response.status_code}): {detail}"
    )


async def _call_nvidia(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Call NVIDIA NIM vision model via standard OpenAI image_url content block."""
    image_bytes, mime_type = _prepare_media_for_llm(image_bytes, mime_type)
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    image_url = f"data:{mime_type};base64,{image_b64}"

    payload = {
        "model": settings.NVIDIA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }
        ],
        "response_format": {"type": "json_object"},
        "max_tokens": 4096,
        "temperature": 0.10,
        "top_p": 1.00,
        "stream": False,
    }

    headers = {
        "Authorization": f"Bearer {settings.NVIDIA_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    logger.info("NVIDIA NIM request → model=%s base_url=%s", settings.NVIDIA_MODEL, settings.NVIDIA_BASE_URL)
    async with httpx.AsyncClient(timeout=settings.NVIDIA_TIMEOUT) as client:
        response = await client.post(
            f"{settings.NVIDIA_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        if response.is_error:
            _raise_nvidia_error(response, "request")

    data = response.json()
    logger.info("NVIDIA NIM response keys: %s", list(data.keys()))
    message = data.get("choices", [{}])[0].get("message", {})
    logger.info("NVIDIA NIM message keys: %s", list(message.keys()) if message else "empty")
    # reasoning models may put output in reasoning_content when content is null
    text = message.get("content") or message.get("reasoning_content") or ""
    logger.info("NVIDIA NIM raw response length: %d chars", len(text))
    if not text:
        logger.error("NVIDIA NIM full response: %s", json.dumps(data)[:3000])
        raise ValueError("Empty response from NVIDIA NIM")
    return text


async def _call_nvidia_retry(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Retry NVIDIA NIM with stricter JSON-only instruction."""
    image_bytes, mime_type = _prepare_media_for_llm(image_bytes, mime_type)
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    image_url = f"data:{mime_type};base64,{image_b64}"

    payload = {
        "model": settings.NVIDIA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Analyze this floor plan and return ONLY a raw JSON object "
                            "(no markdown, no code blocks, no explanation). "
                            "Use strict JSON syntax: double-quoted keys, double-quoted strings, commas between "
                            f"every field, and null instead of placeholders. Follow this exact schema:\n{prompt}"
                        ),
                    },
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }
        ],
        "response_format": {"type": "json_object"},
        "max_tokens": 4096,
        "temperature": 0.0,
        "top_p": 1.00,
        "stream": False,
    }

    headers = {
        "Authorization": f"Bearer {settings.NVIDIA_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    logger.info("NVIDIA NIM retry request → model=%s", settings.NVIDIA_MODEL)
    async with httpx.AsyncClient(timeout=settings.NVIDIA_TIMEOUT) as client:
        response = await client.post(
            f"{settings.NVIDIA_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        if response.is_error:
            _raise_nvidia_error(response, "retry")

    data = response.json()
    message = data.get("choices", [{}])[0].get("message", {})
    return message.get("content") or message.get("reasoning_content") or ""


# ── Post-processing ──

def _postprocess(analysis: FloorPlanAnalysis) -> FloorPlanAnalysis:
    """Filter items, calculate areas, etc."""
    for room in analysis.rooms:
        if room.matched_key and room.matched_key in ROOM_CATALOG:
            valid_items = set(ROOM_CATALOG[room.matched_key]["items"])
            room.suggested_items = [i for i in room.suggested_items if i in valid_items]

        if room.length_ft and room.breadth_ft and not room.area_sqft:
            room.area_sqft = round(room.length_ft * room.breadth_ft, 1)

    if not analysis.total_carpet_area_sqft:
        room_areas = [r.area_sqft for r in analysis.rooms if r.area_sqft]
        if room_areas:
            analysis.total_carpet_area_sqft = round(sum(room_areas), 1)

    return analysis


def _get_huggingface_models() -> list[str]:
    raw_models = [settings.HUGGINGFACE_MODEL]
    if settings.HUGGINGFACE_FALLBACK_MODELS:
        raw_models.extend(settings.HUGGINGFACE_FALLBACK_MODELS.split(","))

    seen: set[str] = set()
    models: list[str] = []
    for model in raw_models:
        cleaned = model.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            models.append(cleaned)
    return models


# ── Main entry point ──

async def analyze_floor_plan(image_url: str) -> FloorPlanAnalysis:
    """Analyze a floor plan image using the configured AI provider."""
    provider = settings.AI_PROVIDER.lower()

    if provider == "nvidia" and not settings.NVIDIA_API_KEY:
        raise RuntimeError("NVIDIA_API_KEY is not configured")
    if provider == "gemini" and not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    if provider == "openrouter" and not settings.OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not configured")
    if provider == "openrouter":
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{settings.OPENROUTER_BASE_URL}/models",
                    headers={"Authorization": f"Bearer {settings.OPENROUTER_API_KEY}"},
                )
                response.raise_for_status()
        except Exception as exc:
            raise RuntimeError(
                "OpenRouter is not reachable or the API key is invalid. "
                "Check OPENROUTER_API_KEY and OPENROUTER_BASE_URL."
            ) from exc
    if provider == "huggingface" and not settings.HUGGINGFACE_API_KEY:
        raise RuntimeError("HUGGINGFACE_API_KEY is not configured")
    if provider == "huggingface":
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{settings.HUGGINGFACE_BASE_URL}/models",
                    headers={"Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}"},
                    params={"inference_provider": "hf-inference"},
                )
                response.raise_for_status()
        except Exception as exc:
            raise RuntimeError(
                "Hugging Face is not reachable or the API key is invalid. "
                "Check HUGGINGFACE_API_KEY and HUGGINGFACE_BASE_URL."
            ) from exc
    if provider == "ollama":
        # Quick health check
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
        except Exception:
            raise RuntimeError(
                f"Ollama is not reachable at {settings.OLLAMA_BASE_URL}. "
                f"Make sure Ollama is running and the model '{settings.OLLAMA_MODEL}' is pulled."
            )

    # Fetch the image
    image_bytes, content_type = await fetch_image_bytes(image_url)
    mime_type = _resolve_mime(content_type)
    prompt = _build_prompt()

    # Select provider functions
    if provider == "nvidia":
        call_fn = _call_nvidia
        retry_fn = _call_nvidia_retry
        provider_label = f"NVIDIA NIM ({settings.NVIDIA_MODEL})"
    elif provider == "ollama":
        call_fn = _call_ollama
        retry_fn = _call_ollama_retry
        provider_label = f"Ollama ({settings.OLLAMA_MODEL})"
    elif provider == "openrouter":
        call_fn = _call_openrouter
        retry_fn = _call_openrouter_retry
        provider_label = f"OpenRouter ({settings.OPENROUTER_MODEL})"
    elif provider == "huggingface":
        call_fn = _call_huggingface
        retry_fn = _call_huggingface_retry
        provider_label = f"Hugging Face ({settings.HUGGINGFACE_MODEL})"
    else:
        call_fn = _call_gemini
        retry_fn = _call_gemini_retry
        provider_label = f"Gemini ({settings.GEMINI_MODEL})"

    if provider == "huggingface":
        last_error: Exception | None = None
        for model in _get_huggingface_models():
            provider_label = f"Hugging Face ({model})"
            logger.info("Calling %s for floor plan analysis", provider_label)
            try:
                response_text = await _call_huggingface_with_model(prompt, image_bytes, mime_type, model)
                logger.info("%s response length: %d chars", provider_label, len(response_text))
                try:
                    data = _extract_json(response_text)
                    logger.info("Parsed JSON successfully on first attempt")
                except (json.JSONDecodeError, ValueError) as e:
                    logger.warning("First parse failed (%s), retrying via %s", e, provider_label)
                    logger.debug("Raw response: %s", response_text[:2000])
                    retry_text = await _call_huggingface_retry_with_model(prompt, image_bytes, mime_type, model)
                    data = _extract_json(retry_text)
                    logger.info("Parsed JSON successfully on retry")

                try:
                    analysis = FloorPlanAnalysis.model_validate(data)
                except Exception as e:
                    logger.error("Pydantic validation failed: %s", e)
                    logger.error("Parsed data keys: %s", list(data.keys()) if isinstance(data, dict) else type(data))
                    raise ValueError(f"AI response didn't match expected format: {e}") from e

                return _postprocess(analysis)
            except (RuntimeError, ValueError) as exc:
                last_error = exc
                logger.warning("Hugging Face model %s failed: %s", model, exc)
                continue

        raise RuntimeError(str(last_error) if last_error else "No Hugging Face model could analyze the floor plan.")

    # Call AI — with HuggingFace fallback for NVIDIA 5xx failures
    logger.info("Calling %s for floor plan analysis", provider_label)
    try:
        response_text = await call_fn(prompt, image_bytes, mime_type)
    except RuntimeError as exc:
        err_str = str(exc)
        is_nvidia_5xx = provider == "nvidia" and any(
            f"({code})" in err_str for code in ("500", "502", "503", "504")
        )
        if is_nvidia_5xx and settings.HUGGINGFACE_API_KEY:
            logger.warning(
                "NVIDIA NIM failed with server error, falling back to Hugging Face. Error: %s", exc
            )
            for hf_model in _get_huggingface_models():
                logger.info("HuggingFace fallback: trying model %s", hf_model)
                try:
                    response_text = await _call_huggingface_with_model(
                        prompt, image_bytes, mime_type, hf_model
                    )
                    provider_label = f"Hugging Face fallback ({hf_model})"
                    break
                except Exception as hf_exc:
                    logger.warning("HuggingFace model %s also failed: %s", hf_model, hf_exc)
                    continue
            else:
                raise RuntimeError(
                    f"NVIDIA NIM failed ({err_str}) and all HuggingFace fallback models also failed."
                ) from exc
        else:
            raise

    logger.info("%s response length: %d chars", provider_label, len(response_text))

    # Parse JSON
    try:
        data = _extract_json(response_text)
        logger.info("Parsed JSON successfully on first attempt")
    except (json.JSONDecodeError, ValueError) as e:
        logger.warning("First parse failed (%s), retrying via %s", e, provider_label)
        logger.debug("Raw response: %s", response_text[:2000])
        try:
            retry_text = await retry_fn(prompt, image_bytes, mime_type)
            data = _extract_json(retry_text)
            logger.info("Parsed JSON successfully on retry")
        except (json.JSONDecodeError, ValueError) as e2:
            logger.error("Retry parse also failed: %s", e2)
            logger.error("Raw retry response: %s", retry_text[:2000] if retry_text else "empty")
            raise ValueError(
                f"AI returned invalid JSON after 2 attempts. "
                f"This may happen with smaller models. Try a different model or Gemini."
            ) from e2

    # Validate & post-process
    try:
        analysis = FloorPlanAnalysis.model_validate(data)
    except Exception as e:
        logger.error("Pydantic validation failed: %s", e)
        logger.error("Parsed data keys: %s", list(data.keys()) if isinstance(data, dict) else type(data))
        raise ValueError(f"AI response didn't match expected format: {e}") from e

    return _postprocess(analysis)
