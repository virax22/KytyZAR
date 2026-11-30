const LANGS = ["en", "tr", "ru"];

const I18N = {
  en: {
    tab_pack: "Pack",
    tab_extract: "Extract",
    tab_inspect: "Inspect",
    tab_log: "Log",
    pack_source_title: "Game Folder",
    add_to_queue: "Add to queue",
    browse: "Browse",
    save_as: "Save as",
    queue_title: "Batch Queue",
    clear: "Clear",
    options: "Options",
    opt_auto_name: "Auto-name with Title ID",
    opt_verify_after: "Verify SHA-256 after packing",
    opt_overwrite: "Overwrite existing .zar file",
    opt_open_done: "Open output folder when done",
    opt_delete_src: "Delete source folder after verified pack",
    opt_priority: "CPU Priority",
    prio_below: "Below Normal",
    prio_normal: "Normal",
    prio_high: "High",
    start_pack: "Pack to .zar",
    cancel: "Cancel",
    extract_source_title: "ZArchive File (.zar)",
    ext_verify_before: "Verify SHA-256 before extracting",
    ext_subfolder: "Create subfolder named after archive",
    start_extract: "Extract Archive",
    inspect_title: "Inspect Folder or .zar Archive",
    inspect_folder: "Inspect Game Folder",
    inspect_zar: "Inspect .zar File",
    verify_sha: "Run Full SHA-256 Check",
    log_title: "Activity Log",
    copy: "Copy",
    ph_pack_src: "Select or drop a decrypted PS4/PS5 game folder...",
    ph_pack_dst: "Output .zar path...",
    ph_ext_src: "Select or drop a .zar archive...",
    ph_ext_dst: "Select output directory...",
    drop_hint: "Drop a game folder or .zar file",
    drop_unsupported: "Only game folders and .zar files are supported",
    idle: "Idle",
    preparing: "Preparing...",
    packing: "Packing...",
    verifying: "Verifying SHA-256...",
    extracting: "Extracting...",
    done: "Done",
    done_with_errors: "Completed with errors",
    cancelled: "Cancelled",
    error: "Error",
  },
  tr: {
    tab_pack: "Sıkıştır",
    tab_extract: "Çıkar",
    tab_inspect: "İncele",
    tab_log: "Kayıt",
    pack_source_title: "Oyun Klasörü",
    add_to_queue: "Kuyruğa ekle",
    browse: "Seç",
    save_as: "Farklı kaydet",
    queue_title: "Toplu Kuyruk",
    clear: "Temizle",
    options: "Seçenekler",
    opt_auto_name: "Title ID ile otomatik adlandır",
    opt_verify_after: "Sıkıştırma sonrası SHA-256 doğrula",
    opt_overwrite: "Mevcut .zar dosyasının üzerine yaz",
    opt_open_done: "Bitince çıktı klasörünü aç",
    opt_delete_src: "Doğrulama sonrası kaynak klasörü sil",
    opt_priority: "CPU Önceliği",
    prio_below: "Normalin Altında",
    prio_normal: "Normal",
    prio_high: "Yüksek",
    start_pack: ".zar Olarak Paketle",
    cancel: "İptal",
    extract_source_title: "ZArchive Dosyası (.zar)",
    ext_verify_before: "Çıkarmadan önce SHA-256 doğrula",
    ext_subfolder: "Arşiv adıyla alt klasör oluştur",
    start_extract: "Arşivi Çıkar",
    inspect_title: "Klasör veya .zar Arşivi İncele",
    inspect_folder: "Oyun Klasörü İncele",
    inspect_zar: ".zar Dosyası İncele",
    verify_sha: "Tam SHA-256 Kontrolü Yap",
    log_title: "İşlem Kaydı",
    copy: "Kopyala",
    ph_pack_src: "Şifresiz PS4/PS5 oyun klasörü seçin veya sürükleyin...",
    ph_pack_dst: "Çıktı .zar yolu...",
    ph_ext_src: ".zar arşivi seçin veya sürükleyin...",
    ph_ext_dst: "Çıktı klasörünü seçin...",
    drop_hint: "Oyun klasörü veya .zar dosyası bırakın",
    drop_unsupported: "Sadece oyun klasörleri ve .zar dosyaları desteklenir",
    idle: "Hazır",
    preparing: "Hazırlanıyor...",
    packing: "Sıkıştırılıyor...",
    verifying: "SHA-256 doğrulanıyor...",
    extracting: "Çıkarılıyor...",
    done: "Tamamlandı",
    done_with_errors: "Hatalarla tamamlandı",
    cancelled: "İptal edildi",
    error: "Hata",
  },
  ru: {
    tab_pack: "Упаковать",
    tab_extract: "Извлечь",
    tab_inspect: "Проверка",
    tab_log: "Журнал",
    pack_source_title: "Папка с игрой",
    add_to_queue: "В очередь",
    browse: "Обзор",
    save_as: "Сохранить как",
    queue_title: "Очередь",
    clear: "Очистить",
    options: "Параметры",
    opt_auto_name: "Автоимя с Title ID",
    opt_verify_after: "Проверить SHA-256 после упаковки",
    opt_overwrite: "Перезаписать существующий .zar",
    opt_open_done: "Открыть папку по завершении",
    opt_delete_src: "Удалить исходную папку после проверки",
    opt_priority: "Приоритет ЦП",
    prio_below: "Ниже обычного",
    prio_normal: "Обычный",
    prio_high: "Высокий",
    start_pack: "Упаковать в .zar",
    cancel: "Отмена",
    extract_source_title: "Файл ZArchive (.zar)",
    ext_verify_before: "Проверить SHA-256 перед извлечением",
    ext_subfolder: "Создать подпапку с именем архива",
    start_extract: "Извлечь архив",
    inspect_title: "Проверка папки или архива .zar",
    inspect_folder: "Проверить папку игры",
    inspect_zar: "Проверить файл .zar",
    verify_sha: "Полная проверка SHA-256",
    log_title: "Журнал событий",
    copy: "Копировать",
    ph_pack_src: "Выберите или перетащите папку с игрой PS4/PS5...",
    ph_pack_dst: "Путь к файлу .zar...",
    ph_ext_src: "Выберите или перетащите архив .zar...",
    ph_ext_dst: "Выберите папку назначения...",
    drop_hint: "Перетащите папку игры или файл .zar",
    drop_unsupported: "Поддерживаются только папки игр и файлы .zar",
    idle: "Готово",
    preparing: "Подготовка...",
    packing: "Упаковка...",
    verifying: "Проверка SHA-256...",
    extracting: "Извлечение...",
    done: "Завершено",
    done_with_errors: "Завершено с ошибками",
    cancelled: "Отменено",
    error: "Ошибка",
  },
};

let savedLang = localStorage.getItem("kytyzar_lang") || "en";
let lang = LANGS.includes(savedLang) ? savedLang : "en";
let lastPackInspect = null;
let lastInspectZar = "";
let queue = [];
let pollTimer = null;
let dragDepth = 0;

const $ = (id) => document.getElementById(id);

function t(key) {
  return (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
}

function fmtBytes(bytes) {
  if (!bytes || bytes < 0) return "0 B";
  const units = ["B", "KB", "MB", "GB", "TB"];
  let v = bytes;
  let i = 0;
  while (v >= 1024 && i < units.length - 1) {
    v /= 1024;
    i++;
  }
  return `${v.toFixed(i === 0 ? 0 : 2)} ${units[i]}`;
}

function fmtTime(sec) {
  if (sec < 0 || !Number.isFinite(sec)) return "--:--";
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

function applyLang() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  $("lang-toggle").textContent = lang.toUpperCase();
}

function api() {
  return window.pywebview && window.pywebview.api;
}

function switchTab(tabName) {
  document.querySelectorAll(".tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tabName);
  });
  document.querySelectorAll(".panel").forEach((p) => {
    p.classList.toggle("active", p.id === `panel-${tabName}`);
  });
}

function escapeHtml(s) {
  return String(s || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function renderPackPreview(info) {
  const box = $("pack-preview");
  if (!info || !info.ok) {
    box.classList.add("hidden");
    return;
  }
  box.classList.remove("hidden");
  $("pack-title").textContent = info.title || info.folder_name;
  $("pack-title-id").textContent = info.title_id || info.param_type;

  const eb = $("pack-eboot-badge");
  eb.className = "badge";
  if (info.eboot.status === "decrypted") {
    eb.textContent = `eboot: ${info.eboot.kind} OK`;
    eb.classList.add("ok");
  } else if (info.eboot.status === "encrypted") {
    eb.textContent = `eboot: ${info.eboot.kind} (Encrypted)`;
    eb.classList.add("err");
  } else {
    eb.textContent = "eboot: missing";
    eb.classList.add("warn");
  }

  $("pack-stats").textContent = `${fmtBytes(info.total_bytes)}  |  ${info.file_count} files`;

  const img = $("pack-icon");
  if (info.icon) {
    img.src = info.icon;
    img.classList.remove("hidden");
  } else {
    img.classList.add("hidden");
  }
}

function renderQueue() {
  const card = $("queue-card");
  const list = $("queue-list");
  $("queue-count").textContent = String(queue.length);
  if (!queue.length) {
    card.classList.add("hidden");
    list.innerHTML = "";
    return;
  }
  card.classList.remove("hidden");
  list.innerHTML = "";
  queue.forEach((item, idx) => {
    const row = document.createElement("div");
    row.className = "queue-item";
    const info = document.createElement("div");
    info.className = "queue-item-info mono";
    info.textContent = `${item.name} -> ${item.target}`;
    const btn = document.createElement("button");
    btn.className = "btn btn-ghost btn-sm";
    btn.textContent = "x";
    btn.onclick = () => {
      queue.splice(idx, 1);
      renderQueue();
    };
    row.append(info, btn);
    list.appendChild(row);
  });
}

function renderInspectResult(html) {
  const box = $("inspect-result");
  box.innerHTML = html;
  box.classList.remove("hidden");
}

async function loadPackFolder(folder) {
  if (!folder) return;
  $("pack-src").value = folder;
  const info = await api().inspect_folder(folder);
  lastPackInspect = info.ok ? info : null;
  renderPackPreview(info);
  if (info.ok) {
    $("pack-dst").value = $("opt-auto-name").checked
      ? info.suggested_zar_auto
      : info.suggested_zar_plain;
  }
}

async function loadExtractZar(zar) {
  if (!zar) return;
  $("ext-src").value = zar;
  if (!$("ext-dst").value.trim()) {
    const parent = zar.replace(/[\\/][^\\/]+$/, "");
    if (parent && parent !== zar) $("ext-dst").value = parent;
  }
  const info = await api().inspect_zar(zar);
  const box = $("ext-summary");
  box.classList.remove("hidden");
  if (info.ok) {
    box.innerHTML = `<div class="kv-grid">
      <span class="kv-k">Size</span><span class="kv-v mono">${fmtBytes(info.size)}</span>
      <span class="kv-k">Entries</span><span class="kv-v mono">${info.node_count}</span>
      <span class="kv-k">SHA-256</span><span class="kv-v mono">${escapeHtml(info.sha256)}</span>
    </div>`;
  } else {
    box.innerHTML = `<span class="badge err">Invalid archive: ${escapeHtml(info.error)}</span>`;
  }
}

async function runInspectFolder(folder) {
  if (!folder) return;
  lastInspectZar = "";
  $("btn-verify-zar").classList.add("hidden");
  const info = await api().inspect_folder(folder);
  if (!info.ok) {
    renderInspectResult(`<span class="badge err">${escapeHtml(info.error)}</span>`);
    return;
  }
  const ebCls = info.eboot.status === "decrypted" ? "ok" : info.eboot.status === "encrypted" ? "err" : "warn";
  renderInspectResult(`<div class="kv-grid">
    <span class="kv-k">Title</span><span class="kv-v">${escapeHtml(info.title || info.folder_name)}</span>
    <span class="kv-k">Title ID</span><span class="kv-v mono">${escapeHtml(info.title_id || "-")}</span>
    <span class="kv-k">Version / SDK</span><span class="kv-v mono">${escapeHtml(info.version || "-")} / ${escapeHtml(info.sdk || "-")}</span>
    <span class="kv-k">eboot.bin</span><span class="kv-v"><span class="badge ${ebCls}">${escapeHtml(info.eboot.status)} ${escapeHtml(info.eboot.kind || "")}</span></span>
    <span class="kv-k">Total Size</span><span class="kv-v mono">${fmtBytes(info.total_bytes)} (${info.file_count} files, ${info.dir_count} dirs)</span>
  </div>`);
}

async function runInspectZar(zar) {
  if (!zar) return;
  const info = await api().inspect_zar(zar);
  if (!info.ok) {
    lastInspectZar = "";
    $("btn-verify-zar").classList.add("hidden");
    renderInspectResult(`<span class="badge err">Invalid .zar: ${escapeHtml(info.error)}</span>`);
    return;
  }
  lastInspectZar = zar;
  $("btn-verify-zar").classList.remove("hidden");
  renderInspectResult(`<div class="kv-grid">
    <span class="kv-k">File</span><span class="kv-v mono">${escapeHtml(info.name)}</span>
    <span class="kv-k">Size</span><span class="kv-v mono">${fmtBytes(info.size)}</span>
    <span class="kv-k">Entries</span><span class="kv-v mono">${info.node_count}</span>
    <span class="kv-k">Compressed Data</span><span class="kv-v mono">${fmtBytes(info.sections.compressed_data)}</span>
    <span class="kv-k">Footer SHA-256</span><span class="kv-v mono">${escapeHtml(info.sha256)}</span>
  </div>`);
}

async function handleDroppedPaths(entries) {
  if (!entries || !entries.length) return;
  const activeTab = document.querySelector(".tab.active")?.dataset.tab || "pack";
  const dirs = entries.filter((e) => e.is_dir);
  const zars = entries.filter((e) => e.is_zar);

  if (dirs.length) {
    if (activeTab === "inspect" && dirs.length === 1) {
      await runInspectFolder(dirs[0].path);
      return;
    }
    switchTab("pack");
    if (dirs.length === 1) {
      await loadPackFolder(dirs[0].path);
    } else {
      for (const d of dirs) {
        const info = await api().inspect_folder(d.path);
        const target = info.ok
          ? ($("opt-auto-name").checked ? info.suggested_zar_auto : info.suggested_zar_plain)
          : `${d.path}.zar`;
        queue.push({
          source: d.path,
          target,
          name: (info.ok && (info.title || info.folder_name)) || d.path,
        });
      }
      renderQueue();
      await loadPackFolder(dirs[0].path);
    }
    return;
  }

  if (zars.length) {
    if (activeTab === "inspect") {
      await runInspectZar(zars[0].path);
      return;
    }
    switchTab("extract");
    await loadExtractZar(zars[0].path);
    return;
  }

  $("status-text").textContent = t("drop_unsupported");
}

function updateUIState(st) {
  const running = Boolean(st.running);
  $("btn-start-pack").disabled = running;
  $("btn-start-extract").disabled = running;
  $("btn-verify-zar").disabled = running;
  $("btn-cancel-pack").classList.toggle("hidden", !(running && st.mode === "pack"));
  $("btn-cancel-extract").classList.toggle("hidden", !(running && st.mode === "extract"));

  const fill = $("progress-fill");
  fill.style.width = `${Math.max(0, Math.min(100, st.progress || 0))}%`;
  fill.classList.remove("ok", "err");
  if (!running && st.phase === "done") fill.classList.add("ok");
  if (!running && (st.phase === "error" || st.phase === "done_with_errors")) fill.classList.add("err");

  let label = t(st.phase || "idle");
  if (st.queue_total > 1 && running) {
    label = `[${st.queue_index}/${st.queue_total}] ${label}`;
  }
  if (!running && st.phase === "done" && st.mode === "pack" && st.saved_bytes !== 0) {
    label += ` — ${fmtBytes(Math.abs(st.saved_bytes))} (${st.saved_pct}%)`;
  }
  if (!running && st.phase === "done" && st.mode === "verify" && st.verified) {
    label += " — SHA-256 OK";
  }
  if (!running && st.error) {
    label += `: ${st.error}`;
  }
  $("status-text").textContent = label;

  if (running) {
    const parts = [`${(st.progress || 0).toFixed(1)}%`];
    if (st.speed_bps > 0) parts.push(`${fmtBytes(st.speed_bps)}/s`);
    if (st.eta >= 0) parts.push(`ETA ${fmtTime(st.eta)}`);
    $("status-metrics").textContent = parts.join("  |  ");
  } else {
    $("status-metrics").textContent = st.elapsed > 0 ? `${st.elapsed.toFixed(1)}s` : "";
  }

  if (Array.isArray(st.logs)) {
    const box = $("log-box");
    const next = st.logs.join("\n");
    if (box.textContent !== next) {
      box.textContent = next;
      box.scrollTop = box.scrollHeight;
    }
  }

  if (Array.isArray(st.dropped) && st.dropped.length) {
    handleDroppedPaths(st.dropped);
  }
}

async function pollState() {
  if (!api()) return;
  try {
    const st = await api().get_state();
    updateUIState(st);
  } catch (_) {}
}

function setupDropVisuals() {
  const overlay = $("drop-overlay");
  window.addEventListener("dragenter", (e) => {
    e.preventDefault();
    dragDepth += 1;
    overlay.classList.remove("hidden");
  });
  window.addEventListener("dragover", (e) => {
    e.preventDefault();
  });
  window.addEventListener("dragleave", () => {
    dragDepth = Math.max(0, dragDepth - 1);
    if (dragDepth === 0) overlay.classList.add("hidden");
  });
  window.addEventListener("drop", (e) => {
    e.preventDefault();
    dragDepth = 0;
    overlay.classList.add("hidden");
  });
}

async function init() {
  applyLang();
  setupDropVisuals();

  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  $("lang-toggle").addEventListener("click", () => {
    lang = LANGS[(LANGS.indexOf(lang) + 1) % LANGS.length];
    localStorage.setItem("kytyzar_lang", lang);
    applyLang();
  });

  $("opt-auto-name").addEventListener("change", () => {
    if (!lastPackInspect) return;
    $("pack-dst").value = $("opt-auto-name").checked
      ? lastPackInspect.suggested_zar_auto
      : lastPackInspect.suggested_zar_plain;
  });

  $("opt-delete-src").addEventListener("change", () => {
    if ($("opt-delete-src").checked) {
      $("opt-verify-after").checked = true;
    }
  });

  $("btn-pick-pack-src").addEventListener("click", async () => {
    const folder = await api().pick_folder();
    await loadPackFolder(folder);
  });

  $("btn-pick-pack-dst").addEventListener("click", async () => {
    const out = await api().pick_save_zar($("pack-dst").value);
    if (out) $("pack-dst").value = out;
  });

  $("btn-add-queue").addEventListener("click", () => {
    const src = $("pack-src").value.trim();
    const dst = $("pack-dst").value.trim();
    if (!src || !dst) return;
    queue.push({
      source: src,
      target: dst,
      name: (lastPackInspect && (lastPackInspect.title || lastPackInspect.folder_name)) || src,
    });
    renderQueue();
  });

  $("btn-clear-queue").addEventListener("click", () => {
    queue = [];
    renderQueue();
  });

  $("btn-start-pack").addEventListener("click", async () => {
    const items = queue.length
      ? queue.map((q) => ({ source: q.source, target: q.target }))
      : [{ source: $("pack-src").value.trim(), target: $("pack-dst").value.trim() }];
    if (!items[0].source || !items[0].target) return;
    await api().start_pack_batch(items, {
      verify_after: $("opt-verify-after").checked,
      overwrite: $("opt-overwrite").checked,
      delete_source: $("opt-delete-src").checked,
      open_when_done: $("opt-open-done").checked,
      priority: $("opt-priority").value,
    });
  });

  $("btn-cancel-pack").addEventListener("click", () => api().cancel_job());
  $("btn-cancel-extract").addEventListener("click", () => api().cancel_job());

  $("btn-pick-ext-src").addEventListener("click", async () => {
    const zar = await api().pick_zar_file();
    await loadExtractZar(zar);
  });

  $("btn-pick-ext-dst").addEventListener("click", async () => {
    const dir = await api().pick_folder();
    if (dir) $("ext-dst").value = dir;
  });

  $("btn-start-extract").addEventListener("click", async () => {
    const src = $("ext-src").value.trim();
    const dst = $("ext-dst").value.trim();
    if (!src || !dst) return;
    await api().start_extract(src, dst, {
      verify_before: $("ext-verify-before").checked,
      create_subfolder: $("ext-subfolder").checked,
      open_when_done: $("ext-open-done").checked,
      priority: $("ext-priority").value,
    });
  });

  $("btn-inspect-folder").addEventListener("click", async () => {
    const folder = await api().pick_folder();
    await runInspectFolder(folder);
  });

  $("btn-inspect-zar").addEventListener("click", async () => {
    const zar = await api().pick_zar_file();
    await runInspectZar(zar);
  });

  $("btn-verify-zar").addEventListener("click", async () => {
    if (!lastInspectZar) return;
    await api().start_verify(lastInspectZar);
  });

  $("btn-copy-log").addEventListener("click", () => {
    navigator.clipboard.writeText($("log-box").textContent || "");
  });

  $("btn-clear-log").addEventListener("click", async () => {
    await api().clear_logs();
    $("log-box").textContent = "";
  });

  pollTimer = setInterval(pollState, 300);
}

window.addEventListener("pywebviewready", init);
