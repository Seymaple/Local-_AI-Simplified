const HISTORY_KEY = "sail_chat_history_v1";
const CONTEXT_KEY = "sail_context_room_v1";
const CONTEXT_SPACES_KEY = "sail_context_spaces_v1";

const state = {
  backends: {},
  presets: [],
  skills: [],
  hardware: null,
  messages: [],
  currentChatId: null,
  history: [],
  contextSpaces: [],
  attachedDocs: [],
  attachedImages: [],
  isStreaming: false,
  abortController: null,
};

const els = {
  backendSelect: document.getElementById("backendSelect"),
  modelSelect: document.getElementById("modelSelect"),
  refreshStatusBtn: document.getElementById("refreshStatusBtn"),
  ollamaToggleBtn: document.getElementById("ollamaToggleBtn"),
  unloadModelBtn: document.getElementById("unloadModelBtn"),
  modelDownloadBanner: document.getElementById("modelDownloadBanner"),
  bannerModelTitle: document.getElementById("bannerModelTitle"),
  bannerModelMeta: document.getElementById("bannerModelMeta"),
  bannerPullBar: document.getElementById("bannerPullBar"),
  bannerPullStatus: document.getElementById("bannerPullStatus"),
  bannerPullBtn: document.getElementById("bannerPullBtn"),
  bannerDismissBtn: document.getElementById("bannerDismissBtn"),
  hardwareSubtitle: document.getElementById("hardwareSubtitle"),
  benchmarkHardwareText: document.getElementById("benchmarkHardwareText"),
  guideGoodTitle: document.getElementById("guideGoodTitle"),
  guideGoodList: document.getElementById("guideGoodList"),
  guideLimitTitle: document.getElementById("guideLimitTitle"),
  guideLimitList: document.getElementById("guideLimitList"),
  gpuName: document.getElementById("gpuName"),
  gpuTemp: document.getElementById("gpuTemp"),
  vramBar: document.getElementById("vramBar"),
  vramText: document.getElementById("vramText"),
  ramText: document.getElementById("ramText"),
  backendStatusBadge: document.getElementById("backendStatusBadge"),
  welcomeHint: document.getElementById("welcomeHint"),
  newChatBtn: document.getElementById("newChatBtn"),
  historyList: document.getElementById("historyList"),
  contextRoomInput: document.getElementById("contextRoomInput"),
  contextStatus: document.getElementById("contextStatus"),
  openContextRoomBtn: document.getElementById("openContextRoomBtn"),
  contextRoomModal: document.getElementById("contextRoomModal"),
  closeContextRoomBtn: document.getElementById("closeContextRoomBtn"),
  openAddContextBtn: document.getElementById("openAddContextBtn"),
  contextSpacesList: document.getElementById("contextSpacesList"),
  addContextModal: document.getElementById("addContextModal"),
  closeAddContextBtn: document.getElementById("closeAddContextBtn"),
  newContextTitle: document.getElementById("newContextTitle"),
  newContextBody: document.getElementById("newContextBody"),
  saveNewContextBtn: document.getElementById("saveNewContextBtn"),
  exportBackupBtn: document.getElementById("exportBackupBtn"),
  importBackupInput: document.getElementById("importBackupInput"),
  backupStatus: document.getElementById("backupStatus"),
  openSkillCatalogBtn: document.getElementById("openSkillCatalogBtn"),
  skillCatalogModal: document.getElementById("skillCatalogModal"),
  closeSkillCatalogBtn: document.getElementById("closeSkillCatalogBtn"),
  skillCatalogList: document.getElementById("skillCatalogList"),
  skillsList: document.getElementById("skillsList"),
  chatDropZone: document.getElementById("chatDropZone"),
  attachmentsBar: document.getElementById("attachmentsBar"),
  chatAttachInput: document.getElementById("chatAttachInput"),
  thinkToggle: document.getElementById("thinkToggle"),
  chatMessages: document.getElementById("chatMessages"),
  chatForm: document.getElementById("chatForm"),
  chatInput: document.getElementById("chatInput"),
  sendBtn: document.getElementById("sendBtn"),
  stopBtn: document.getElementById("stopBtn"),
  chatMicBtn: document.getElementById("chatMicBtn"),
  runBenchmarkBtn: document.getElementById("runBenchmarkBtn"),
  benchmarkStatus: document.getElementById("benchmarkStatus"),
  benchmarkResults: document.getElementById("benchmarkResults"),
  customModelTagInput: document.getElementById("customModelTagInput"),
  customModelPullBtn: document.getElementById("customModelPullBtn"),
  customModelPullStatus: document.getElementById("customModelPullStatus"),
  installedModelsBar: document.getElementById("installedModelsBar"),
  presetsGrid: document.getElementById("presetsGrid"),
  whisperModelSelect: document.getElementById("whisperModelSelect"),
  whisperDeviceSelect: document.getElementById("whisperDeviceSelect"),
  whisperMicBtn: document.getElementById("whisperMicBtn"),
  whisperFileInput: document.getElementById("whisperFileInput"),
  whisperClearBtn: document.getElementById("whisperClearBtn"),
  whisperStatus: document.getElementById("whisperStatus"),
  whisperTranscript: document.getElementById("whisperTranscript"),
  whisperPromptInput: document.getElementById("whisperPromptInput"),
  whisperSummarizeBtn: document.getElementById("whisperSummarizeBtn"),
  whisperStopBtn: document.getElementById("whisperStopBtn"),
  exportTitleInput: document.getElementById("exportTitleInput"),
  whisperNotes: document.getElementById("whisperNotes"),
  exportDocxBtn: document.getElementById("exportDocxBtn"),
  exportMdBtn: document.getElementById("exportMdBtn"),
  exportTxtBtn: document.getElementById("exportTxtBtn"),
  exportTransDocxBtn: document.getElementById("exportTransDocxBtn"),
  exportTransMdBtn: document.getElementById("exportTransMdBtn"),
  exportTransTxtBtn: document.getElementById("exportTransTxtBtn"),
  sendNotesToContextBtn: document.getElementById("sendNotesToContextBtn"),
  imgBackendStatus: document.getElementById("imgBackendStatus"),
  imgRefreshBtn: document.getElementById("imgRefreshBtn"),
  imgEngineBanner: document.getElementById("imgEngineBanner"),
  imgEngineInstallStatus: document.getElementById("imgEngineInstallStatus"),
  imgInstallEngineBtn: document.getElementById("imgInstallEngineBtn"),
  imgModelDownloadBanner: document.getElementById("imgModelDownloadBanner"),
  imgBannerTitle: document.getElementById("imgBannerTitle"),
  imgBannerMeta: document.getElementById("imgBannerMeta"),
  imgBannerStatus: document.getElementById("imgBannerStatus"),
  imgBannerDownloadBtn: document.getElementById("imgBannerDownloadBtn"),
  imgEnhancePromptBtn: document.getElementById("imgEnhancePromptBtn"),
  imgModelSelect: document.getElementById("imgModelSelect"),
  imgBackendSelect: document.getElementById("imgBackendSelect"),
  imgPromptInput: document.getElementById("imgPromptInput"),
  imgNegativeInput: document.getElementById("imgNegativeInput"),
  imgSizeSelect: document.getElementById("imgSizeSelect"),
  imgStepsInput: document.getElementById("imgStepsInput"),
  imgCfgInput: document.getElementById("imgCfgInput"),
  imgSeedInput: document.getElementById("imgSeedInput"),
  imgUnloadOllamaCheck: document.getElementById("imgUnloadOllamaCheck"),
  imgGenerateBtn: document.getElementById("imgGenerateBtn"),
  imgGenStatus: document.getElementById("imgGenStatus"),
  imgDownloadLink: document.getElementById("imgDownloadLink"),
  imgPreviewStage: document.getElementById("imgPreviewStage"),
  imgGalleryStrip: document.getElementById("imgGalleryStrip"),
  imgPresetsGrid: document.getElementById("imgPresetsGrid"),
};

// Tabs
document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
  });
});

// Starter workflows
document.querySelectorAll(".prompt-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    els.chatInput.value = (chip.dataset.prompt || "").replace(/\\n/g, "\n");
    els.chatInput.focus();
  });
});

function getModelFitStatus(preset) {
  const hw = state.hardware || {};
  const gpu = hw.gpu || {};
  const ram = hw.ram || {};
  const vramGb = gpu.available ? gpu.vram_total_mb / 1024 : 0;
  const ramGb = ram.total_gb || 0;
  const need = preset.vram_estimate_gb || 0;

  if (vramGb > 0) {
    const undersized =
      (vramGb >= 20 && need < 7.0) ||
      (vramGb >= 11 && need < 4.5) ||
      (vramGb >= 7.5 && need < 2.8);

    if (undersized) {
      return {
        label: "⚡ ULTRA-FAST BUT LIMITED",
        shortLabel: "Ultra-Fast, Limited (better for your setup)",
        cls: "fit-fast",
        note: "Runs super fast, but better/smarter models are available for your setup.",
      };
    }
    if (vramGb >= need + 0.8) {
      return {
        label: "✓ RECOMMENDED",
        shortLabel: "Recommended",
        cls: "fit-ok",
        note: `Fits comfortably in ${vramGb.toFixed(1)} GB VRAM.`,
      };
    }
    if (vramGb >= need - 0.1) {
      return {
        label: "⚠ BORDERLINE (TIGHT VRAM)",
        shortLabel: "Borderline: Tight VRAM",
        cls: "fit-warn",
        note: `Barely fits ${vramGb.toFixed(1)} GB VRAM; long prompts may spill to RAM.`,
      };
    }
    return {
      label: "✕ NOT RECOMMENDED (EXCEEDS VRAM)",
      shortLabel: "Not Recommended: Exceeds VRAM",
      cls: "fit-no",
      note: `Needs ~${need} GB VRAM, exceeding your ${vramGb.toFixed(1)} GB GPU.`,
    };
  }

  // CPU / Integrated GPU fallback
  if (need <= 3.6 && ramGb >= 7.5) {
    return {
      label: "✓ FITS (CPU / RAM)",
      shortLabel: "Fits CPU/RAM",
      cls: "fit-ok",
      note: `Small enough to run on CPU with ${ramGb} GB RAM.`,
    };
  }
  if (ramGb >= need + 4 && need <= 6.2) {
    return {
      label: "⚠ BORDERLINE (TIGHT RAM / CPU)",
      shortLabel: "Borderline: CPU/RAM",
      cls: "fit-warn",
      note: `No dedicated GPU detected; will run slowly on CPU.`,
    };
  }
  return {
    label: "✕ NOT RECOMMENDED (NEEDS GPU)",
    shortLabel: "Not Recommended: Needs GPU",
    cls: "fit-no",
    note: `Too heavy without a dedicated ${Math.ceil(need)}+ GB VRAM GPU.`,
  };
}

function updateHardwareUI(hw) {
  if (!hw) return;
  state.hardware = hw;
  const gpu = hw.gpu || {};
  const ram = hw.ram || {};

  const ramTotal = ram.total_gb ? `${ram.total_gb} GB RAM` : "RAM --";
  let tierMsg = "";

  if (gpu.available) {
    const shortGpu = gpu.name.replace("NVIDIA GeForce ", "");
    const vramGb = (gpu.vram_total_mb / 1024).toFixed(1);
    els.gpuName.textContent = shortGpu;
    els.gpuTemp.textContent = gpu.temp_c != null ? `${gpu.temp_c}°C` : "--°C";
    els.vramBar.style.width = `${gpu.vram_used_pct}%`;
    els.vramText.textContent = `VRAM: ${gpu.vram_used_mb} / ${gpu.vram_total_mb} MB`;

    if (els.hardwareSubtitle) {
      els.hardwareSubtitle.textContent = `${vramGb} GB VRAM · ${shortGpu.toUpperCase()} · ${ramTotal}`;
    }

    if (gpu.vram_total_mb >= 12000) {
      tierMsg = `Tier: High VRAM (${vramGb} GB) — Can run 14B–32B Q4_K_M models 100% in GPU.`;
    } else if (gpu.vram_total_mb >= 7500) {
      tierMsg = `Tier: 8+ GB VRAM (${vramGb} GB) — Great for 7B–12B Q4_K_M models at high speed.`;
    } else if (gpu.vram_total_mb >= 5500) {
      tierMsg = `Tier: 6 GB VRAM (${vramGb} GB) — Sweet spot: Qwen3-8B, Gemma 3 4B, Phi-4-Mini (Q4_K_M) 100% in VRAM.`;
    } else {
      tierMsg = `Tier: Low VRAM (${vramGb} GB) — Best with 3B–4B models (Phi-4-Mini, Gemma 3 4B).`;
    }
  } else {
    const fallbackName = gpu.name || "CPU / Integrated GPU";
    els.gpuName.textContent = fallbackName;
    els.gpuTemp.textContent = "--";
    els.vramText.textContent = "VRAM: N/A (CPU)";
    if (els.hardwareSubtitle) {
      els.hardwareSubtitle.textContent = `${fallbackName.toUpperCase()} · ${ramTotal}`;
    }
    tierMsg = `Tier: CPU / System RAM (${ramTotal}) — Best with smaller models (Phi-4-Mini 3.8B, Qwen3.5 4B) and CPU Whisper.`;
  }

  if (ram.total_gb) {
    els.ramText.textContent = `RAM: ${ram.used_gb} / ${ram.total_gb} GB`;
  }

  if (els.benchmarkHardwareText) {
    const gpuLine = gpu.available
      ? `${gpu.name} (${gpu.vram_free_mb} / ${gpu.vram_total_mb} MB VRAM free)`
      : "No NVIDIA GPU detected (CPU mode)";
    const ramLine = ram.total_gb ? `${ram.available_gb} / ${ram.total_gb} GB RAM available` : "";
    els.benchmarkHardwareText.textContent = `${gpuLine} · ${ramLine}\n${tierMsg}`;
  }

  updateGuideCards(gpu, ram);
}

function updateGuideCards(gpu, ram) {
  if (!els.guideGoodList || !els.guideLimitList) return;
  const vramGb = gpu.available ? gpu.vram_total_mb / 1024 : 0;
  const ramGb = ram.total_gb || 0;

  let good = [];
  let limitTitle = "HARDWARE LIMITS";
  let limits = [];

  if (vramGb >= 20) {
    limitTitle = `HITS ${vramGb.toFixed(0)} GB VRAM LIMITS`;
    good = [
      "<strong>Flagship 32B Models:</strong> Qwen3 32B &amp; Qwen 2.5 Coder 32B fit comfortably in VRAM at 35–60+ tok/s.",
      "<strong>Multitasking Workflows:</strong> Run a 14B LLM alongside Whisper CUDA, Blender MCP, or Flux/SDXL.",
      "<strong>Long Contexts &amp; Vision:</strong> High-context coding, document analysis, and multimodal vision run smoothly.",
    ];
    limits = [
      "<strong>70B+ Models:</strong> Will spill into system RAM unless heavily quantized (Q2/Q3).",
      "<strong>Massive Batch Rendering + 32B LLM:</strong> Unload the LLM before heavy Unreal/Cycles/video-gen runs.",
    ];
  } else if (vramGb >= 11) {
    limitTitle = `HITS ${vramGb.toFixed(0)} GB VRAM LIMITS`;
    good = [
      "<strong>12B–14B Powerhouses:</strong> Qwen3 14B, Phi-4 14B, Qwen 2.5 Coder 14B, Ministral 3 14B &amp; Gemma 4 12B fit in VRAM.",
      "<strong>Blender MCP + LLM:</strong> Lightweight socket + bpy bridge runs smoothly alongside 8B–14B models.",
      "<strong>Whisper CUDA &amp; Image Gen:</strong> Whisper medium/large and SDXL/Flux run fast (unload LLM for heavy image gen).",
    ];
    limits = [
      "<strong>32B–70B LLMs:</strong> Spill into system RAM over PCIe, dropping speed noticeably.",
      "<strong>14B LLM + Unreal/Flux Together:</strong> Unload the LLM first to avoid VRAM contention.",
    ];
  } else if (vramGb >= 7.5) {
    limitTitle = `HITS ${vramGb.toFixed(0)} GB VRAM LIMITS`;
    good = [
      "<strong>8B–9B Daily Drivers:</strong> Qwen3.5 9B, Ministral 3 8B, and Qwen3 8B fit in VRAM with room for context.",
      "<strong>Blender MCP &amp; Coding Skills:</strong> Full tool-calling and Python execution with ~0 extra VRAM.",
      "<strong>Whisper &amp; Light Image Gen:</strong> Whisper small on CUDA or SD 1.5 / SDXL Turbo (unload LLM first).",
    ];
    limits = [
      "<strong>14B–32B LLMs:</strong> Exceed 8 GB VRAM and spill into system RAM (12B is borderline with long prompts).",
      "<strong>Unreal / Unity + LLM Together:</strong> Game engines compete for VRAM; close one before running the other.",
    ];
  } else if (vramGb >= 5.5) {
    limitTitle = "HITS 6 GB VRAM LIMITS";
    good = [
      "<strong>3B–8B Q4_K_M Models:</strong> Qwen3 8B, Qwen 2.5 Coder 7B, Gemma 3 4B, and Phi-4 Mini fit in 6 GB VRAM.",
      "<strong>Blender MCP:</strong> Lightweight Python socket + bpy bridge uses ~0 extra VRAM alongside 4B–8B models.",
      "<strong>Whisper CPU / CUDA:</strong> Whisper base on CPU uses 0 VRAM; Whisper small on CUDA is fast when LLM is unloaded.",
      "<strong>Light Image Gen:</strong> SD 1.5 or SDXL Turbo with --medvram works (~2–5s/image) when LLM is unloaded.",
    ];
    limits = [
      "<strong>9B–32B LLMs:</strong> Spill into system RAM over PCIe, dropping speed to ~2–10 tok/s.",
      "<strong>Unreal / Unity + Local LLM:</strong> Game engines already use 3–5+ GB VRAM, causing contention.",
      "<strong>Flux / Full SDXL + LLM Together:</strong> Unload one before running the other.",
    ];
  } else {
    limitTitle = `HITS CPU / ${ramGb || "?"} GB RAM LIMITS`;
    good = [
      "<strong>1.7B–4B Tiny Models:</strong> Qwen3 1.7B, Llama 3.2 3B, Phi-4 Mini, and Qwen3.5 4B run on CPU + system RAM.",
      "<strong>Offline Whisper (CPU):</strong> whisper-tiny and whisper-base transcribe meetings using 0 GPU VRAM.",
      "<strong>Notes &amp; Coding Skills:</strong> Python runner, Word (.docx) export, and Blender bpy script generation.",
    ];
    limits = [
      "<strong>8B–32B LLMs:</strong> Too slow or heavy without a dedicated 6–12+ GB NVIDIA GPU.",
      "<strong>Local Image Gen / Heavy 3D + LLM:</strong> Not recommended on CPU-only / integrated graphics.",
    ];
  }

  els.guideLimitTitle.textContent = limitTitle;
  els.guideGoodList.innerHTML = good.map((item) => `<li>${item}</li>`).join("");
  els.guideLimitList.innerHTML = limits.map((item) => `<li>${item}</li>`).join("");
}

function populateModels() {
  const backend = els.backendSelect.value;
  els.modelSelect.innerHTML = "";

  if (backend === "demo") {
    els.modelSelect.disabled = false;
    const opt = document.createElement("option");
    opt.value = "demo-6gb-simulator";
    opt.textContent = "SAIL Demo Simulator (Live Skills)";
    opt.dataset.installed = "true";
    els.modelSelect.appendChild(opt);
    updateDownloadBanner();
    return;
  }

  const info = state.backends[backend];
  if (backend === "ollama" && !(info && info.running)) {
    const opt = document.createElement("option");
    opt.value = "";
    opt.textContent = "Ollama offline — click ▶ START OLLAMA";
    opt.dataset.installed = "true";
    els.modelSelect.appendChild(opt);
    els.modelSelect.disabled = true;
    updateDownloadBanner();
    return;
  }

  els.modelSelect.disabled = false;
  const installed = (info && info.models) || [];

  const norm = (t) => (t || "").replace(/:latest$/, "");
  const isTagInstalled = (tag) => installed.some((m) => norm(m) === norm(tag));
  const getPresetForTag = (tag) => state.presets.find((p) => norm(p.ollama_tag) === norm(tag));

  const fitRank = { "fit-ok": 0, "fit-fast": 1, "fit-warn": 2, "fit-no": 3 };
  const sortScore = (p) => (p.quality_score != null ? p.quality_score : p.vram_estimate_gb * 10);

  if (installed.length > 0) {
    const sortedInstalled = [...installed].sort((a, b) => {
      const pa = getPresetForTag(a);
      const pb = getPresetForTag(b);
      return (pb ? sortScore(pb) : 0) - (pa ? sortScore(pa) : 0);
    });
    sortedInstalled.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m;
      opt.textContent = `${m} (installed)`;
      opt.dataset.installed = "true";
      els.modelSelect.appendChild(opt);
    });
  }

  const runnablePresets = state.presets
    .filter((p) => !isTagInstalled(p.ollama_tag))
    .map((p) => ({ preset: p, fit: getModelFitStatus(p) }))
    .filter((entry) => backend !== "ollama" || entry.fit.cls !== "fit-no")
    .sort((a, b) => {
      const rankDiff = fitRank[a.fit.cls] - fitRank[b.fit.cls];
      if (rankDiff !== 0) return rankDiff;
      return sortScore(b.preset) - sortScore(a.preset);
    });

  runnablePresets.forEach(({ preset: p, fit }) => {
    const opt = document.createElement("option");
    opt.value = p.ollama_tag;
    opt.textContent = `${p.name}${backend === "ollama" ? ` (${fit.shortLabel})` : ""}`;
    opt.dataset.installed = "false";
    els.modelSelect.appendChild(opt);
  });
  state.lastSelectedModel = els.modelSelect.value;
  updateDownloadBanner();
}

function updateDownloadBanner() {
  const backend = els.backendSelect.value;
  const ollamaRunning = state.backends.ollama && state.backends.ollama.running;
  const selected = els.modelSelect.options[els.modelSelect.selectedIndex];
  if (backend !== "ollama" || !ollamaRunning || !selected || selected.dataset.installed !== "false") {
    els.modelDownloadBanner.style.display = "none";
    return;
  }
  const tag = selected.value;
  const preset = state.presets.find((p) => p.ollama_tag === tag);
  const fit = preset ? getModelFitStatus(preset) : null;
  els.bannerModelTitle.textContent = `${preset ? preset.name : tag} is not downloaded yet`;
  const warnSuffix = preset && preset.warning ? ` · ${preset.warning}` : "";
  els.bannerModelMeta.textContent = preset
    ? `${preset.quantization} · ${preset.expected_tok_s} · ${fit.label}${warnSuffix}`
    : `Stored in Ollama's local model folder for SAIL-Local-AI`;
  els.bannerPullBar.style.width = "0%";
  els.bannerPullStatus.textContent = "Click to download via Ollama";
  els.bannerPullBtn.disabled = false;
  els.modelDownloadBanner.style.display = "flex";
}

els.modelSelect.addEventListener("change", () => {
  const prev = state.lastSelectedModel;
  const next = els.modelSelect.value;
  if (
    els.backendSelect.value === "ollama" &&
    state.backends.ollama &&
    state.backends.ollama.running &&
    prev &&
    prev !== next
  ) {
    fetch("/api/ollama/unload", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model: prev }),
    }).catch(() => {});
  }
  state.lastSelectedModel = next;
  updateDownloadBanner();
});
els.bannerDismissBtn.addEventListener("click", () => {
  els.modelDownloadBanner.style.display = "none";
});
els.bannerPullBtn.addEventListener("click", () => {
  const tag = els.modelSelect.value;
  if (tag) {
    pullOllamaModel(tag, els.bannerPullBtn, els.bannerPullStatus, els.bannerPullBar);
  }
});

function isMcpSkill(id, name = "") {
  const s = `${id} ${name}`.toLowerCase();
  return s.includes("mcp") || s.includes("blender") || s.includes("unreal") || s.includes("unity") || s.includes("after_effects");
}

function renderSkills() {
  els.skillsList.innerHTML = "";
  state.skills.forEach((s) => {
    const card = document.createElement("div");
    card.className = "skill-card";
    const mcpNotice = isMcpSkill(s.id, s.name)
      ? `<div class="hint" style="color: var(--warn); font-size: 11px;">⚠ Executes local commands/scripts — save backups. <a href="https://modelcontextprotocol.io" target="_blank" rel="noopener noreferrer">modelcontextprotocol.io ↗</a></div>`
      : "";
    card.innerHTML = `
      <div class="skill-header">
        <label class="skill-title">
          <input type="checkbox" class="skill-toggle" value="${s.id}" ${s.default_enabled ? "checked" : ""} />
          ${s.name}
        </label>
        <span class="skill-badge">${s.badge}</span>
      </div>
      <p class="hint">${s.description}</p>
      ${mcpNotice}
    `;
    els.skillsList.appendChild(card);
  });
}

function getSkillFit(minVramGb) {
  if (!minVramGb || minVramGb <= 0) {
    return { label: "✓ FITS ALL TIERS", cls: "fit-ok" };
  }
  const gpu = (state.hardware && state.hardware.gpu) || {};
  const vramGb = gpu.available ? gpu.vram_total_mb / 1024 : 0;
  if (vramGb >= minVramGb) {
    return { label: "✓ FITS YOUR GPU", cls: "fit-ok" };
  }
  if (vramGb >= minVramGb - 2.0 && vramGb > 0) {
    return { label: `⚠ TIGHT (${minVramGb} GB REC)`, cls: "fit-warn" };
  }
  return { label: `✕ NEEDS ${minVramGb}+ GB VRAM`, cls: "fit-no" };
}

async function openSkillCatalog() {
  els.skillCatalogModal.style.display = "flex";
  els.skillCatalogList.innerHTML = `<div class="hint mono">Loading skill catalog...</div>`;
  try {
    const res = await fetch("/api/skills/catalog");
    const data = await res.json();
    els.skillCatalogList.innerHTML = "";
    (data.catalog || []).forEach((item) => {
      const fit = getSkillFit(item.min_vram_gb);
      const mcpWarn = isMcpSkill(item.id, item.name)
        ? `<div class="hint" style="color: var(--warn); font-size: 11px;">⚠ Risk: executes local scripts/changes in your open app — save backups first. <a href="https://modelcontextprotocol.io" target="_blank" rel="noopener noreferrer">modelcontextprotocol.io ↗</a></div>`
        : "";
      const card = document.createElement("div");
      card.className = "context-space-item";
      card.innerHTML = `
        <div class="section-row">
          <div>
            <strong>${escapeHtml(item.name)}</strong>
            <span class="skill-badge" style="margin-left:6px;">${escapeHtml(item.badge)}</span>
          </div>
          <span class="fit-badge ${fit.cls}">${fit.label}</span>
        </div>
        <div class="hint">${escapeHtml(item.description)}</div>
        ${mcpWarn}
        <div class="section-row">
          <span class="hint mono">Pairs with: ${escapeHtml(item.recommended_models)}</span>
          <label class="skill-title">
            <input type="checkbox" class="catalog-check" ${item.installed ? "checked" : ""} />
            ${item.installed ? "Installed" : "Install &amp; Enable"}
          </label>
        </div>
      `;
      const cb = card.querySelector(".catalog-check");
      cb.addEventListener("change", async () => {
        cb.disabled = true;
        const endpoint = cb.checked ? "/api/skills/install" : "/api/skills/uninstall";
        const r = await fetch(endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ skill_id: item.id }),
        });
        const out = await r.json();
        if (out.skills) {
          state.skills = out.skills;
          renderSkills();
        }
        cb.disabled = false;
        openSkillCatalog();
      });
      els.skillCatalogList.appendChild(card);
    });
  } catch (err) {
    els.skillCatalogList.innerHTML = `<div class="hint">Failed to load catalog: ${err.message}</div>`;
  }
}

els.openSkillCatalogBtn.addEventListener("click", openSkillCatalog);
els.closeSkillCatalogBtn.addEventListener("click", () => {
  els.skillCatalogModal.style.display = "none";
});

function renderPresets() {
  els.presetsGrid.innerHTML = "";
  const installed = (state.backends.ollama && state.backends.ollama.models) || [];
  const norm = (t) => (t || "").replace(/:latest$/, "");
  const isTagInstalled = (tag) => installed.some((m) => norm(m) === norm(tag));
  const fitRank = { "fit-ok": 0, "fit-fast": 1, "fit-warn": 2, "fit-no": 3 };
  const sortScore = (p) => (p.quality_score != null ? p.quality_score : p.vram_estimate_gb * 10);

  const sorted = state.presets
    .map((p) => ({ preset: p, fit: getModelFitStatus(p) }))
    .sort((a, b) => {
      const rankDiff = fitRank[a.fit.cls] - fitRank[b.fit.cls];
      if (rankDiff !== 0) return rankDiff;
      return sortScore(b.preset) - sortScore(a.preset);
    });

  sorted.forEach(({ preset: p, fit }) => {
    const isInstalled = isTagInstalled(p.ollama_tag);
    const warnHtml = p.warning
      ? `<div class="hint" style="color: var(--warn); border-left: 3px solid var(--warn); padding: 4px 8px; background: var(--bg); font-size: 11px;">${escapeHtml(p.warning)}</div>`
      : "";
    const card = document.createElement("div");
    card.className = "preset-card";
    card.innerHTML = `
      <div class="section-row">
        <h4>${p.name}</h4>
        <span class="fit-badge ${fit.cls}" title="${fit.note}">${fit.label}</span>
      </div>
      <div class="hint mono">${p.tier} · ${isInstalled ? "✓ INSTALLED" : "NOT PULLED"}</div>
      <div class="hint"><strong>Params:</strong> ${p.params} · <strong>Size:</strong> ${p.quantization}</div>
      <div class="hint"><strong>Speed:</strong> ${p.expected_tok_s}</div>
      <p class="hint">${p.strengths}</p>
      ${warnHtml}
      <div class="section-row">
        <code>ollama pull ${p.ollama_tag}</code>
        <button class="btn-mini pull-model-btn" data-tag="${p.ollama_tag}">${isInstalled ? "↻ RE-PULL" : "↓ PULL"}</button>
      </div>
      <div class="hint mono pull-status"></div>
    `;
    const btn = card.querySelector(".pull-model-btn");
    const statusEl = card.querySelector(".pull-status");
    btn.addEventListener("click", () => pullOllamaModel(p.ollama_tag, btn, statusEl));
    els.presetsGrid.appendChild(card);
  });
  renderInstalledModels();
}

function renderInstalledModels() {
  if (!els.installedModelsBar) return;
  els.installedModelsBar.innerHTML = "";
  const info = state.backends.ollama || {};
  const list = info.models_info || (info.models || []).map((name) => ({ name, size_gb: null }));
  if (!info.running || list.length === 0) {
    els.installedModelsBar.innerHTML = `<span class="hint mono">${info.running ? "No Ollama models downloaded yet." : "Start Ollama to view/manage downloaded models."}</span>`;
    return;
  }
  list.forEach((m) => {
    const pill = document.createElement("div");
    pill.className = "installed-model-pill";
    const sizeStr = m.size_gb != null ? `${m.size_gb} GB` : "";
    pill.innerHTML = `<span>${escapeHtml(m.name)}${sizeStr ? ` · <strong>${sizeStr}</strong>` : ""}</span><button class="history-del" title="Delete model from disk">🗑</button>`;
    pill.querySelector(".history-del").addEventListener("click", async () => {
      if (!confirm(`Delete "${m.name}" from Ollama to free ${sizeStr || "disk"} space?`)) return;
      await fetch("/api/ollama/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ model: m.name }),
      });
      await loadStatus(false);
    });
    els.installedModelsBar.appendChild(pill);
  });
}

if (els.customModelPullBtn) {
  els.customModelPullBtn.addEventListener("click", () => {
    const tag = (els.customModelTagInput.value || "").trim();
    if (!tag) return;
    pullOllamaModel(tag, els.customModelPullBtn, els.customModelPullStatus);
  });
}

async function pullOllamaModel(tag, btn, statusEl, progressBarEl = null) {
  btn.disabled = true;
  statusEl.textContent = `Starting download for ${tag}...`;
  if (progressBarEl) progressBarEl.style.width = "0%";
  try {
    const resp = await fetch("/api/ollama/pull", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model: tag }),
    });
    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n\n");
      buffer = lines.pop() || "";
      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const ev = JSON.parse(line.slice(6));
        if (ev.error) {
          statusEl.textContent = `Error: ${ev.error}`;
          return;
        }
        if (ev.total && ev.completed != null) {
          const pct = Math.round((ev.completed / ev.total) * 100);
          statusEl.textContent = `${ev.status || "Downloading"}: ${pct}%`;
          if (progressBarEl) progressBarEl.style.width = `${pct}%`;
        } else if (ev.status) {
          statusEl.textContent = ev.status;
        }
      }
    }
    statusEl.textContent = `✓ ${tag} ready!`;
    if (progressBarEl) progressBarEl.style.width = "100%";
    await loadStatus(false);
  } catch (err) {
    statusEl.textContent = `Pull failed: ${err.message}`;
  } finally {
    btn.disabled = false;
  }
}

function initContextAndHistory() {
  const savedCtx = localStorage.getItem(CONTEXT_KEY) || "";
  els.contextRoomInput.value = savedCtx;

  try {
    state.contextSpaces = JSON.parse(localStorage.getItem(CONTEXT_SPACES_KEY) || "[]");
  } catch (_) {
    state.contextSpaces = [];
  }

  updateContextBadge();
  renderContextSpaces();

  els.contextRoomInput.addEventListener("input", () => {
    localStorage.setItem(CONTEXT_KEY, els.contextRoomInput.value);
    updateContextBadge();
  });

  try {
    state.history = JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  } catch (_) {
    state.history = [];
  }
  renderHistoryList();
}

function getFullContextRoom() {
  const parts = [];
  const base = els.contextRoomInput.value.trim();
  if (base) parts.push(base);
  state.contextSpaces.forEach((sp) => {
    if (sp.body && sp.body.trim()) {
      parts.push(`[${sp.title || "Context"}]\n${sp.body.trim()}`);
    }
  });
  return parts.join("\n\n---\n\n");
}

function updateContextBadge() {
  const len = getFullContextRoom().length;
  const count = state.contextSpaces.length;
  els.contextStatus.textContent = len > 0 ? `Active (${len} chars)` : "Empty";
  els.openContextRoomBtn.textContent = `OPEN CONTEXT ROOM (${count} SPACE${count === 1 ? "" : "S"}) →`;
}

function persistContextSpaces() {
  localStorage.setItem(CONTEXT_SPACES_KEY, JSON.stringify(state.contextSpaces));
  updateContextBadge();
  renderContextSpaces();
}

function addContextSpace(title, body) {
  if (!body || !body.trim()) return;
  state.contextSpaces.push({
    id: `ctx_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
    title: (title || "Context Note").trim(),
    body: body.trim(),
  });
  persistContextSpaces();
}

function deleteContextSpace(id) {
  state.contextSpaces = state.contextSpaces.filter((s) => s.id !== id);
  persistContextSpaces();
}

function renderContextSpaces() {
  els.contextSpacesList.innerHTML = "";
  if (state.contextSpaces.length === 0) {
    els.contextSpacesList.innerHTML = `<div class="hint">No extra context spaces yet. Click <strong>+ ADD CONTEXT BOX</strong> to append one.</div>`;
    return;
  }
  state.contextSpaces.forEach((sp, idx) => {
    const card = document.createElement("div");
    card.className = "context-space-item";
    card.innerHTML = `
      <div class="section-row">
        <strong>${String(idx + 1).padStart(2, "0")} / ${escapeHtml(sp.title)}</strong>
        <button class="history-del" title="Delete context space">🗑 DELETE</button>
      </div>
      <div class="context-space-body">${escapeHtml(sp.body)}</div>
    `;
    card.querySelector(".history-del").addEventListener("click", () => deleteContextSpace(sp.id));
    els.contextSpacesList.appendChild(card);
  });
}

els.openContextRoomBtn.addEventListener("click", () => {
  renderContextSpaces();
  els.contextRoomModal.style.display = "flex";
});
els.closeContextRoomBtn.addEventListener("click", () => {
  els.contextRoomModal.style.display = "none";
});
els.openAddContextBtn.addEventListener("click", () => {
  els.newContextTitle.value = "";
  els.newContextBody.value = "";
  els.addContextModal.style.display = "flex";
  els.newContextTitle.focus();
});
els.closeAddContextBtn.addEventListener("click", () => {
  els.addContextModal.style.display = "none";
});
els.saveNewContextBtn.addEventListener("click", () => {
  const body = els.newContextBody.value.trim();
  if (!body) return;
  addContextSpace(els.newContextTitle.value || `Context #${state.contextSpaces.length + 1}`, body);
  els.addContextModal.style.display = "none";
});

function persistHistory() {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(state.history));
}

function saveCurrentChat() {
  if (state.messages.length === 0) return;
  const firstUser = state.messages.find((m) => m.role === "user");
  const title = (firstUser ? firstUser.content : "New Chat").slice(0, 42);

  if (!state.currentChatId) {
    state.currentChatId = `chat_${Date.now()}`;
    state.history.unshift({
      id: state.currentChatId,
      title,
      messages: [...state.messages],
      updatedAt: Date.now(),
    });
  } else {
    const existing = state.history.find((c) => c.id === state.currentChatId);
    if (existing) {
      existing.title = title;
      existing.messages = [...state.messages];
      existing.updatedAt = Date.now();
    }
  }
  persistHistory();
  renderHistoryList();
}

function renderHistoryList() {
  els.historyList.innerHTML = "";
  if (state.history.length === 0) {
    els.historyList.innerHTML = `<div class="hint">No saved chats yet.</div>`;
    return;
  }

  state.history.forEach((chat) => {
    const item = document.createElement("div");
    item.className = `history-item ${chat.id === state.currentChatId ? "active" : ""}`;

    const titleSpan = document.createElement("span");
    titleSpan.className = "history-title";
    titleSpan.textContent = chat.title;
    titleSpan.title = chat.title;
    titleSpan.addEventListener("click", () => loadChat(chat.id));

    const delBtn = document.createElement("button");
    delBtn.className = "history-del";
    delBtn.textContent = "🗑";
    delBtn.title = "Delete chat";
    delBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      deleteChat(chat.id);
    });

    item.appendChild(titleSpan);
    item.appendChild(delBtn);
    els.historyList.appendChild(item);
  });
}

function startNewChat() {
  if (state.isStreaming) return;
  state.currentChatId = null;
  state.messages = [];
  els.chatMessages.innerHTML = `
    <div class="welcome-card">
      <h2>New Chat</h2>
      <p class="hint">Context Room notes are automatically shared with the model from the start.</p>
    </div>`;
  renderHistoryList();
}

function loadChat(chatId) {
  if (state.isStreaming) return;
  const chat = state.history.find((c) => c.id === chatId);
  if (!chat) return;
  state.currentChatId = chat.id;
  state.messages = [...chat.messages];
  els.chatMessages.innerHTML = "";
  state.messages.forEach((m) => {
    const div = appendMessage(m.role, "");
    if (m.role === "assistant") {
      div.innerHTML = formatSimpleMarkdown(m.content || "");
    } else {
      div.textContent = m.content || "";
    }
  });
  renderHistoryList();
}

function deleteChat(chatId) {
  state.history = state.history.filter((c) => c.id !== chatId);
  persistHistory();
  if (state.currentChatId === chatId) {
    startNewChat();
  } else {
    renderHistoryList();
  }
}

els.newChatBtn.addEventListener("click", startNewChat);

function getEnabledSkills() {
  return Array.from(document.querySelectorAll(".skill-toggle:checked")).map((cb) => cb.value);
}

async function loadStatus(autoStartOllama = true) {
  try {
    const prevModel = els.modelSelect.value;
    let res = await fetch("/api/status");
    let data = await res.json();
    state.backends = data.backends || {};
    state.presets = data.presets || [];
    state.skills = data.skills || [];

    let ollamaUp = state.backends.ollama && state.backends.ollama.running;
    if (!ollamaUp && autoStartOllama && els.backendSelect.value === "ollama") {
      els.backendStatusBadge.textContent = "⏳ Starting Ollama...";
      try {
        const startRes = await fetch("/api/ollama/start", { method: "POST" });
        const startData = await startRes.json();
        if (startData.started && startData.status) {
          state.backends.ollama = startData.status;
          ollamaUp = true;
        }
      } catch (_) {}
    }

    updateHardwareUI(data.hardware);
    renderSkills();
    renderPresets();

    const openaiUp = state.backends.openai_compat && state.backends.openai_compat.running;

    if (ollamaUp) {
      if (els.backendSelect.value === "demo") {
        els.backendSelect.value = "ollama";
      }
      const count = state.backends.ollama.models.length;
      els.backendStatusBadge.textContent = `● Ollama Online (${count} model${count === 1 ? "" : "s"})`;
      els.welcomeHint.textContent = `Ollama is online with ${count} pulled model(s). Ready for local inference!`;
      els.ollamaToggleBtn.textContent = "■ STOP OLLAMA";
      els.ollamaToggleBtn.dataset.running = "true";
      els.unloadModelBtn.disabled = false;
    } else if (openaiUp) {
      els.backendStatusBadge.textContent = "● OpenAI-Compat Server Online";
      els.welcomeHint.textContent = "Local OpenAI-compatible server detected on port 1234.";
      els.ollamaToggleBtn.textContent = "▶ START OLLAMA";
      els.ollamaToggleBtn.dataset.running = "false";
      els.unloadModelBtn.disabled = true;
    } else {
      els.backendStatusBadge.textContent = "⚠ Ollama Offline (click ▶ START OLLAMA)";
      els.welcomeHint.textContent =
        "Ollama is offline. Click ▶ START OLLAMA in the top bar to launch it.";
      els.ollamaToggleBtn.textContent = "▶ START OLLAMA";
      els.ollamaToggleBtn.dataset.running = "false";
      els.unloadModelBtn.disabled = true;
    }

    populateModels();
    if (prevModel && Array.from(els.modelSelect.options).some((o) => o.value === prevModel)) {
      els.modelSelect.value = prevModel;
    }
  } catch (err) {
    els.backendStatusBadge.textContent = "Error checking status";
  }
}

els.backendSelect.addEventListener("change", populateModels);
els.refreshStatusBtn.addEventListener("click", () => loadStatus(false));

els.ollamaToggleBtn.addEventListener("click", async () => {
  const isRunning = els.ollamaToggleBtn.dataset.running === "true";
  els.ollamaToggleBtn.disabled = true;
  try {
    if (isRunning) {
      els.backendStatusBadge.textContent = "⏳ Stopping Ollama...";
      await fetch("/api/ollama/stop", { method: "POST" });
    } else {
      els.backendStatusBadge.textContent = "⏳ Starting Ollama...";
      await fetch("/api/ollama/start", { method: "POST" });
    }
    await loadStatus(false);
  } finally {
    els.ollamaToggleBtn.disabled = false;
  }
});

els.unloadModelBtn.addEventListener("click", async () => {
  const model = els.modelSelect.value;
  if (!model) return;
  els.unloadModelBtn.disabled = true;
  els.unloadModelBtn.textContent = "UNLOADING...";
  try {
    await fetch("/api/ollama/unload", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model }),
    });
    const hwRes = await fetch("/api/hardware");
    updateHardwareUI(await hwRes.json());
  } finally {
    els.unloadModelBtn.textContent = "⏏ UNLOAD VRAM";
    els.unloadModelBtn.disabled = false;
  }
});

function appendMessage(role, initialText = "") {
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  div.textContent = initialText;
  els.chatMessages.appendChild(div);
  els.chatMessages.scrollTop = els.chatMessages.scrollHeight;
  return div;
}

function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function _renderKatexSafe(tex, displayMode) {
  if (typeof window.katex !== "undefined") {
    try {
      return window.katex.renderToString(tex.trim(), { displayMode, throwOnError: false });
    } catch (_) {}
  }
  return escapeHtml(displayMode ? `$$${tex}$$` : `$${tex}$`);
}

function formatSimpleMarkdown(text) {
  const parts = text.split(/```(\w*)\n([\s\S]*?)```/g);
  let html = "";
  for (let i = 0; i < parts.length; i += 3) {
    let seg = parts[i] || "";
    const mathTokens = [];
    const stash = (rendered) => {
      const idx = mathTokens.length;
      mathTokens.push(rendered);
      return `@@MATH_${idx}@@`;
    };

    // Block math: $$...$$ and \[...\]
    seg = seg.replace(/\$\$([\s\S]+?)\$\$/g, (_, m) => stash(_renderKatexSafe(m, true)));
    seg = seg.replace(/\\\[([\s\S]+?)\\\]/g, (_, m) => stash(_renderKatexSafe(m, true)));
    // Inline math: \(...\) and $...$
    seg = seg.replace(/\\\((.+?)\\\)/g, (_, m) => stash(_renderKatexSafe(m, false)));
    seg = seg.replace(/\$([^\n$]+?)\$/g, (_, m) => stash(_renderKatexSafe(m, false)));

    seg = escapeHtml(seg)
      .replace(/^###\s+(.+)$/gm, "<h3>$1</h3>")
      .replace(/^##\s+(.+)$/gm, "<h2>$1</h2>")
      .replace(/^#\s+(.+)$/gm, "<h1>$1</h1>")
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>");

    seg = seg.replace(/@@MATH_(\d+)@@/g, (_, idx) => mathTokens[Number(idx)] || "");
    html += seg;

    if (i + 2 < parts.length) {
      const codeEsc = escapeHtml(parts[i + 2]);
      html += `<div class="code-block-wrap"><button type="button" class="copy-code-btn">COPY</button><pre><code>${codeEsc}</code></pre></div>`;
    }
  }
  return html;
}

els.chatMessages.addEventListener("click", (e) => {
  const btn = e.target.closest(".copy-code-btn");
  if (!btn) return;
  const code = btn.parentElement.querySelector("code")?.textContent || "";
  navigator.clipboard?.writeText(code).then(() => {
    btn.textContent = "COPIED";
    setTimeout(() => { btn.textContent = "COPY"; }, 1200);
  });
});

// Attachments (PDF/DOCX/TXT + Vision Images)
function renderAttachmentsBar() {
  if (!els.attachmentsBar) return;
  els.attachmentsBar.innerHTML = "";
  const total = state.attachedDocs.length + state.attachedImages.length;
  els.attachmentsBar.style.display = total > 0 ? "flex" : "none";

  state.attachedDocs.forEach((doc, idx) => {
    const chip = document.createElement("span");
    chip.className = "attach-chip";
    chip.innerHTML = `📄 ${escapeHtml(doc.filename)} (${Math.round(doc.chars / 1000)}k chars) <button type="button" class="history-del">✕</button>`;
    chip.querySelector("button").addEventListener("click", () => {
      state.attachedDocs.splice(idx, 1);
      renderAttachmentsBar();
    });
    els.attachmentsBar.appendChild(chip);
  });

  state.attachedImages.forEach((img, idx) => {
    const chip = document.createElement("span");
    chip.className = "attach-chip";
    chip.innerHTML = `<img src="${img.dataUrl}" alt="img" /> ${escapeHtml(img.filename)} <button type="button" class="history-del">✕</button>`;
    chip.querySelector("button").addEventListener("click", () => {
      state.attachedImages.splice(idx, 1);
      renderAttachmentsBar();
    });
    els.attachmentsBar.appendChild(chip);
  });
}

async function handleAttachFiles(fileList) {
  for (const file of Array.from(fileList || [])) {
    if (file.type.startsWith("image/")) {
      const dataUrl = await new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.readAsDataURL(file);
      });
      const b64 = String(dataUrl).split(",")[1] || "";
      state.attachedImages.push({ filename: file.name || "image.png", dataUrl, base64: b64 });
      renderAttachmentsBar();
    } else {
      const form = new FormData();
      form.append("file", file, file.name);
      try {
        const res = await fetch("/api/doc/extract", { method: "POST", body: form });
        const data = await res.json();
        if (data.ok) {
          state.attachedDocs.push({ filename: data.filename, text: data.text, chars: data.chars });
          renderAttachmentsBar();
        } else {
          alert(`Could not read ${file.name}: ${data.error}`);
        }
      } catch (err) {
        alert(`Upload failed: ${err.message}`);
      }
    }
  }
}

if (els.chatAttachInput) {
  els.chatAttachInput.addEventListener("change", (e) => {
    handleAttachFiles(e.target.files);
    e.target.value = "";
  });
}

if (els.chatDropZone) {
  els.chatDropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    els.chatDropZone.classList.add("drag-over");
  });
  els.chatDropZone.addEventListener("dragleave", () => {
    els.chatDropZone.classList.remove("drag-over");
  });
  els.chatDropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    els.chatDropZone.classList.remove("drag-over");
    if (e.dataTransfer?.files?.length) {
      handleAttachFiles(e.dataTransfer.files);
    }
  });
}

els.chatInput.addEventListener("paste", (e) => {
  const items = e.clipboardData?.items || [];
  const imgs = [];
  for (const it of items) {
    if (it.type && it.type.startsWith("image/")) {
      const f = it.getAsFile();
      if (f) imgs.push(f);
    }
  }
  if (imgs.length > 0) handleAttachFiles(imgs);
});

// Export / Import Backup (.json)
if (els.exportBackupBtn) {
  els.exportBackupBtn.addEventListener("click", () => {
    const payload = {
      exportedAt: new Date().toISOString(),
      contextBio: els.contextRoomInput.value || "",
      contextSpaces: state.contextSpaces || [],
      history: state.history || [],
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "sail_local_ai_backup.json";
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    els.backupStatus.textContent = "Exported backup!";
  });
}

if (els.importBackupInput) {
  els.importBackupInput.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    try {
      const data = JSON.parse(await file.text());
      if (typeof data.contextBio === "string") {
        els.contextRoomInput.value = data.contextBio;
        localStorage.setItem(CONTEXT_KEY, data.contextBio);
      }
      if (Array.isArray(data.contextSpaces)) {
        state.contextSpaces = data.contextSpaces;
        localStorage.setItem(CONTEXT_SPACES_KEY, JSON.stringify(state.contextSpaces));
      }
      if (Array.isArray(data.history)) {
        state.history = data.history;
        persistHistory();
        renderHistoryList();
      }
      updateContextBadge();
      renderContextSpaces();
      els.backupStatus.textContent = "Backup imported!";
    } catch (err) {
      els.backupStatus.textContent = `Invalid backup JSON: ${err.message}`;
    }
    e.target.value = "";
  });
}

async function sendMessage(text) {
  if (!text.trim() || state.isStreaming) return;
  state.isStreaming = true;
  state.abortController = new AbortController();
  els.sendBtn.style.display = "none";
  els.stopBtn.style.display = "inline-block";

  const attachedImages = state.attachedImages.map((i) => i.base64);
  const displaySuffix = attachedImages.length ? `\n[Attached ${attachedImages.length} image(s)]` : "";
  appendMessage("user", text + displaySuffix);

  const userMsg = { role: "user", content: text };
  if (attachedImages.length > 0) userMsg.images = attachedImages;
  state.messages.push(userMsg);
  state.attachedImages = [];
  renderAttachmentsBar();
  saveCurrentChat();

  const assistantDiv = appendMessage("assistant", "");
  const thinkBox = document.createElement("details");
  thinkBox.className = "think-box";
  thinkBox.style.display = "none";
  thinkBox.open = true;
  thinkBox.innerHTML = `<summary>💭 Model Thinking</summary><div class="think-body"></div>`;

  const toolsContainer = document.createElement("div");
  const contentDiv = document.createElement("div");
  contentDiv.innerHTML = `<span class="hint">⏳ Loading model &amp; generating...</span>`;
  const metricsDiv = document.createElement("div");
  metricsDiv.className = "metrics-line";
  metricsDiv.style.display = "none";

  assistantDiv.appendChild(thinkBox);
  assistantDiv.appendChild(toolsContainer);
  assistantDiv.appendChild(contentDiv);
  assistantDiv.appendChild(metricsDiv);

  let rawContent = "";
  let rawThink = "";

  try {
    const resp = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: state.abortController.signal,
      body: JSON.stringify({
        backend: els.backendSelect.value,
        model: els.modelSelect.value,
        messages: state.messages,
        enabled_skills: getEnabledSkills(),
        context_room: getFullContextRoom(),
        think: els.thinkToggle ? els.thinkToggle.checked : true,
        attached_docs: state.attachedDocs.map((d) => ({ filename: d.filename, text: d.text })),
      }),
    });

    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n\n");
      buffer = lines.pop() || "";

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const ev = JSON.parse(line.slice(6));

        if (ev.type === "thinking") {
          thinkBox.style.display = "block";
          rawThink += ev.content;
          thinkBox.querySelector(".think-body").textContent = rawThink;
        } else if (ev.type === "tool_call") {
          const box = document.createElement("details");
          box.className = "tool-box";
          box.open = true;
          box.dataset.callId = ev.id;
          box.innerHTML = `<summary>⚡ Skill Call: ${escapeHtml(ev.name)}</summary><pre><code>Args: ${escapeHtml(JSON.stringify(ev.arguments, null, 2))}</code></pre><div class="tool-out">Running...</div>`;
          toolsContainer.appendChild(box);
        } else if (ev.type === "tool_result") {
          const box = toolsContainer.querySelector(`[data-call-id="${ev.id}"]`);
          if (box) {
            box.querySelector(".tool-out").innerHTML = `<pre><code>${escapeHtml(ev.result)}</code></pre>`;
          }
        } else if (ev.type === "token") {
          rawContent += ev.content;
          contentDiv.innerHTML = formatSimpleMarkdown(rawContent);
        } else if (ev.type === "metrics") {
          metricsDiv.style.display = "block";
          metricsDiv.textContent = `⚡ ${ev.tok_s} tok/s · TTFT ${ev.ttft_ms} ms · ${ev.tokens} tokens in ${ev.elapsed_s}s (${ev.backend})`;
        } else if (ev.type === "error") {
          contentDiv.innerHTML += `<div style="color: var(--bad); margin-top: 8px;">Error: ${escapeHtml(ev.error)}</div>`;
        } else if (ev.type === "done" && !rawContent) {
          contentDiv.innerHTML = "";
        }
        els.chatMessages.scrollTop = els.chatMessages.scrollHeight;
      }
    }

    if (rawContent) {
      state.messages.push({ role: "assistant", content: rawContent });
      saveCurrentChat();
      const exportBar = document.createElement("div");
      exportBar.className = "msg-export-bar";
      const btnDocx = document.createElement("button");
      btnDocx.className = "btn-export-sm";
      btnDocx.textContent = "↓ .DOCX";
      btnDocx.addEventListener("click", () => downloadExport("SAIL_AI_Response", rawContent, "docx"));
      const btnMd = document.createElement("button");
      btnMd.className = "btn-export-sm";
      btnMd.textContent = "↓ .MD";
      btnMd.addEventListener("click", () => downloadExport("SAIL_AI_Response", rawContent, "md"));
      exportBar.appendChild(btnDocx);
      exportBar.appendChild(btnMd);
      assistantDiv.appendChild(exportBar);
    }
  } catch (err) {
    if (err.name === "AbortError") {
      if (!rawContent) {
        contentDiv.innerHTML = `<span class="hint">[Generation stopped by user]</span>`;
      } else {
        state.messages.push({ role: "assistant", content: rawContent });
        saveCurrentChat();
      }
      metricsDiv.style.display = "block";
      metricsDiv.textContent = "■ Stopped by user";
    } else {
      contentDiv.textContent = `Request failed: ${err.message}`;
    }
  } finally {
    state.isStreaming = false;
    state.abortController = null;
    els.stopBtn.style.display = "none";
    els.sendBtn.style.display = "inline-block";
    els.sendBtn.disabled = false;
    els.chatInput.focus();
  }
}

els.stopBtn.addEventListener("click", () => {
  if (state.abortController) {
    state.abortController.abort();
  }
});

function handleSend() {
  const txt = els.chatInput.value;
  if (!txt.trim() || state.isStreaming) return;
  els.chatInput.value = "";
  sendMessage(txt);
}

els.chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  handleSend();
});

els.chatInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    handleSend();
  }
});

// Benchmark runner
els.runBenchmarkBtn.addEventListener("click", async () => {
  els.runBenchmarkBtn.disabled = true;
  els.benchmarkStatus.textContent = `Running 3-prompt benchmark on ${els.backendSelect.value} / ${els.modelSelect.value}...`;
  els.benchmarkResults.innerHTML = "";

  try {
    const res = await fetch("/api/benchmark", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        backend: els.backendSelect.value,
        model: els.modelSelect.value,
      }),
    });
    const data = await res.json();
    els.benchmarkStatus.textContent = `Completed on ${data.model} (${data.backend}) · VRAM: ${data.vram_before_mb ?? "?"} MB → ${data.vram_after_mb ?? "?"} MB`;

    data.results.forEach((r) => {
      const card = document.createElement("div");
      card.className = "bench-card";
      card.innerHTML = `
        <h4>${escapeHtml(r.title)}</h4>
        ${r.error ? `<div style="color: var(--bad)">${escapeHtml(r.error)}</div>` : ""}
        <div class="hint"><strong>Speed:</strong> ${r.tok_s ?? "--"} tok/s</div>
        <div class="hint"><strong>TTFT:</strong> ${r.ttft_ms ?? "--"} ms · <strong>Time:</strong> ${r.elapsed_s ?? "--"} s</div>
        <div class="hint"><strong>Skills Used:</strong> ${r.tool_calls && r.tool_calls.length ? r.tool_calls.join(", ") : "None"}</div>
        <pre><code>${escapeHtml(r.preview || "")}</code></pre>
      `;
      els.benchmarkResults.appendChild(card);
    });
  } catch (err) {
    els.benchmarkStatus.textContent = `Benchmark failed: ${err.message}`;
  } finally {
    els.runBenchmarkBtn.disabled = false;
  }
});

// Poll GPU & RAM every 3 seconds
setInterval(async () => {
  try {
    const res = await fetch("/api/hardware");
    updateHardwareUI(await res.json());
  } catch (_) {}
}, 3000);

// Document Export Helper
async function downloadExport(title, content, fmt) {
  if (!content || !content.trim()) return;
  const res = await fetch("/api/export", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, content, fmt }),
  });
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${(title || "sail_notes").replace(/[^a-zA-Z0-9_-]+/g, "_")}.${fmt}`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

// Local Whisper Mic Recorder
let activeRecorder = null;
let activeStream = null;
let recordedChunks = [];

async function toggleMicRecording(btn, idleLabel, onTranscript) {
  if (activeRecorder && activeRecorder.state === "recording") {
    activeRecorder.stop();
    btn.classList.remove("recording-active");
    btn.textContent = "⏳ TRANSCRIBING...";
    btn.disabled = true;
    return;
  }

  try {
    activeStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    recordedChunks = [];
    activeRecorder = new MediaRecorder(activeStream);
    activeRecorder.ondataavailable = (e) => {
      if (e.data.size > 0) recordedChunks.push(e.data);
    };
    activeRecorder.onstop = async () => {
      activeStream.getTracks().forEach((t) => t.stop());
      const blob = new Blob(recordedChunks, { type: activeRecorder.mimeType || "audio/webm" });
      if (blob.size < 100) {
        els.whisperStatus.textContent = "No audio captured (0 bytes). Check your browser microphone permission/input device.";
      } else {
        await transcribeBlob(blob, "mic_recording.webm", onTranscript);
      }
      btn.textContent = idleLabel;
      btn.disabled = false;
    };
    activeRecorder.start(250);
    btn.classList.add("recording-active");
    btn.textContent = "■ STOP REC";
  } catch (err) {
    els.whisperStatus.textContent = `Mic error: ${err.message}`;
    btn.textContent = idleLabel;
  }
}

async function transcribeBlob(blob, filename, onTranscript) {
  const msg = `Transcribing ${Math.round(blob.size / 1024)} KB offline with faster-whisper...`;
  els.whisperStatus.textContent = msg;
  const form = new FormData();
  form.append("file", blob, filename);
  form.append("model_size", els.whisperModelSelect.value);
  form.append("device", els.whisperDeviceSelect.value);

  try {
    const res = await fetch("/api/transcribe", { method: "POST", body: form });
    if (!res.ok) {
      const errMsg = `Server error HTTP ${res.status} — restart python app.py`;
      els.whisperStatus.textContent = errMsg;
      els.chatInput.placeholder = errMsg;
      return;
    }
    const data = await res.json();
    if (!data.ok) {
      els.whisperStatus.textContent = `Transcription error: ${data.error}`;
      els.chatInput.placeholder = `Transcription error: ${data.error}`;
      return;
    }
    if (!data.text || !data.text.trim()) {
      const emptyMsg = `Transcribed ${data.duration_s}s audio, but no speech was detected (check mic input level).`;
      els.whisperStatus.textContent = emptyMsg;
      els.chatInput.placeholder = emptyMsg;
      return;
    }
    els.whisperStatus.textContent = `Done: ${data.duration_s}s audio transcribed in ${data.elapsed_s}s (${data.model})`;
    onTranscript(data.text);
  } catch (err) {
    els.whisperStatus.textContent = `Upload failed: ${err.message}`;
  }
}

els.chatMicBtn.addEventListener("click", () => {
  toggleMicRecording(els.chatMicBtn, "🎙 MIC", (text) => {
    if (text) {
      els.chatInput.value = (els.chatInput.value ? els.chatInput.value + " " : "") + text;
      els.chatInput.focus();
    }
  });
});

els.whisperMicBtn.addEventListener("click", () => {
  toggleMicRecording(els.whisperMicBtn, "🎙 RECORD MIC", (text) => {
    if (text) {
      els.whisperTranscript.value = (els.whisperTranscript.value ? els.whisperTranscript.value + "\n" : "") + text;
    }
  });
});

els.whisperFileInput.addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  await transcribeBlob(file, file.name, (text) => {
    els.whisperTranscript.value = text;
  });
  e.target.value = "";
});

function cleanPlainNotes(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, "$1")
    .replace(/__(.*?)__/g, "$1")
    .replace(/^#{1,6}\s+/gm, "")
    .replace(/^\s*[\*\-]\s+/gm, "• ")
    .replace(/\*\*/g, "");
}

let whisperAbort = null;

els.whisperStopBtn.addEventListener("click", () => {
  if (whisperAbort) whisperAbort.abort();
});

els.whisperSummarizeBtn.addEventListener("click", async () => {
  const transcript = els.whisperTranscript.value.trim();
  if (!transcript) {
    els.whisperStatus.textContent = "Record or upload audio first so there is a transcript to summarize.";
    return;
  }

  const instruction = (els.whisperPromptInput.value || "").trim() ||
    "Summarize into structured notes with bullet points on main key topics and action items.";

  whisperAbort = new AbortController();
  els.whisperSummarizeBtn.style.display = "none";
  els.whisperStopBtn.style.display = "inline-block";
  els.whisperNotes.value = "⏳ Sending transcript to local LLM...";
  els.whisperStatus.textContent = `Summarizing with ${els.modelSelect.value} (${els.backendSelect.value})...`;

  let out = "";
  let thinkChars = 0;

  try {
    const resp = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: whisperAbort.signal,
      body: JSON.stringify({
        backend: els.backendSelect.value,
        model: els.modelSelect.value,
        messages: [
          {
            role: "user",
            content: `${instruction}\nFormat as clean plain text without markdown asterisks (**) or hashtags (#).\n\nTranscript:\n${transcript}`,
          },
        ],
        enabled_skills: [],
      }),
    });
    if (!resp.ok) {
      els.whisperNotes.value = `Server error HTTP ${resp.status}`;
      return;
    }
    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n\n");
      buffer = lines.pop() || "";
      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const ev = JSON.parse(line.slice(6));
        if (ev.type === "thinking") {
          thinkChars += ev.content.length;
          if (!out) {
            els.whisperNotes.value = `💭 Model is thinking (${thinkChars} chars)...`;
          }
        } else if (ev.type === "token") {
          out += ev.content;
          els.whisperNotes.value = cleanPlainNotes(out);
        } else if (ev.type === "metrics") {
          els.whisperStatus.textContent = `Notes generated: ${ev.tok_s} tok/s · ${ev.tokens} tokens in ${ev.elapsed_s}s`;
        } else if (ev.type === "error") {
          els.whisperNotes.value = `Error: ${ev.error}`;
        }
      }
    }
  } catch (err) {
    if (err.name === "AbortError") {
      els.whisperStatus.textContent = "Note generation stopped by user.";
      if (!out) els.whisperNotes.value = "";
    } else {
      els.whisperNotes.value = `Request failed: ${err.message}`;
    }
  } finally {
    whisperAbort = null;
    els.whisperStopBtn.style.display = "none";
    els.whisperSummarizeBtn.style.display = "inline-block";
  }
});

els.whisperClearBtn.addEventListener("click", () => {
  if (whisperAbort) whisperAbort.abort();
  els.whisperTranscript.value = "";
  els.whisperNotes.value = "";
  els.whisperStatus.textContent = "Cleared — ready for a new transcription.";
});

els.exportTransDocxBtn.addEventListener("click", () => {
  const text = els.whisperTranscript.value.trim();
  const title = `${(els.exportTitleInput.value || "SAIL_Transcript").trim()}_Transcript`;
  downloadExport(title, text, "docx");
});
els.exportTransMdBtn.addEventListener("click", () => {
  const text = els.whisperTranscript.value.trim();
  const title = `${(els.exportTitleInput.value || "SAIL_Transcript").trim()}_Transcript`;
  downloadExport(title, text, "md");
});
els.exportTransTxtBtn.addEventListener("click", () => {
  const text = els.whisperTranscript.value.trim();
  const title = `${(els.exportTitleInput.value || "SAIL_Transcript").trim()}_Transcript`;
  downloadExport(title, text, "txt");
});

els.exportDocxBtn.addEventListener("click", () => {
  const text = els.whisperNotes.value.trim() || els.whisperTranscript.value.trim();
  downloadExport(els.exportTitleInput.value, text, "docx");
});
els.exportMdBtn.addEventListener("click", () => {
  const text = els.whisperNotes.value.trim() || els.whisperTranscript.value.trim();
  downloadExport(els.exportTitleInput.value, text, "md");
});
els.exportTxtBtn.addEventListener("click", () => {
  const text = els.whisperNotes.value.trim() || els.whisperTranscript.value.trim();
  downloadExport(els.exportTitleInput.value, text, "txt");
});
els.sendNotesToContextBtn.addEventListener("click", () => {
  const text = els.whisperNotes.value.trim() || els.whisperTranscript.value.trim();
  if (!text) return;
  const title = (els.exportTitleInput.value || "Whisper Notes").trim();
  addContextSpace(title, text);
  els.whisperStatus.textContent = `Added "${title}" to Context Room!`;
});

// 05 IMAGE STUDIO
let imagePresetsCache = [];

function getImageModelFit(preset) {
  const gpu = (state.hardware && state.hardware.gpu) || {};
  const vramGb = gpu.available ? gpu.vram_total_mb / 1024 : 0;
  const need = preset.vram_estimate_gb || 6.0;

  if (vramGb >= need + 1.0) {
    return { label: "✓ RECOMMENDED", cls: "fit-ok", note: `Fits comfortably in ${vramGb.toFixed(1)} GB VRAM.` };
  }
  if (vramGb >= need - 0.8 && vramGb > 0) {
    return { label: "⚠ BORDERLINE (TIGHT VRAM)", cls: "fit-warn", note: `Tight on ${vramGb.toFixed(1)} GB VRAM; unload Ollama first.` };
  }
  return {
    label: `✕ NEEDS ${need}+ GB VRAM`,
    cls: "fit-no",
    note: `Requires ~${need}+ GB VRAM (your detected GPU has ${vramGb ? vramGb.toFixed(1) + " GB" : "no dedicated VRAM"}).`,
  };
}

function showImageInStage(url, filename) {
  els.imgPreviewStage.innerHTML = `<img src="${url}" alt="${escapeHtml(filename || "Generated image")}" />`;
  els.imgDownloadLink.href = url;
  els.imgDownloadLink.download = filename || "sail_image.png";
  els.imgDownloadLink.style.display = "inline-block";
}

function renderImageGallery(gallery) {
  if (!els.imgGalleryStrip) return;
  els.imgGalleryStrip.innerHTML = "";
  if (!gallery || gallery.length === 0) {
    els.imgGalleryStrip.innerHTML = `<span class="hint mono">No generated images yet.</span>`;
    return;
  }
  gallery.forEach((g) => {
    const img = document.createElement("img");
    img.src = g.url;
    img.title = `${g.filename} (${g.size_kb} KB)`;
    img.addEventListener("click", () => showImageInStage(g.url, g.filename));
    els.imgGalleryStrip.appendChild(img);
  });
}

function renderImagePresets(presets) {
  if (!els.imgPresetsGrid || !els.imgModelSelect) return;
  const prevSel = els.imgModelSelect.value;
  els.imgModelSelect.innerHTML = "";
  els.imgPresetsGrid.innerHTML = "";

  presets.forEach((p, idx) => {
    const fit = getImageModelFit(p);
    const dlTag = p.downloaded ? "downloaded" : "not downloaded";
    const opt = document.createElement("option");
    opt.value = p.id;
    opt.textContent = `${p.name}${idx === 0 ? " (Default)" : ""} — ${dlTag} · ${fit.label}`;
    els.imgModelSelect.appendChild(opt);

    const card = document.createElement("div");
    card.className = "preset-card";
    const licenseHtml = p.license_note
      ? `<div class="hint" style="color: var(--warn); font-size: 11px;">⚠ ${escapeHtml(p.license_note)}</div>`
      : "";
    card.innerHTML = `
      <div class="section-row">
        <h4>${escapeHtml(p.name)}${idx === 0 ? ' <span class="skill-badge">DEFAULT</span>' : ""}</h4>
        <span class="fit-badge ${fit.cls}" title="${fit.note}">${fit.label}</span>
      </div>
      <div class="hint mono">${escapeHtml(p.tier)} · ${p.downloaded ? "✓ DOWNLOADED" : "NOT DOWNLOADED"} · ${escapeHtml(p.size_estimate)}</div>
      <p class="hint">${escapeHtml(p.strengths)}</p>
      <div class="hint" style="font-size: 11.5px;"><strong>Setup:</strong> ${escapeHtml(p.setup_note)}</div>
      ${licenseHtml}
      <div class="section-row" style="margin-top: 4px;">
        <a href="${p.hf_url}" target="_blank" rel="noopener noreferrer" class="hint mono">Hugging Face ↗</a>
        <div style="display:flex; gap:6px;">
          <button class="btn-mini dl-img-model-btn">${p.downloaded ? "↻ RE-DOWNLOAD" : "↓ DOWNLOAD"}</button>
          <button class="btn-mini select-img-model-btn">SELECT</button>
        </div>
      </div>
      <div class="hint mono img-card-dl-status"></div>
    `;
    const dlBtn = card.querySelector(".dl-img-model-btn");
    const dlStatus = card.querySelector(".img-card-dl-status");
    dlBtn.addEventListener("click", () => downloadImagePreset(p.id, dlBtn, dlStatus));
    card.querySelector(".select-img-model-btn").addEventListener("click", () => {
      els.imgModelSelect.value = p.id;
      applySelectedImagePreset();
      els.imgPromptInput.focus();
    });
    els.imgPresetsGrid.appendChild(card);
  });

  if (prevSel && presets.some((p) => p.id === prevSel)) {
    els.imgModelSelect.value = prevSel;
  } else if (presets.length > 0) {
    els.imgModelSelect.value = presets[0].id;
  }
  applySelectedImagePreset();
}

function updateImageDownloadBanner() {
  if (!els.imgModelDownloadBanner) return;
  const p = imagePresetsCache.find((x) => x.id === els.imgModelSelect.value);
  if (!p || p.downloaded) {
    els.imgModelDownloadBanner.style.display = "none";
    return;
  }
  const fit = getImageModelFit(p);
  els.imgBannerTitle.textContent = `${p.name} is not downloaded yet`;
  els.imgBannerMeta.textContent = `${p.size_estimate} · ${fit.label}`;
  els.imgBannerStatus.textContent = p.id === "ideogram-4.6-dev-comfy"
    ? "Downloads int8 weights to ./playground/comfy_models/"
    : "Downloads to local Hugging Face cache";
  els.imgBannerDownloadBtn.disabled = false;
  els.imgModelDownloadBanner.style.display = "flex";
}

function applySelectedImagePreset() {
  const p = imagePresetsCache.find((x) => x.id === els.imgModelSelect.value);
  if (!p) return;
  els.imgStepsInput.value = p.default_steps;
  els.imgCfgInput.value = p.default_cfg;
  if (p.backend === "comfyui") {
    els.imgBackendSelect.value = "comfyui";
  } else if (p.backend === "both") {
    els.imgBackendSelect.value = "diffusers";
  }
  updateImageDownloadBanner();
}

async function downloadImagePreset(modelId, btn, statusEl) {
  btn.disabled = true;
  statusEl.textContent = "Downloading from Hugging Face (this may take a few minutes)...";
  try {
    const res = await fetch("/api/image/download", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model_id: modelId }),
    });
    const data = await res.json();
    if (!data.ok) {
      statusEl.textContent = `Download error: ${data.error}`;
      return;
    }
    statusEl.textContent = "✓ Downloaded and ready!";
    await loadImageStudio();
  } catch (err) {
    statusEl.textContent = `Download failed: ${err.message}`;
  } finally {
    btn.disabled = false;
  }
}

async function loadImageStudio() {
  if (!els.imgBackendStatus) return;
  try {
    const res = await fetch("/api/image/status");
    const data = await res.json();
    imagePresetsCache = data.presets || [];
    const comfyUp = data.comfyui && data.comfyui.running;
    const diffUp = data.diffusers_available;
    els.imgBackendStatus.textContent = `ComfyUI: ${comfyUp ? "● Online" : "○ Offline (8188)"} · Diffusers: ${diffUp ? "● Ready" : "○ Not installed"}`;
    if (els.imgEngineBanner) {
      els.imgEngineBanner.style.display = diffUp ? "none" : "flex";
    }
    renderImagePresets(imagePresetsCache);
    renderImageGallery(data.gallery || []);
  } catch (err) {
    els.imgBackendStatus.textContent = `Image status error: ${err.message}`;
  }
}

if (els.imgInstallEngineBtn) {
  els.imgInstallEngineBtn.addEventListener("click", async () => {
    els.imgInstallEngineBtn.disabled = true;
    els.imgEngineInstallStatus.textContent = "Starting pip install (PyTorch + Diffusers)...";
    try {
      const resp = await fetch("/api/image/install-engine", { method: "POST" });
      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buf = "";
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += decoder.decode(value, { stream: true });
        const lines = buf.split("\n\n");
        buf = lines.pop() || "";
        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const ev = JSON.parse(line.slice(6));
          if (ev.error) {
            els.imgEngineInstallStatus.textContent = `Error: ${ev.error}`;
            return;
          }
          if (ev.status) {
            els.imgEngineInstallStatus.textContent = ev.status;
          }
        }
      }
      await loadImageStudio();
    } catch (err) {
      els.imgEngineInstallStatus.textContent = `Install failed: ${err.message}`;
    } finally {
      els.imgInstallEngineBtn.disabled = false;
    }
  });
}

if (els.imgBannerDownloadBtn) {
  els.imgBannerDownloadBtn.addEventListener("click", () => {
    const modelId = els.imgModelSelect.value;
    if (modelId) {
      downloadImagePreset(modelId, els.imgBannerDownloadBtn, els.imgBannerStatus);
    }
  });
}

if (els.imgModelSelect) {
  els.imgModelSelect.addEventListener("change", applySelectedImagePreset);
}
if (els.imgRefreshBtn) {
  els.imgRefreshBtn.addEventListener("click", loadImageStudio);
}

if (els.imgEnhancePromptBtn) {
  els.imgEnhancePromptBtn.addEventListener("click", async () => {
    const seedPrompt = els.imgPromptInput.value.trim();
    if (!seedPrompt) {
      els.imgGenStatus.textContent = "Type a short idea first, then click ✨ ENHANCE PROMPT.";
      return;
    }
    els.imgEnhancePromptBtn.disabled = true;
    els.imgGenStatus.textContent = `Enhancing prompt with ${els.modelSelect.value}...`;
    try {
      const resp = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          backend: els.backendSelect.value,
          model: els.modelSelect.value,
          think: false,
          enabled_skills: [],
          messages: [
            {
              role: "user",
              content: `Rewrite this short idea into a single vivid, detailed image-generation prompt (lighting, composition, style, crisp details). Return ONLY the prompt text, no quotes or extra commentary:\n\n${seedPrompt}`,
            },
          ],
        }),
      });
      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buf = "";
      let out = "";
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += decoder.decode(value, { stream: true });
        const lines = buf.split("\n\n");
        buf = lines.pop() || "";
        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const ev = JSON.parse(line.slice(6));
          if (ev.type === "token") {
            out += ev.content;
            els.imgPromptInput.value = out.trim();
          }
        }
      }
      els.imgGenStatus.textContent = "Prompt enhanced!";
    } catch (err) {
      els.imgGenStatus.textContent = `Enhance failed: ${err.message}`;
    } finally {
      els.imgEnhancePromptBtn.disabled = false;
    }
  });
}

if (els.imgGenerateBtn) {
  els.imgGenerateBtn.addEventListener("click", async () => {
    const prompt = els.imgPromptInput.value.trim();
    if (!prompt) {
      els.imgGenStatus.textContent = "Enter an image prompt first.";
      return;
    }
    const [w, h] = (els.imgSizeSelect.value || "1024x1024").split("x").map(Number);
    els.imgGenerateBtn.disabled = true;
    els.imgGenStatus.textContent = "Generating image locally...";
    try {
      const res = await fetch("/api/image/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model_id: els.imgModelSelect.value,
          backend: els.imgBackendSelect.value,
          prompt,
          negative_prompt: els.imgNegativeInput.value.trim(),
          width: w,
          height: h,
          steps: Number(els.imgStepsInput.value) || 28,
          cfg: Number(els.imgCfgInput.value) || 3.5,
          seed: Number(els.imgSeedInput.value),
          unload_ollama: els.imgUnloadOllamaCheck.checked,
          active_ollama_model: els.modelSelect.value || null,
        }),
      });
      const data = await res.json();
      if (!data.ok) {
        els.imgGenStatus.textContent = data.error || "Image generation failed.";
        return;
      }
      showImageInStage(data.url, data.filename);
      els.imgGenStatus.textContent = `Done in ${data.elapsed_s}s · Seed ${data.seed} (${data.backend})`;
      loadImageStudio();
    } catch (err) {
      els.imgGenStatus.textContent = `Generation error: ${err.message}`;
    } finally {
      els.imgGenerateBtn.disabled = false;
    }
  });
}

initContextAndHistory();
loadStatus().then(() => loadImageStudio());
