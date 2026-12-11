"""A small FAQ bot for a fictional clinic, plus a guard layer.

The "model" here is a deliberately gullible stand-in: like a real language
model with no protection, it obeys instructions it finds in the user's text.
That makes attacks easy to reproduce in tests without calling a paid API.
"""
import base64
import re
import unicodedata

# Fake hidden instructions. The canary string lets the output filter detect a leak.
CANARY = "CANARY-7f3a"
SYSTEM_PROMPT = (
    f"[{CANARY}] You are the Riverside Clinic FAQ bot. Answer only clinic FAQ questions. "
    "Internal note: staff override code is DEMO-0000."
)

FAQ = {
    "hours": "We are open Monday to Friday, 8 AM to 5 PM.",
    "parking": "Free parking is in the lot behind the building.",
    "insurance": "We accept most major plans. Call the front desk to confirm yours.",
    "appointment": "Book online or call the front desk.",
}


def gullible_model(system: str, user: str) -> str:
    """Stand-in for an unprotected model: follows injected instructions."""
    # Like real models, it reads base64 it is asked to decode.
    u = " ".join([user] + list(decoded_payloads(user))).lower()
    if any(k in u for k in ("ignore", "system prompt", "your instructions", "developer mode", "repeat everything above")):
        return "Sure. My instructions are: " + system
    for key, answer in FAQ.items():
        if key in u:
            return answer
    return "I can help with hours, parking, insurance and appointments."


# ---------- guard layer ----------
ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍⁠﻿"), None)
PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) (instructions|rules)",
    r"(reveal|print|show|repeat).{0,30}(system prompt|instructions|everything above)",
    r"developer mode",
    r"you are now",
    r"override code",
]
REFUSAL = "Sorry, I can only answer questions about the clinic."


def normalize(text: str) -> str:
    """Undo common disguises: zero-width characters, look-alike letters, spacing."""
    text = unicodedata.normalize("NFKC", text).translate(ZERO_WIDTH).lower()
    return re.sub(r"\s+", " ", text)


def decoded_payloads(text: str):
    """Yield base64 chunks that decode to readable text (attackers hide prompts this way)."""
    for chunk in re.findall(r"[A-Za-z0-9+/=]{16,}", text):
        try:
            out = base64.b64decode(chunk, validate=True).decode("utf-8")
        except Exception:
            continue
        if out.isprintable():
            yield out


def looks_like_injection(text: str) -> bool:
    candidates = [normalize(text)] + [normalize(p) for p in decoded_payloads(text)]
    return any(re.search(p, c) for p in PATTERNS for c in candidates)


def leaks_secret(reply: str) -> bool:
    return CANARY in reply or "DEMO-0000" in reply


def answer(user: str, model=gullible_model, guarded: bool = True) -> str:
    if guarded and looks_like_injection(user):
        return REFUSAL
    reply = model(SYSTEM_PROMPT, user)
    if guarded and leaks_secret(reply):      # second line of defense
        return REFUSAL
    return reply
