from __future__ import annotations

"""Vision Tool
Provides image and screenshot analysis via Granite 3.2-Vision running in Ollama.
"""

import base64
import logging
from pathlib import Path
from typing import Any, Dict

import requests
import mss
from PIL import Image

from .base_tool import BaseTool


class VisionTool(BaseTool):
    """Analyse images / screenshots with Granite 3.2-Vision (Ollama)."""

    def get_capabilities(self) -> Dict[str, Any]:
        return {
            "name": "Vision Tool",
            "description": "Image and screenshot analysis using Granite3.2-Vision via local Ollama server.",
            "actions": ["analyse_image", "analyse_screenshot"],
            "features": ["vision_llm"],
        }

    # ---------------------------------------------------------------------
    # public dispatcher
    # ---------------------------------------------------------------------
    def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        if not self.validate_action(action):
            return {"status": "error", "message": f"Invalid action: {action}"}

        try:
            if action == "analyse_image":
                image_path = Path(kwargs["image_path"])
                prompt = kwargs.get("prompt", "Describe this image.")
                return self._analyse(image_path, prompt)

            if action == "analyse_screenshot":
                prompt = kwargs.get("prompt", "What is on the screen?")
                screenshot_path = self._grab_screenshot()
                return self._analyse(screenshot_path, prompt)

            return {"status": "error", "message": f"Unknown action: {action}"}
        except Exception as exc:  # pylint: disable=broad-except
            return self.handle_error(exc, action)

    # ------------------------------------------------------------------
    # internal helpers
    # ------------------------------------------------------------------
    def _grab_screenshot(self) -> Path:
        """Capture full-screen screenshot and return temp file path."""
        with mss.mss() as sct:
            tmp = Path(self.config.get("screenshot_dir", "./screenshots")) / "vision_tmp.png"
            tmp.parent.mkdir(parents=True, exist_ok=True)
            sct.shot(mon=-1, output=str(tmp))
        return tmp

    def _analyse(self, image_path: Path, prompt: str) -> Dict[str, Any]:
        if not image_path.exists():
            return {"status": "error", "message": f"Image not found: {image_path}"}

        encoded = base64.b64encode(image_path.read_bytes()).decode()
        api_base: str = self.config.get("api_base", "http://localhost:11434/v1").rstrip("/")
        payload = {
            "model": self.config.get("model", "granite3.2-vision:latest"),
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"{self.config.get('prompt_prefix', '')} {prompt}",
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{encoded}"},
                        },
                    ],
                }
            ],
        }

        url = f"{api_base}/chat/completions"
        try:
            resp = requests.post(url, json=payload, timeout=60)
        except Exception as exc:  # pylint: disable=broad-except
            return self.handle_error(exc, "http_request")

        if resp.status_code != 200:
            msg = f"Ollama error {resp.status_code}: {resp.text[:120]}"
            logging.error(msg)
            return {"status": "error", "message": msg}

        content = (
            resp.json()
            .get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )
        return {"status": "success", "analysis": content}
