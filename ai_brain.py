"""Lightweight cloud AI client (Gemini REST API) with sliding-window memory."""

import logging
import os
from typing import List, Dict
import requests

logger = logging.getLogger(__name__)


class AIBrain:
    def __init__(self, ai_cfg: dict):
        self.model = ai_cfg.get("model", "gemini-2.5-flash")
        self.max_turns = int(ai_cfg.get("max_history_turns", 6))
        self.timeout = int(ai_cfg.get("timeout_sec", 12))
        self.system_prompt = ai_cfg.get("system_prompt", "You are TARS-X, a concise walking robot.")
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.history: List[Dict[str, str]] = []

    def ask(self, user_text: str) -> str:
        if not self.api_key:
            return "Cloud AI key is not set. Please configure GEMINI_API_KEY in your dot env file."

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )

        contents = []
        for turn in self.history[-self.max_turns:]:
            contents.append({"role": "user", "parts": [{"text": turn["user"]}]})
            contents.append({"role": "model", "parts": [{"text": turn["model"]}]})
        contents.append({"role": "user", "parts": [{"text": user_text}]})

        payload = {
            "system_instruction": {"parts": [{"text": self.system_prompt}]},
            "contents": contents,
        }

        try:
            resp = requests.post(url, json=payload, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
            reply = (
                data["candidates"][0]["content"]["parts"][0]["text"]
                .strip()
                .replace("*", "")
            )
            self.history.append({"user": user_text, "model": reply})
            self.history = self.history[-self.max_turns:]
            return reply
        except Exception as exc:
            logger.error("Cloud AI request failed: %s", exc)
            return "Unable to reach cloud servers right now."
