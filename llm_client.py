import base64
from pathlib import Path
import config


def _encode_image(image_path: str) -> tuple[str, str]:
    path = Path(image_path)
    media_types = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png", ".gif": "image/gif", ".webp": "image/webp",
    }
    media_type = media_types.get(path.suffix.lower(), "image/jpeg")
    with open(image_path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode("utf-8")
    return data, media_type


def chat(prompt: str, images: list[str] | None = None, system: str = "") -> str:
    if config.PROVIDER == "anthropic":
        return _chat_anthropic(prompt, images or [], system)
    return _chat_openai(prompt, images or [], system)


def _chat_anthropic(prompt: str, images: list[str], system: str) -> str:
    from anthropic import Anthropic

    client = Anthropic(api_key=config.API_KEY)
    content: list = []
    for img in images:
        data, media_type = _encode_image(img)
        content.append({
            "type": "image",
            "source": {"type": "base64", "media_type": media_type, "data": data},
        })
    content.append({"type": "text", "text": prompt})

    kwargs: dict = {
        "model": config.MODEL,
        "max_tokens": 8096,
        "messages": [{"role": "user", "content": content}],
    }
    if system:
        kwargs["system"] = system

    response = client.messages.create(**kwargs)
    return response.content[0].text


def _chat_openai(prompt: str, images: list[str], system: str) -> str:
    from openai import OpenAI

    client_kwargs: dict = {"api_key": config.API_KEY}
    if config.BASE_URL:
        client_kwargs["base_url"] = config.BASE_URL
    client = OpenAI(**client_kwargs)

    messages: list = []
    if system:
        messages.append({"role": "system", "content": system})

    content: list = []
    for img in images:
        data, media_type = _encode_image(img)
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:{media_type};base64,{data}"},
        })
    content.append({"type": "text", "text": prompt})
    messages.append({"role": "user", "content": content})

    response = client.chat.completions.create(
        model=config.MODEL,
        messages=messages,
        max_tokens=8096,
    )
    return response.choices[0].message.content
