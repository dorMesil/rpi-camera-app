
      window.__APP_BOOTSTRAPPED = true;
      const stream = document.getElementById("stream");
      const baseSrc = "/video_feed";
      const configMsg = document.getElementById("config-msg");
      const drawer = document.getElementById("config-drawer");
      const backdrop = document.getElementById("config-backdrop");
      const sectionNav = document.getElementById("section-nav");
      const sectionPanels = document.getElementById("section-panels");

      let stallTimer;
      let retryTimer;
      let reconnectBackoffMs = 1000;

      const sections = [
        {
          id: "plant-ai",
          label: "Plant AI",
          title: "Plant AI Assist",
          description: "Automated plant health analysis using local AI.",
          custom: true,
        },
        {
          id: "capture",
          label: "Capture",
          title: "Capture source",
          description: "Camera mode, device, and Pi camera index.",
          fields: [
            "CAPTURE_MODE",
            "CAMERA_SOURCE",
            "CAMERA_BACKEND",
            "CAMERA_INDEX",
            "RPICAM_CAMERA_INDEX",
          ],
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
          description: "Brightness, color, and exposure (passed to rpicam-vid when using CSI mode).",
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
          description: "Sensor mode, ROI (digital zoom), flips, and180° rotation in pipeline.",
          fields: [
            "RPICAM_MODE",
            "RPICAM_ROI",
            "RPICAM_HFLIP",
            "RPICAM_VFLIP",
            "RPICAM_ROTATION",
          ],
        },
        {
          id: "focus",
          label: "Focus",
          title: "Autofocus",
          description: "Only effective on modules with AF. Fixed-focus cameras ignore these.",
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

      const fieldOrder = sections.reduce((acc, s) => {
        if (Array.isArray(s.fields)) {
          return acc.concat(s.fields);
        }
        return acc;
      }, []);

      const selectFields = {
        CAPTURE_MODE: ["rpicam", "opencv"],
        CAMERA_BACKEND: ["auto", "any", "v4l2", "dshow", "msmf", "ffmpeg", "gstreamer"],
        CAMERA_INDEX: ["0", "1", "2", "3", "4", "5"],
        CAMERA_RESOLUTION: [
          "640x480",
          "960x540",
          "1280x720",
          "1640x1232",
          "1920x1080",
          "3280x2464",
        ],
        FOV_MODE: ["wide", "medium", "narrow"],
        STREAM_FPS: ["5", "10", "12", "15", "20", "24", "30"],
        JPEG_QUALITY: ["50", "60", "65", "70", "75", "80", "85", "90", "95"],
        ROTATE_90_STEPS: ["0", "1", "2", "3"],
        RETRY_DELAY_SECONDS: ["0.05", "0.1", "0.2", "0.5", "1.0"],
        CAMERA_BUFFER_SIZE: ["1", "2", "3", "4", "6", "8", "12", "16"],
        FRAME_DRAIN_COUNT: ["0", "1", "2", "3", "4", "6", "8"],
        RPICAM_CHUNK_SIZE: ["4096", "8192", "16384", "32768", "65536", "131072", "262144"],
        RPICAM_FRAME_TIMEOUT_SECONDS: ["0.1", "0.2", "0.5", "1.0", "2.0", "3.0", "5.0"],
        RPICAM_MAX_BUFFER_BYTES: [
          "1000000",
          "2000000",
          "4000000",
          "8000000",
          "12000000",
          "20000000",
          "50000000",
        ],
        RPICAM_CAMERA_INDEX: ["0", "1", "2", "3"],
        RPICAM_MODE: [
          "",
          "640:480:10:P",
          "1640:1232:10:P",
          "1920:1080:10:P",
          "3280:2464:10:P",
        ],
        RPICAM_ROI: [
          "0,0,0,0",
          "0.25,0.25,0.5,0.5",
          "0.15,0.15,0.7,0.7",
          "0.35,0.35,0.3,0.3",
        ],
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

      const optionLabel = (key, val) => {
        const v = String(val);
        const map = {
          RPICAM_MODE: { "": "Auto (sensor default)" },
          RPICAM_TUNING_FILE: { "": "Default tuning" },
          RPICAM_LENS_POSITION: { "": "Auto / not set" },
        };
        if (map[key] && map[key][v] != null) return map[key][v];
        if (v === "") return "—";
        return v;
      };

      const fieldHelp = {
        CAPTURE_MODE: "rpicam for Pi CSI; opencv for USB webcams.",
        CAMERA_SOURCE: "Device path or index when using opencv (e.g. /dev/video0).",
        CAMERA_BACKEND: "OpenCV backend when CAPTURE_MODE=opencv.",
        CAMERA_INDEX: "Fallback index if CAMERA_SOURCE is empty.",
        RPICAM_CAMERA_INDEX: "Which CSI camera index rpicam-vid uses (--camera).",
        CAMERA_RESOLUTION: "Output width×height preset (single choice keeps pairs valid).",
        FOV_MODE: "Software zoom: wide=full frame; medium/narrow crop center then scale.",
        STREAM_FPS: "Target FPS. Higher uses more CPU and bandwidth.",
        JPEG_QUALITY: "MJPEG quality. Higher = sharper, larger frames.",
        ROTATE_90_STEPS: "Extra 90° steps after capture (0–3). rpicam --rotation is separate (0/180).",
        RETRY_DELAY_SECONDS: "Delay before retry after a failed read.",
        CAMERA_BUFFER_SIZE: "OpenCV buffer. Lower often = lower latency.",
        FRAME_DRAIN_COUNT: "OpenCV: frames dropped before each read. Higher = fresher image.",
        RPICAM_CHUNK_SIZE: "Bytes read per chunk from rpicam stdout.",
        RPICAM_FRAME_TIMEOUT_SECONDS: "Max wait for next MJPEG frame chunk.",
        RPICAM_MAX_BUFFER_BYTES: "Cap on rpicam byte buffer.",
        RPICAM_BUFFER_COUNT: "rpicam --buffer-count (0 = default). Non-zero can affect latency.",
        RPICAM_FLUSH: "rpicam --flush: flush output sooner (can reduce buffering).",
        RPICAM_TUNING_FILE: "Optional libcamera tuning file path.",
        RPICAM_JPEG_BIN: "Binary for health check only.",
        RPICAM_MODE: "Sensor mode W:H:bit-depth:P|U (wider modes can improve FOV vs heavy crop).",
        RPICAM_ROI: "Digital zoom region x,y,w,h in0..1 (0,0,0,0 = full frame).",
        RPICAM_HFLIP: "Mirror horizontally.",
        RPICAM_VFLIP: "Mirror vertically.",
        RPICAM_ROTATION: "rpicam-vid --rotation: 0 or 180 only.",
        RPICAM_BRIGHTNESS: "Image brightness -1..1.",
        RPICAM_CONTRAST: "Contrast; 1.0 is normal.",
        RPICAM_SATURATION: "Color saturation; 1.0 is normal.",
        RPICAM_SHARPNESS: "Sharpening; 1.0 is normal.",
        RPICAM_DENOISE: "Denoise mode.",
        RPICAM_AWB: "Auto white balance preset.",
        RPICAM_EV: "Exposure compensation.",
        RPICAM_EXPOSURE: "normal vs sport (shorter exposures).",
        RPICAM_METERING: "Exposure metering region.",
        RPICAM_SHUTTER_US: "Fixed shutter in microseconds; 0 = auto.",
        RPICAM_GAIN: "Fixed analogue gain; 0 = auto.",
        RPICAM_AF_MODE: "Autofocus mode (default = omit extra AF args).",
        RPICAM_AF_RANGE: "Focus distance range to scan.",
        RPICAM_AF_SPEED: "How fast AF moves the lens.",
        RPICAM_AF_WINDOW: "AF metering window x,y,w,h (0..1).",
        RPICAM_LENS_POSITION: "Manual focus reciprocal distance; empty = not set.",
      };

      function connect() {
        clearTimeout(retryTimer);
        stream.src = `${baseSrc}?t=${Date.now()}`;
      }

      function scheduleReconnect() {
        clearTimeout(retryTimer);
        retryTimer = setTimeout(() => {
          connect();
          reconnectBackoffMs = Math.min(reconnectBackoffMs * 2, 10000);
        }, reconnectBackoffMs);
      }

      function resetStallWatchdog() {
        clearTimeout(stallTimer);
        stallTimer = setTimeout(scheduleReconnect, 10000);
      }

      stream.addEventListener("load", () => {
        reconnectBackoffMs = 1000;
        resetStallWatchdog();
      });
      stream.addEventListener("error", scheduleReconnect);
      window.addEventListener("beforeunload", () => {
        clearTimeout(stallTimer);
        clearTimeout(retryTimer);
      });

      function titleCase(s) {
        return s
          .toLowerCase()
          .split("_")
          .map((x) => x.charAt(0).toUpperCase() + x.slice(1))
          .join(" ");
      }

      function openDrawer() {
        drawer.classList.add("open");
        backdrop.classList.add("open");
        drawer.setAttribute("aria-hidden", "false");
      }

      function closeDrawer() {
        drawer.classList.remove("open");
        backdrop.classList.remove("open");
        drawer.setAttribute("aria-hidden", "true");
      }

      function buildField(key, config) {
        if (!(key in config)) return null;
        const wrapper = document.createElement("div");
        wrapper.className = "config-field";
        const label = document.createElement("label");
        label.htmlFor = `cfg-${key}`;
        label.textContent = titleCase(key);
        wrapper.appendChild(label);

        let input;
        const choices = selectFields[key];
        if (choices) {
          input = document.createElement("select");
          choices.forEach((choice) => {
            const option = document.createElement("option");
            const val = choice === undefined ? "" : String(choice);
            option.value = val;
            option.textContent = optionLabel(key, val);
            input.appendChild(option);
          });
        } else {
          input = document.createElement("input");
          input.type = typeof config[key] === "number" ? "number" : "text";
          if (typeof config[key] === "number") input.step = "any";
        }
        input.id = `cfg-${key}`;
        input.name = key;
        input.value = config[key] == null ? "" : String(config[key]);
        wrapper.appendChild(input);

        if (fieldHelp[key]) {
          const help = document.createElement("small");
          help.className = "muted";
          help.textContent = fieldHelp[key];
          wrapper.appendChild(help);
        }
        return wrapper;
      }

      function setActiveSection(sectionId) {
        sectionNav.querySelectorAll("button").forEach((btn) => {
          btn.classList.toggle("active", btn.dataset.section === sectionId);
        });
        sectionPanels.querySelectorAll(".section-panel").forEach((panel) => {
          panel.classList.toggle("active", panel.dataset.section === sectionId);
        });
      }

      function buildForm(config) {
        sectionNav.innerHTML = "";
        sectionPanels.innerHTML = "";

        sections.forEach((sec, idx) => {
          const navBtn = document.createElement("button");
          navBtn.type = "button";
          navBtn.textContent = sec.label;
          navBtn.dataset.section = sec.id;
          navBtn.addEventListener("click", () => setActiveSection(sec.id));
          sectionNav.appendChild(navBtn);

          const panel = document.createElement("div");
          panel.className = "section-panel" + (idx === 0 ? " active" : "");
          panel.dataset.section = sec.id;
          const h3 = document.createElement("h3");
          h3.textContent = sec.title;
          panel.appendChild(h3);
          const desc = document.createElement("p");
          desc.className = "desc";
          desc.textContent = sec.description;
          panel.appendChild(desc);

          if (sec.custom) {
            buildPlantAIPanel(panel);
          } else {
            const grid = document.createElement("div");
            grid.className = "config-grid";
            sec.fields.forEach((key) => {
              const field = buildField(key, config);
              if (field) grid.appendChild(field);
            });
            panel.appendChild(grid);
          }
          sectionPanels.appendChild(panel);
        });

        const firstNavButton = sectionNav.querySelector("button");
        if (firstNavButton) {
          firstNavButton.classList.add("active");
        }
      }

      function renderFallbackUi(message) {
        configMsg.textContent = message;
        sectionNav.innerHTML = "";
        sectionPanels.innerHTML = "";

        sections.forEach((sec, idx) => {
          const navBtn = document.createElement("button");
          navBtn.type = "button";
          navBtn.textContent = sec.label;
          navBtn.dataset.section = sec.id;
          navBtn.addEventListener("click", function () {
            setActiveSection(sec.id);
          });
          sectionNav.appendChild(navBtn);

          const panel = document.createElement("div");
          panel.className = "section-panel" + (idx === 0 ? " active" : "");
          panel.dataset.section = sec.id;

          const h3 = document.createElement("h3");
          h3.textContent = sec.title;
          panel.appendChild(h3);

          const desc = document.createElement("p");
          desc.className = "desc";
          desc.textContent = sec.description;
          panel.appendChild(desc);

          const info = document.createElement("p");
          info.className = "desc";
          info.textContent = "Section failed to load fully. Tap Reload or refresh browser.";
          panel.appendChild(info);

          sectionPanels.appendChild(panel);
        });

        const firstNavButton = sectionNav.querySelector("button");
        if (firstNavButton) {
          firstNavButton.classList.add("active");
        }
      }

      /* ── Plant AI panel builder ── */

      function buildPlantAIPanel(panel) {
        panel.innerHTML = "";
        const h3 = document.createElement("h3");
        h3.textContent = "Plant AI Assist";
        panel.appendChild(h3);
        const desc = document.createElement("p");
        desc.className = "desc";
        desc.textContent = "Automated plant health analysis using local AI.";
        panel.appendChild(desc);

        panel.insertAdjacentHTML("beforeend", `
          <div class="pai-section-group">
            <h4>Configuration</h4>
            <div class="config-grid">
              <div class="config-field">
                <label for="pai-enabled">Enabled</label>
                <select id="pai-enabled">
                  <option value="false">Disabled</option>
                  <option value="true">Enabled</option>
                </select>
              </div>
              <div class="config-field">
                <label for="pai-daily-time">Daily Run Time</label>
                <input type="time" id="pai-daily-time" value="08:00">
              </div>
              <div class="config-field">
                <label for="pai-model">Model</label>
                <input type="text" id="pai-model" value="gemma3:4b" placeholder="gemma3:4b">
              </div>
              <div class="config-field">
                <label for="pai-ollama-url">Ollama URL</label>
                <input type="text" id="pai-ollama-url" value="http://localhost:11434" placeholder="http://localhost:11434">
              </div>
            </div>
            <div class="pai-actions">
              <button type="button" class="button" id="pai-save-config">Save Config</button>
              <button type="button" class="button" id="pai-run-now">Run Now</button>
            </div>
            <div class="pai-status" id="pai-status"></div>
          </div>
          <div class="pai-section-group">
            <h4>Run History</h4>
            <ul class="pai-run-list" id="pai-history"></ul>
            <div class="pai-empty" id="pai-empty">No runs yet.</div>
          </div>
          <div id="pai-detail" class="pai-detail-panel" style="display:none"></div>
        `);

        loadPlantAIConfig();

        document.getElementById("pai-save-config").addEventListener("click", savePlantAIConfig);
        document.getElementById("pai-run-now").addEventListener("click", runPlantAINow);
      }

      async function loadPlantAIConfig() {
        try {
          const resp = await fetch("/api/plant-ai/config");
          const body = await resp.json();
          const cfg = body.config || {};
          const el = (id) => document.getElementById(id);
          if (el("pai-enabled")) el("pai-enabled").value = String(cfg.enabled || false);
          if (el("pai-daily-time")) el("pai-daily-time").value = cfg.daily_run_time || "08:00";
          if (el("pai-model")) el("pai-model").value = cfg.model || "gemma3:4b";
          if (el("pai-ollama-url")) el("pai-ollama-url").value = cfg.ollama_url || "http://localhost:11434";
          loadPlantAIHistory();
        } catch (e) {
          paiStatus("Failed to load config: " + e.message);
        }
      }

      async function savePlantAIConfig() {
        paiStatus("Saving…");
        try {
          const payload = {
            config: {
              enabled: document.getElementById("pai-enabled").value,
              daily_run_time: document.getElementById("pai-daily-time").value,
              model: document.getElementById("pai-model").value,
              ollama_url: document.getElementById("pai-ollama-url").value,
            },
          };
          const resp = await fetch("/api/plant-ai/config", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          const body = await resp.json();
          if (!resp.ok) {
            paiStatus("Error: " + JSON.stringify(body.errors || body));
            return;
          }
          paiStatus("Config saved.");
        } catch (e) {
          paiStatus("Error: " + e.message);
        }
      }

      let paiRunning = false;

      async function runPlantAINow() {
        if (paiRunning) return;
        const btn = document.getElementById("pai-run-now");
        btn.disabled = true;
        paiRunning = true;
        paiStatus("Running analysis… this may take a few minutes.");
        try {
          const resp = await fetch("/api/plant-ai/run", { method: "POST" });
          const body = await resp.json();
          if (body.status === "success") {
            paiStatus("Run completed successfully.");
          } else if (body.error) {
            paiStatus("Run issue: " + body.error);
          } else {
            paiStatus("Run finished with status: " + (body.status || "unknown"));
          }
          loadPlantAIHistory();
        } catch (e) {
          paiStatus("Error: " + e.message);
        } finally {
          paiRunning = false;
          btn.disabled = false;
        }
      }

      function paiStatus(msg) {
        const el = document.getElementById("pai-status");
        if (el) el.textContent = msg;
      }

      async function loadPlantAIHistory() {
        const list = document.getElementById("pai-history");
        const empty = document.getElementById("pai-empty");
        if (!list) return;
        try {
          const resp = await fetch("/api/plant-ai/history");
          const body = await resp.json();
          const runs = body.runs || [];
          list.innerHTML = "";
          if (runs.length === 0) {
            if (empty) empty.style.display = "";
            return;
          }
          if (empty) empty.style.display = "none";
          runs.forEach((run) => {
            const li = document.createElement("li");
            li.className = "pai-run-item";
            li.addEventListener("click", () => showRunDetail(run.run_id));

            const badgeClass =
              run.status === "success" ? "pai-badge-success"
              : run.status === "failed" ? "pai-badge-failed"
              : "pai-badge-running";

            const time = run.started_at ? new Date(run.started_at).toLocaleString() : "—";
            li.innerHTML = `
              <div class="pai-run-header">
                <span class="pai-badge ${badgeClass}">${run.status}</span>
                <span>${time}</span>
                <span class="muted">(${run.trigger})</span>
              </div>
              <div class="pai-run-summary">${escapeHtml(run.summary || "")}</div>
            `;
            list.appendChild(li);
          });
        } catch (e) {
          list.innerHTML = `<li class="pai-empty">Failed to load history.</li>`;
        }
      }

      async function showRunDetail(runId) {
        const detailEl = document.getElementById("pai-detail");
        if (!detailEl) return;
        detailEl.style.display = "block";
        detailEl.innerHTML = "<p>Loading…</p>";
        try {
          const resp = await fetch(`/api/plant-ai/history/${runId}`);
          if (!resp.ok) {
            detailEl.innerHTML = "<p>Run not found.</p>";
            return;
          }
          const d = await resp.json();
          const time = d.started_at ? new Date(d.started_at).toLocaleString() : "—";
          const badgeClass =
            d.status === "success" ? "pai-badge-success"
            : d.status === "failed" ? "pai-badge-failed"
            : "pai-badge-running";

          let html = `
            <button type="button" class="pai-detail-close" onclick="document.getElementById('pai-detail').style.display='none'">&times;</button>
            <h4>Run: ${escapeHtml(d.run_id)}</h4>
            <div class="pai-run-header" style="margin-bottom:10px">
              <span class="pai-badge ${badgeClass}">${d.status}</span>
              <span>${time}</span>
              <span class="muted">(${d.trigger})</span>
            </div>
          `;

          if (d.has_snapshot) {
            html += `<img class="pai-snapshot-thumb" src="/api/plant-ai/history/${d.run_id}/snapshot" alt="Snapshot" loading="lazy">`;
          }

          if (d.error) {
            html += `<p style="color:#ef5350;font-size:0.85rem"><strong>Error:</strong> ${escapeHtml(d.error)}</p>`;
          }

          if (d.report_md) {
            html += `<div class="pai-report-text">${escapeHtml(d.report_md)}</div>`;
          }

          if (d.artifacts && d.artifacts.length) {
            html += `<div class="pai-artifacts"><strong>Artifacts:</strong> `;
            html += d.artifacts.map((a) => `${a.name} (${formatBytes(a.size_bytes)})`).join(", ");
            html += `</div>`;
          }

          detailEl.innerHTML = html;
        } catch (e) {
          detailEl.innerHTML = `<p>Error loading detail: ${escapeHtml(e.message)}</p>`;
        }
      }

      function escapeHtml(s) {
        const d = document.createElement("div");
        d.appendChild(document.createTextNode(s || ""));
        return d.innerHTML;
      }

      function formatBytes(b) {
        if (b < 1024) return b + " B";
        if (b < 1048576) return (b / 1024).toFixed(1) + " KB";
        return (b / 1048576).toFixed(1) + " MB";
      }

      /* ── Camera config (existing) ── */

      async function loadConfig() {
        configMsg.textContent = "Loading…";
        const resp = await fetch("/api/config");
        const body = await resp.json();
        buildForm(body.config || {});
        configMsg.textContent = `Runtime: ${body.runtime_path || "n/a"}`;
      }

      function collectConfig() {
        const data = {};
        fieldOrder.forEach((key) => {
          const el = document.getElementById(`cfg-${key}`);
          if (!el) return;
          data[key] = el.value;
        });
        return data;
      }

      async function applyConfig() {
        configMsg.textContent = "Applying…";
        const resp = await fetch("/api/config", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ config: collectConfig() }),
        });
        const body = await resp.json();
        if (!resp.ok) {
          configMsg.textContent = `Error: ${JSON.stringify(body.errors || body)}`;
          return;
        }
        configMsg.textContent = "Applied. Reconnecting…";
        connect();
      }

      document.getElementById("open-config").addEventListener("click", openDrawer);
      document.getElementById("close-config").addEventListener("click", closeDrawer);
      backdrop.addEventListener("click", closeDrawer);

      document.getElementById("reload-config").addEventListener("click", () => {
        loadConfig().catch((e) => {
          renderFallbackUi("Reload failed: " + e.message);
        });
      });
      document.getElementById("save-config").addEventListener("click", () => {
        applyConfig().catch((e) => {
          configMsg.textContent = e.message;
        });
      });

      window.addEventListener("error", function (event) {
        renderFallbackUi("UI error: " + (event.message || "Unknown script error"));
      });
      window.addEventListener("unhandledrejection", function (event) {
        const reason = event && event.reason ? String(event.reason) : "Unknown promise error";
        renderFallbackUi("UI promise error: " + reason);
      });

      connect();
      loadConfig().catch((e) => {
        renderFallbackUi("Initial load failed: " + e.message);
      });
    