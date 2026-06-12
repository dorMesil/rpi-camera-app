/** Mirrors legacy templates/index.html camera sections, selects, and help text. */

export type CameraSection = {
  id: string;
  label: string;
  title: string;
  description: string;
  fields: string[];
};

/** Defaults match backend CONFIG_FIELDS (RuntimeConfigStore). */
export const CONFIG_DEFAULTS: Record<string, string | number | null> = {
  CAPTURE_MODE: "rpicam",
  CAMERA_SOURCE: null,
  CAMERA_BACKEND: "auto",
  CAMERA_INDEX: 0,
  CAMERA_RESOLUTION: "640x480",
  FOV_MODE: "wide",
  STREAM_FPS: 10,
  JPEG_QUALITY: 70,
  ROTATE_90_STEPS: 0,
  RETRY_DELAY_SECONDS: 0.1,
  CAMERA_BUFFER_SIZE: 1,
  FRAME_DRAIN_COUNT: 2,
  RPICAM_CHUNK_SIZE: 32768,
  RPICAM_FRAME_TIMEOUT_SECONDS: 1.0,
  RPICAM_MAX_BUFFER_BYTES: 8000000,
  RPICAM_JPEG_BIN: "rpicam-jpeg",
  RPICAM_CAMERA_INDEX: 0,
  RPICAM_MODE: "",
  RPICAM_ROI: "0,0,0,0",
  RPICAM_HFLIP: 0,
  RPICAM_VFLIP: 0,
  RPICAM_ROTATION: 0,
  RPICAM_BRIGHTNESS: 0.0,
  RPICAM_CONTRAST: 1.0,
  RPICAM_SATURATION: 1.0,
  RPICAM_SHARPNESS: 1.0,
  RPICAM_DENOISE: "auto",
  RPICAM_AWB: "auto",
  RPICAM_EV: 0,
  RPICAM_EXPOSURE: "normal",
  RPICAM_METERING: "centre",
  RPICAM_SHUTTER_US: 0,
  RPICAM_GAIN: 0.0,
  RPICAM_BUFFER_COUNT: 0,
  RPICAM_FLUSH: 0,
  RPICAM_TUNING_FILE: "",
  RPICAM_AF_MODE: "default",
  RPICAM_AF_RANGE: "normal",
  RPICAM_AF_SPEED: "normal",
  RPICAM_AF_WINDOW: "0,0,0,0",
  RPICAM_LENS_POSITION: "",
};

export const CAMERA_SECTIONS: CameraSection[] = [
  {
    id: "capture",
    label: "Capture",
    title: "Capture source",
    description: "Camera mode, device, and Pi camera index.",
    fields: ["CAPTURE_MODE", "CAMERA_SOURCE", "CAMERA_BACKEND", "CAMERA_INDEX", "RPICAM_CAMERA_INDEX"],
  },
  {
    id: "stream",
    label: "Stream",
    title: "Stream output",
    description: "Resolution preset, frame rate, quality, and software FOV.",
    fields: [
      "CAMERA_RESOLUTION",
      "STREAM_FPS",
      "JPEG_QUALITY",
      "FOV_MODE",
      "ROTATE_90_STEPS",
      "RETRY_DELAY_SECONDS",
    ],
  },
  {
    id: "picture",
    label: "Picture",
    title: "Picture (rpicam-vid)",
    description: "Brightness, color, and exposure (CSI / rpicam-vid).",
    fields: [
      "RPICAM_BRIGHTNESS",
      "RPICAM_CONTRAST",
      "RPICAM_SATURATION",
      "RPICAM_SHARPNESS",
      "RPICAM_DENOISE",
      "RPICAM_AWB",
      "RPICAM_EV",
      "RPICAM_EXPOSURE",
      "RPICAM_METERING",
      "RPICAM_SHUTTER_US",
      "RPICAM_GAIN",
    ],
  },
  {
    id: "framing",
    label: "Framing",
    title: "Framing & transforms",
    description: "Sensor mode, ROI, flips, and 180° rotation in pipeline.",
    fields: ["RPICAM_MODE", "RPICAM_ROI", "RPICAM_HFLIP", "RPICAM_VFLIP", "RPICAM_ROTATION"],
  },
  {
    id: "focus",
    label: "Focus",
    title: "Autofocus",
    description: "Only effective on modules with AF.",
    fields: [
      "RPICAM_AF_MODE",
      "RPICAM_AF_RANGE",
      "RPICAM_AF_SPEED",
      "RPICAM_AF_WINDOW",
      "RPICAM_LENS_POSITION",
    ],
  },
  {
    id: "advanced",
    label: "Advanced",
    title: "Buffers & pipeline",
    description: "Latency tuning and optional tuning file.",
    fields: [
      "CAMERA_BUFFER_SIZE",
      "FRAME_DRAIN_COUNT",
      "RPICAM_CHUNK_SIZE",
      "RPICAM_FRAME_TIMEOUT_SECONDS",
      "RPICAM_MAX_BUFFER_BYTES",
      "RPICAM_BUFFER_COUNT",
      "RPICAM_FLUSH",
      "RPICAM_TUNING_FILE",
      "RPICAM_JPEG_BIN",
    ],
  },
];

export const SELECT_FIELDS: Record<string, string[]> = {
  CAPTURE_MODE: ["rpicam", "opencv"],
  CAMERA_BACKEND: ["auto", "any", "v4l2", "dshow", "msmf", "ffmpeg", "gstreamer"],
  CAMERA_INDEX: ["0", "1", "2", "3", "4", "5"],
  CAMERA_RESOLUTION: ["640x480", "960x540", "1280x720", "1640x1232", "1920x1080", "3280x2464"],
  FOV_MODE: ["wide", "medium", "narrow"],
  STREAM_FPS: ["5", "10", "12", "15", "20", "24", "30"],
  JPEG_QUALITY: ["50", "60", "65", "70", "75", "80", "85", "90", "95"],
  ROTATE_90_STEPS: ["0", "1", "2", "3"],
  RETRY_DELAY_SECONDS: ["0.05", "0.1", "0.2", "0.5", "1.0"],
  CAMERA_BUFFER_SIZE: ["1", "2", "3", "4", "6", "8", "12", "16"],
  FRAME_DRAIN_COUNT: ["0", "1", "2", "3", "4", "6", "8"],
  RPICAM_CHUNK_SIZE: ["4096", "8192", "16384", "32768", "65536", "131072", "262144"],
  RPICAM_FRAME_TIMEOUT_SECONDS: ["0.1", "0.2", "0.5", "1.0", "2.0", "3.0", "5.0"],
  RPICAM_MAX_BUFFER_BYTES: ["1000000", "2000000", "4000000", "8000000", "12000000", "20000000", "50000000"],
  RPICAM_CAMERA_INDEX: ["0", "1", "2", "3", "4", "5", "6", "7", "8"],
  RPICAM_MODE: ["", "640:480:10:P", "1640:1232:10:P", "1920:1080:10:P", "3280:2464:10:P"],
  RPICAM_ROI: ["0,0,0,0", "0.25,0.25,0.5,0.5", "0.15,0.15,0.7,0.7", "0.35,0.35,0.3,0.3"],
  RPICAM_HFLIP: ["0", "1"],
  RPICAM_VFLIP: ["0", "1"],
  RPICAM_ROTATION: ["0", "180"],
  RPICAM_BRIGHTNESS: ["-1", "-0.5", "0", "0.5", "1"],
  RPICAM_CONTRAST: ["0.5", "0.75", "1", "1.25", "1.5", "2"],
  RPICAM_SATURATION: ["0", "0.5", "1", "1.25", "1.5", "2"],
  RPICAM_SHARPNESS: ["0.5", "1", "1.5", "2", "2.5"],
  RPICAM_DENOISE: ["auto", "off", "cdn_off", "cdn_fast", "cdn_hq"],
  RPICAM_AWB: [
    "auto",
    "incandescent",
    "tungsten",
    "fluorescent",
    "indoor",
    "daylight",
    "cloudy",
    "custom",
  ],
  RPICAM_EV: ["-10", "-6", "-4", "-2", "0", "2", "4", "6", "10"],
  RPICAM_EXPOSURE: ["normal", "sport"],
  RPICAM_METERING: ["centre", "spot", "average", "custom"],
  RPICAM_SHUTTER_US: ["0", "5000", "10000", "16666", "33333", "50000", "100000"],
  RPICAM_GAIN: ["0", "1", "2", "4", "8", "16"],
  RPICAM_BUFFER_COUNT: ["0", "2", "4", "6", "8", "12", "16"],
  RPICAM_FLUSH: ["0", "1"],
  RPICAM_AF_MODE: ["default", "manual", "auto", "continuous"],
  RPICAM_AF_RANGE: ["normal", "macro", "full"],
  RPICAM_AF_SPEED: ["normal", "fast"],
  RPICAM_AF_WINDOW: ["0,0,0,0", "0.25,0.25,0.5,0.5", "0.35,0.35,0.3,0.3"],
  RPICAM_LENS_POSITION: ["", "default", "0.5", "1", "2", "5"],
  RPICAM_TUNING_FILE: ["", "/usr/share/libcamera/ipa/rpi/vc4/imx219.json"],
};

export const FIELD_HELP: Record<string, string> = {
  CAPTURE_MODE: "rpicam for Pi CSI; opencv for USB webcams.",
  CAMERA_SOURCE: "Device path or index when using opencv (e.g. /dev/video0).",
  CAMERA_BACKEND: "OpenCV backend when CAPTURE_MODE=opencv.",
  CAMERA_INDEX: "Fallback index if CAMERA_SOURCE is empty.",
  RPICAM_CAMERA_INDEX: "Which CSI camera index rpicam-vid uses (--camera).",
  CAMERA_RESOLUTION: "Output width×height preset.",
  FOV_MODE: "Software zoom: wide=full frame; medium/narrow crop center then scale.",
  STREAM_FPS: "Target FPS. Higher uses more CPU and bandwidth.",
  JPEG_QUALITY: "MJPEG quality. Higher = sharper, larger frames.",
  ROTATE_90_STEPS: "Extra 90° steps after capture (0–3).",
  RETRY_DELAY_SECONDS: "Delay before retry after a failed read.",
  CAMERA_BUFFER_SIZE: "OpenCV buffer. Lower often = lower latency.",
  FRAME_DRAIN_COUNT: "OpenCV: frames dropped before each read.",
  RPICAM_CHUNK_SIZE: "Bytes read per chunk from rpicam stdout.",
  RPICAM_FRAME_TIMEOUT_SECONDS: "Max wait for next MJPEG frame chunk.",
  RPICAM_MAX_BUFFER_BYTES: "Cap on rpicam byte buffer.",
  RPICAM_BUFFER_COUNT: "rpicam --buffer-count (0 = default).",
  RPICAM_FLUSH: "rpicam --flush: flush output sooner.",
  RPICAM_TUNING_FILE: "Optional libcamera tuning file path.",
  RPICAM_JPEG_BIN: "Binary for health check only.",
  RPICAM_MODE: "Sensor mode W:H:bit-depth:P|U; empty = auto.",
  RPICAM_ROI: "Digital zoom x,y,w,h in 0..1 (0,0,0,0 = full).",
  RPICAM_HFLIP: "Mirror horizontally.",
  RPICAM_VFLIP: "Mirror vertically.",
  RPICAM_ROTATION: "rpicam-vid --rotation: 0 or 180 only.",
  RPICAM_BRIGHTNESS: "Image brightness -1..1.",
  RPICAM_CONTRAST: "Contrast; 1.0 is normal.",
  RPICAM_SATURATION: "Saturation; 1.0 is normal.",
  RPICAM_SHARPNESS: "Sharpening; 1.0 is normal.",
  RPICAM_DENOISE: "Denoise mode.",
  RPICAM_AWB: "Auto white balance preset.",
  RPICAM_EV: "Exposure compensation.",
  RPICAM_EXPOSURE: "normal vs sport.",
  RPICAM_METERING: "Exposure metering region.",
  RPICAM_SHUTTER_US: "Shutter µs; 0 = auto.",
  RPICAM_GAIN: "Analogue gain; 0 = auto.",
  RPICAM_AF_MODE: "Autofocus mode (default = omit extra AF args).",
  RPICAM_AF_RANGE: "Focus distance range.",
  RPICAM_AF_SPEED: "AF speed.",
  RPICAM_AF_WINDOW: "AF window x,y,w,h (0..1).",
  RPICAM_LENS_POSITION: "Manual focus; empty = not set.",
};

const OPTION_LABELS: Record<string, Record<string, string>> = {
  RPICAM_MODE: { "": "Auto (sensor default)" },
  RPICAM_TUNING_FILE: { "": "Default tuning" },
  RPICAM_LENS_POSITION: { "": "Auto / not set" },
};

export function optionLabel(key: string, val: string): string {
  const map = OPTION_LABELS[key];
  if (map && map[val] != null) return map[val];
  if (val === "") return "—";
  return val;
}

export function titleCaseKey(key: string): string {
  return key
    .toLowerCase()
    .split("_")
    .map((x) => x.charAt(0).toUpperCase() + x.slice(1))
    .join(" ");
}

/** All known config keys in UI order (for POST). */
export const ALL_CAMERA_FIELD_KEYS: string[] = CAMERA_SECTIONS.flatMap((s) => s.fields);

function isIntKey(k: string): boolean {
  return [
    "CAMERA_INDEX",
    "STREAM_FPS",
    "JPEG_QUALITY",
    "ROTATE_90_STEPS",
    "CAMERA_BUFFER_SIZE",
    "FRAME_DRAIN_COUNT",
    "RPICAM_CHUNK_SIZE",
    "RPICAM_MAX_BUFFER_BYTES",
    "RPICAM_CAMERA_INDEX",
    "RPICAM_HFLIP",
    "RPICAM_VFLIP",
    "RPICAM_ROTATION",
    "RPICAM_EV",
    "RPICAM_SHUTTER_US",
    "RPICAM_BUFFER_COUNT",
    "RPICAM_FLUSH",
  ].includes(k);
}

/** Build API payload from stringly-typed form state. */
export function coerceConfigForApi(cfg: Record<string, string | number | null>): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  for (const k of ALL_CAMERA_FIELD_KEYS) {
    const v = cfg[k];
    if (v === "" || v === null) {
      if (k === "CAMERA_SOURCE" || k === "RPICAM_MODE" || k === "RPICAM_TUNING_FILE" || k === "RPICAM_LENS_POSITION") {
        out[k] = null;
      } else if (k === "RPICAM_ROI" || k === "RPICAM_AF_WINDOW") {
        out[k] = "0,0,0,0";
      } else {
        out[k] = CONFIG_DEFAULTS[k] ?? null;
      }
      continue;
    }
    const s = String(v);
    if (isIntKey(k) && /^-?\d+$/.test(s)) {
      out[k] = parseInt(s, 10);
      continue;
    }
    if (
      [
        "RETRY_DELAY_SECONDS",
        "RPICAM_FRAME_TIMEOUT_SECONDS",
        "RPICAM_BRIGHTNESS",
        "RPICAM_CONTRAST",
        "RPICAM_SATURATION",
        "RPICAM_SHARPNESS",
        "RPICAM_GAIN",
      ].includes(k) &&
      /^-?\d+(\.\d+)?$/.test(s)
    ) {
      out[k] = parseFloat(s);
      continue;
    }
    out[k] = v;
  }
  return out;
}

export function mergeConfigFromApi(raw: Record<string, unknown>): Record<string, string | number | null> {
  const merged: Record<string, string | number | null> = { ...CONFIG_DEFAULTS };
  for (const k of ALL_CAMERA_FIELD_KEYS) {
    if (Object.prototype.hasOwnProperty.call(raw, k) && raw[k] !== undefined) {
      const v = raw[k];
      if (v === null) merged[k] = null;
      else merged[k] = typeof v === "number" ? v : String(v);
    }
  }
  return merged;
}
