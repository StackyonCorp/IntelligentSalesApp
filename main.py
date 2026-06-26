import logging
import os
import time
import uuid
import asyncio
from typing import Any

import httpx
from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI
from pydantic import BaseModel, ConfigDict

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Vapi to Airtable Webhook")

MIN_AIRTABLE_INTERVAL_SECONDS = 0.21
_airtable_lock = asyncio.Lock()
_last_airtable_post_ts = 0.0


class VapiCallModel(BaseModel):
    id: str | None = None


class VapiAnalysisModel(BaseModel):
    structuredData: dict[str, Any] | None = None


class VapiMessageModel(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: str | None = None
    call: VapiCallModel | None = None
    transcript: str | None = None
    recordingUrl: str | None = None
    analysis: VapiAnalysisModel | None = None


class VapiWebhookPayload(BaseModel):
    model_config = ConfigDict(extra="allow")

    message: VapiMessageModel | None = None


def _coerce_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "y"}
    return False


def _coerce_int(value: Any, default: int = 0) -> int:
    try:
        if value is None or value == "":
            return default
        return int(value)
    except (TypeError, ValueError):
        return default


def parse_end_of_call_report(payload: dict[str, Any]) -> dict[str, Any]:
    message = payload.get("message", {}) or {}
    call = message.get("call", {})
    analysis = message.get("analysis", {})
    structured_data = analysis.get("structuredData", {}) or {}

    call_id = call.get("id", "")
    if not call_id:
        call_id = f"fallback-{uuid.uuid4()}"

    return {
        "Call_ID": call_id,
        "Prospect_Name": structured_data.get("prospect_name", "Unknown"),
        "Transcript": message.get("transcript", ""),
        "Recording_URL": message.get("recordingUrl", ""),
        "Upsell_Detected": _coerce_bool(structured_data.get("upsell_detected", False)),
        "Email_Draft": structured_data.get("email_draft", ""),
        "Coach_Score": _coerce_int(structured_data.get("coach_score", 0), default=0),
    }


async def _respect_airtable_rate_limit() -> None:
    global _last_airtable_post_ts

    async with _airtable_lock:
        now = time.monotonic()
        wait_for = MIN_AIRTABLE_INTERVAL_SECONDS - (now - _last_airtable_post_ts)
        if wait_for > 0:
            await asyncio.sleep(wait_for)
        _last_airtable_post_ts = time.monotonic()


async def sync_to_airtable(parsed_data: dict[str, Any]) -> None:
    base_id = os.getenv("AIRTABLE_BASE_ID", "")
    table_name = os.getenv("AIRTABLE_TABLE_NAME", "")
    api_key = os.getenv("AIRTABLE_API_KEY", "")

    if not base_id or not table_name or not api_key:
        logger.error(
            "Missing Airtable environment variables. Required: AIRTABLE_BASE_ID, AIRTABLE_TABLE_NAME, AIRTABLE_API_KEY"
        )
        return

    url = f"https://api.airtable.com/v0/{base_id}/{table_name}"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    airtable_payload = {
        "fields": {
            "Call_ID": parsed_data.get("Call_ID", f"fallback-{uuid.uuid4()}"),
            "Prospect_Name": parsed_data.get("Prospect_Name", "Unknown"),
            "Transcript": parsed_data.get("Transcript", ""),
            "Recording_URL": parsed_data.get("Recording_URL", ""),
            "Upsell_Detected": parsed_data.get("Upsell_Detected", False),
            "Email_Draft": parsed_data.get("Email_Draft", ""),
            "Coach_Score": parsed_data.get("Coach_Score", 0),
        }
    }

    try:
        await _respect_airtable_rate_limit()
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(url, headers=headers, json=airtable_payload)
            response.raise_for_status()
            logger.info(
                "Airtable sync succeeded for call_id=%s",
                parsed_data.get("Call_ID", ""),
            )
    except httpx.RequestError as exc:
        logger.exception("Network error while syncing to Airtable: %s", exc)
    except httpx.HTTPStatusError as exc:
        logger.exception(
            "Airtable API returned status %s: %s",
            exc.response.status_code,
            exc.response.text,
        )
    except Exception:
        logger.exception("Unexpected error while syncing to Airtable")


async def process_end_of_call_report(payload_dict: dict[str, Any]) -> None:
    parsed_data = parse_end_of_call_report(payload_dict)
    await sync_to_airtable(parsed_data)


@app.post("/api/vapi/webhook")
async def vapi_webhook(payload: VapiWebhookPayload, background_tasks: BackgroundTasks) -> dict[str, str]:
    payload_dict = payload.model_dump()
    message = payload_dict.get("message", {}) or {}
    message_type = message.get("type", "")

    if message_type != "end-of-call-report":
        return {"status": "ignored", "reason": "Unsupported message type"}

    background_tasks.add_task(process_end_of_call_report, payload_dict)

    # Return immediately to avoid webhook sender timeouts.
    return {"status": "ok"}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "healthy"}
