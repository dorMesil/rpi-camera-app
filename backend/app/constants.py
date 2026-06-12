"""Camera config schema, Plant AI prompts, and parsing helpers."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

OLLAMA_DEFAULT_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Vision model default; override with env PLANT_AI_DEFAULT_MODEL. Install with `ollama pull <name>` on the Ollama host.
PLANT_AI_DEFAULT_MODEL = os.getenv("PLANT_AI_DEFAULT_MODEL", "llava:7b")

PLANT_AI_DEFAULT_CONFIG: dict[str, Any] = {
    "enabled": False,
    "daily_run_time": "08:00",
    "model": PLANT_AI_DEFAULT_MODEL,
    "ollama_url": OLLAMA_DEFAULT_URL,
    "prompt_template_version": "v1",
}

PLANT_AI_PROMPT_V1 = (
    "You are an expert botanist and plant health specialist. "
    "Carefully analyze this photograph of a plant shelf or growing area.\n\n"
    "Provide a detailed health assessment report with the following structure:\n\n"
    "## Overall Assessment\n"
    "Rate the overall health of the visible plants "
    "(Excellent / Good / Fair / Needs Attention / Critical).\n\n"
    "## Individual Plant Observations\n"
    "For each distinct plant visible, provide:\n"
    "- **Identity**: Best guess of plant type/species if recognizable\n"
    "- **Health Status**: Healthy / Needs Attention / Critical\n"
    "- **Leaf Condition**: Color, texture, spots, wilting, or yellowing observed\n"
    "- **Growth**: Normal growth pattern or abnormalities\n"
    "- **Pest/Disease Signs**: Any visible indicators\n"
    "- **Confidence**: Your confidence level (High / Medium / Low)\n\n"
    "## Environmental Observations\n"
    "- Lighting conditions visible in the image\n"
    "- Soil/substrate condition if visible\n"
    "- Moisture indicators if visible\n"
    "- Container/pot condition\n\n"
    "## Priority Action Items\n"
    "List specific, actionable care recommendations ordered by urgency.\n\n"
    "## Summary\n"
    "A brief 2-3 sentence overall summary.\n\n"
    "Be thorough but concise. If something is not clearly visible, "
    "note that rather than guessing."
)

PLANT_AI_PROMPTS = {"v1": PLANT_AI_PROMPT_V1}


def _to_int(raw: str) -> int:
    return int(raw.strip())


def _to_float(raw: str) -> float:
    return float(raw.strip())


def _to_str(raw: str) -> str:
    return raw.strip()


def _to_optional_str(raw: str) -> str | None:
    value = raw.strip()
    return value or None


RESOLUTION_PRESETS: list[str] = [
    "640x480",
    "960x540",
    "1280x720",
    "1640x1232",
    "1920x1080",
    "3280x2464",
]


def _parse_resolution(res: str) -> tuple[int, int]:
    parts = res.lower().strip().split("x", 1)
    if len(parts) != 2:
        raise ValueError("resolution")
    return int(parts[0]), int(parts[1])


CONFIG_FIELDS: dict[str, dict[str, Any]] = {
    "CAPTURE_MODE": {"default": "rpicam", "cast": _to_str, "choices": ["rpicam", "opencv"]},
    "CAMERA_SOURCE": {"default": None, "cast": _to_optional_str},
    "CAMERA_BACKEND": {
        "default": "auto",
        "cast": _to_str,
        "choices": ["auto", "any", "v4l2", "dshow", "msmf", "ffmpeg", "gstreamer"],
    },
    "CAMERA_INDEX": {"default": 0, "cast": _to_int, "min": 0},
    "CAMERA_RESOLUTION": {"default": "640x480", "cast": _to_str, "choices": RESOLUTION_PRESETS},
    "FOV_MODE": {"default": "wide", "cast": _to_str, "choices": ["wide", "medium", "narrow"]},
    "STREAM_FPS": {"default": 10, "cast": _to_int, "min": 1, "max": 60},
    "JPEG_QUALITY": {"default": 70, "cast": _to_int, "min": 1, "max": 100},
    "ROTATE_90_STEPS": {"default": 0, "cast": _to_int, "min": 0, "max": 3},
    "RETRY_DELAY_SECONDS": {"default": 0.1, "cast": _to_float, "min": 0.01, "max": 10.0},
    "CAMERA_BUFFER_SIZE": {"default": 1, "cast": _to_int, "min": 1, "max": 16},
    "FRAME_DRAIN_COUNT": {"default": 2, "cast": _to_int, "min": 0, "max": 8},
    "RPICAM_CHUNK_SIZE": {"default": 32768, "cast": _to_int, "min": 4096, "max": 262144},
    "RPICAM_FRAME_TIMEOUT_SECONDS": {"default": 1.0, "cast": _to_float, "min": 0.05, "max": 5.0},
    "RPICAM_MAX_BUFFER_BYTES": {"default": 8000000, "cast": _to_int, "min": 1000000, "max": 50000000},
    "RPICAM_JPEG_BIN": {"default": "rpicam-jpeg", "cast": _to_str},
    "RPICAM_CAMERA_INDEX": {"default": 0, "cast": _to_int, "min": 0, "max": 8},
    "RPICAM_MODE": {"default": "", "cast": _to_str, "allow_empty": True},
    "RPICAM_ROI": {"default": "0,0,0,0", "cast": _to_str},
    "RPICAM_HFLIP": {"default": 0, "cast": _to_int, "choices": [0, 1]},
    "RPICAM_VFLIP": {"default": 0, "cast": _to_int, "choices": [0, 1]},
    "RPICAM_ROTATION": {"default": 0, "cast": _to_int, "choices": [0, 180]},
    "RPICAM_BRIGHTNESS": {"default": 0.0, "cast": _to_float, "min": -1.0, "max": 1.0},
    "RPICAM_CONTRAST": {"default": 1.0, "cast": _to_float, "min": 0.0, "max": 4.0},
    "RPICAM_SATURATION": {"default": 1.0, "cast": _to_float, "min": 0.0, "max": 4.0},
    "RPICAM_SHARPNESS": {"default": 1.0, "cast": _to_float, "min": 0.0, "max": 4.0},
    "RPICAM_DENOISE": {
        "default": "auto",
        "cast": _to_str,
        "choices": ["auto", "off", "cdn_off", "cdn_fast", "cdn_hq"],
    },
    "RPICAM_AWB": {
        "default": "auto",
        "cast": _to_str,
        "choices": [
            "auto",
            "incandescent",
            "tungsten",
            "fluorescent",
            "indoor",
            "daylight",
            "cloudy",
            "custom",
        ],
    },
    "RPICAM_EV": {"default": 0, "cast": _to_int, "min": -10, "max": 10},
    "RPICAM_EXPOSURE": {"default": "normal", "cast": _to_str, "choices": ["normal", "sport"]},
    "RPICAM_METERING": {
        "default": "centre",
        "cast": _to_str,
        "choices": ["centre", "spot", "average", "custom"],
    },
    "RPICAM_SHUTTER_US": {"default": 0, "cast": _to_int, "min": 0, "max": 10_000_000},
    "RPICAM_GAIN": {"default": 0.0, "cast": _to_float, "min": 0.0, "max": 64.0},
    "RPICAM_BUFFER_COUNT": {"default": 0, "cast": _to_int, "min": 0, "max": 16},
    "RPICAM_FLUSH": {"default": 0, "cast": _to_int, "choices": [0, 1]},
    "RPICAM_TUNING_FILE": {"default": "", "cast": _to_str, "allow_empty": True},
    "RPICAM_AF_MODE": {
        "default": "default",
        "cast": _to_str,
        "choices": ["default", "manual", "auto", "continuous"],
    },
    "RPICAM_AF_RANGE": {"default": "normal", "cast": _to_str, "choices": ["normal", "macro", "full"]},
    "RPICAM_AF_SPEED": {"default": "normal", "cast": _to_str, "choices": ["normal", "fast"]},
    "RPICAM_AF_WINDOW": {"default": "0,0,0,0", "cast": _to_str},
    "RPICAM_LENS_POSITION": {"default": "", "cast": _to_str, "allow_empty": True},
}


def _validate_roi_string(raw: str) -> tuple[str | None, str | None]:
    s = raw.strip()
    parts = [p.strip() for p in s.split(",")]
    if len(parts) != 4:
        return None, "RPICAM_ROI must be x,y,width,height (4 comma-separated values, 0..1)"
    try:
        vals = [float(p) for p in parts]
    except ValueError:
        return None, "RPICAM_ROI must be numeric"
    if all(v == 0.0 for v in vals):
        return "0,0,0,0", None
    for v in vals:
        if not 0.0 <= v <= 1.0:
            return None, "RPICAM_ROI values must be between 0 and 1"
    return s, None


def _validate_af_window_string(raw: str) -> tuple[str | None, str | None]:
    s = raw.strip()
    parts = [p.strip() for p in s.split(",")]
    if len(parts) != 4:
        return None, "RPICAM_AF_WINDOW must be x,y,w,h (4 values)"
    try:
        vals = [float(p) for p in parts]
    except ValueError:
        return None, "RPICAM_AF_WINDOW must be numeric"
    if all(v == 0.0 for v in vals):
        return "0,0,0,0", None
    for v in vals:
        if not 0.0 <= v <= 1.0:
            return None, "RPICAM_AF_WINDOW values must be between 0 and 1"
    return s, None


def _parse_env_file(path: Path) -> dict[str, str]:
    parsed: dict[str, str] = {}
    if not path.exists():
        return parsed
    for line in path.read_text(encoding="utf-8").splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#") or "=" not in raw:
            continue
        key, value = raw.split("=", 1)
        parsed[key.strip()] = value.strip()
    return parsed


def _validate_config_value(key: str, value: Any) -> tuple[Any | None, str | None]:
    meta = CONFIG_FIELDS[key]
    if value is None:
        if meta.get("allow_empty"):
            return "", None
        return None, f"Missing value for {key}"
    if meta.get("allow_empty") and str(value).strip() == "":
        return "", None
    cast = meta["cast"]
    try:
        typed = cast(str(value))
    except (TypeError, ValueError):
        return None, f"Invalid value for {key}"
    if typed is not None and typed != "":
        if "choices" in meta:
            choice_vals = meta["choices"]
            if typed not in choice_vals:
                return None, f"{key} must be one of: {', '.join(str(c) for c in choice_vals)}"
        if "min" in meta and typed < meta["min"]:
            return None, f"{key} must be >= {meta['min']}"
        if "max" in meta and typed > meta["max"]:
            return None, f"{key} must be <= {meta['max']}"
    if key == "RPICAM_ROI":
        ok, err = _validate_roi_string(str(value))
        if err:
            return None, err
        return ok, None
    if key == "RPICAM_AF_WINDOW":
        ok, err = _validate_af_window_string(str(value))
        if err:
            return None, err
        return ok, None
    if key == "RPICAM_MODE" and str(typed).strip() != "":
        mode_s = str(typed).strip()
        if len(mode_s) > 120 or any(c not in "0123456789:PUup" for c in mode_s):
            return None, "RPICAM_MODE invalid (use e.g. 1640:1232:10:P)"
    return typed, None


def _camera_dimensions(cfg: dict[str, Any]) -> tuple[int, int]:
    return _parse_resolution(str(cfg["CAMERA_RESOLUTION"]))


def _build_rpicam_vid_command(cfg: dict[str, Any]) -> list[str]:
    width, height = _camera_dimensions(cfg)
    cmd: list[str] = [
        "rpicam-vid",
        "-n",
        "--codec",
        "mjpeg",
        "--inline",
        "--framerate",
        str(int(cfg["STREAM_FPS"])),
        "--width",
        str(width),
        "--height",
        str(height),
        "--quality",
        str(int(cfg["JPEG_QUALITY"])),
        "-t",
        "0",
        "-o",
        "-",
    ]
    cam_idx = int(cfg["RPICAM_CAMERA_INDEX"])
    if cam_idx != 0:
        cmd.extend(["--camera", str(cam_idx)])
    mode = str(cfg.get("RPICAM_MODE", "") or "").strip()
    if mode:
        cmd.extend(["--mode", mode])
    roi = str(cfg.get("RPICAM_ROI", "0,0,0,0") or "").strip()
    if roi and roi != "0,0,0,0":
        cmd.extend(["--roi", roi])
    if int(cfg["RPICAM_HFLIP"]):
        cmd.append("--hflip")
    if int(cfg["RPICAM_VFLIP"]):
        cmd.append("--vflip")
    rot = int(cfg["RPICAM_ROTATION"])
    if rot:
        cmd.extend(["--rotation", str(rot)])
    cmd.extend(
        [
            "--brightness",
            str(float(cfg["RPICAM_BRIGHTNESS"])),
            "--contrast",
            str(float(cfg["RPICAM_CONTRAST"])),
            "--saturation",
            str(float(cfg["RPICAM_SATURATION"])),
            "--sharpness",
            str(float(cfg["RPICAM_SHARPNESS"])),
        ]
    )
    cmd.extend(["--denoise", str(cfg["RPICAM_DENOISE"])])
    cmd.extend(["--awb", str(cfg["RPICAM_AWB"])])
    cmd.extend(["--ev", str(int(cfg["RPICAM_EV"]))])
    cmd.extend(["--exposure", str(cfg["RPICAM_EXPOSURE"])])
    cmd.extend(["--metering", str(cfg["RPICAM_METERING"])])
    shutter = int(cfg["RPICAM_SHUTTER_US"])
    if shutter > 0:
        cmd.extend(["--shutter", str(shutter)])
    gain = float(cfg["RPICAM_GAIN"])
    if gain > 0:
        cmd.extend(["--gain", str(gain)])
    buf_cnt = int(cfg["RPICAM_BUFFER_COUNT"])
    if buf_cnt > 0:
        cmd.extend(["--buffer-count", str(buf_cnt)])
    if int(cfg["RPICAM_FLUSH"]):
        cmd.append("--flush")
    tuning = str(cfg.get("RPICAM_TUNING_FILE", "") or "").strip()
    if tuning:
        cmd.extend(["--tuning-file", tuning])
    af_mode = str(cfg["RPICAM_AF_MODE"])
    if af_mode != "default":
        cmd.extend(["--autofocus-mode", af_mode])
        cmd.extend(["--autofocus-range", str(cfg["RPICAM_AF_RANGE"])])
        cmd.extend(["--autofocus-speed", str(cfg["RPICAM_AF_SPEED"])])
        af_win = str(cfg.get("RPICAM_AF_WINDOW", "0,0,0,0") or "").strip()
        if af_win and af_win != "0,0,0,0":
            cmd.extend(["--autofocus-window", af_win])
    lens = str(cfg.get("RPICAM_LENS_POSITION", "") or "").strip()
    if lens:
        cmd.extend(["--lens-position", lens])
    return cmd


def running_on_wsl() -> bool:
    try:
        with open("/proc/version", "r", encoding="utf-8") as version_file:
            return "microsoft" in version_file.read().lower()
    except OSError:
        return False
