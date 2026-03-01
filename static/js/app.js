/**
 * ═══════════════════════════════════════════════════════════
 *  Validador de Billetes Bolivianos — Frontend
 * ═══════════════════════════════════════════════════════════
 */
(function () {
    "use strict";

    // ─── DOM References ─────────────────────────────────────
    const tabManual = document.getElementById("tab-manual");
    const tabImagen = document.getElementById("tab-imagen");
    const panelManual = document.getElementById("panel-manual");
    const panelImagen = document.getElementById("panel-imagen");

    const serialInput = document.getElementById("serial-input");
    const btnManual = document.getElementById("btn-validar-manual");

    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("file-input");
    const preview = document.getElementById("preview");
    const previewImg = document.getElementById("preview-img");
    const previewName = document.getElementById("preview-name");
    const btnRemove = document.getElementById("btn-remove");
    const btnImagen = document.getElementById("btn-validar-imagen");

    const resultDiv = document.getElementById("result");
    const resultCard = document.getElementById("result-card");
    const resultIconW = document.getElementById("result-icon-wrap");
    const resultTitle = document.getElementById("result-title");
    const resultDetail = document.getElementById("result-detail");
    const resultSerial = document.getElementById("result-serial");
    const resultSerialV = document.getElementById("result-serial-value");

    const loadingDiv = document.getElementById("loading");

    let selectedFile = null;

    // ─── Tab Switching ──────────────────────────────────────
    function switchTab(tab) {
        // Reset result
        hideResult();

        if (tab === "manual") {
            tabManual.classList.add("tab--active");
            tabImagen.classList.remove("tab--active");
            panelManual.classList.add("panel--active");
            panelImagen.classList.remove("panel--active");
            serialInput.focus();
        } else {
            tabImagen.classList.add("tab--active");
            tabManual.classList.remove("tab--active");
            panelImagen.classList.add("panel--active");
            panelManual.classList.remove("panel--active");
        }
    }

    tabManual.addEventListener("click", () => switchTab("manual"));
    tabImagen.addEventListener("click", () => switchTab("imagen"));

    // ─── Manual Validation ──────────────────────────────────
    btnManual.addEventListener("click", validateManual);
    serialInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") validateManual();
    });

    async function validateManual() {
        const serial = serialInput.value.trim();
        if (!serial) {
            serialInput.focus();
            return;
        }

        showLoading();
        hideResult();

        try {
            const res = await fetch("/api/validate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ serial }),
            });
            const data = await res.json();
            hideLoading();
            showResult(data);
        } catch (err) {
            hideLoading();
            showResult({
                status: "no_detectado",
                mensaje: "Error de conexión",
                detalle: "No se pudo conectar con el servidor. Intente nuevamente.",
                serie: null,
            });
        }
    }

    // ─── File Handling ──────────────────────────────────────
    // Click on dropzone
    dropzone.addEventListener("click", () => fileInput.click());

    // File selected via dialog
    fileInput.addEventListener("change", (e) => {
        if (e.target.files.length > 0) {
            handleFile(e.target.files[0]);
        }
    });

    // Drag & Drop
    dropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropzone.classList.add("dropzone--dragover");
    });

    dropzone.addEventListener("dragleave", () => {
        dropzone.classList.remove("dropzone--dragover");
    });

    dropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropzone.classList.remove("dropzone--dragover");
        if (e.dataTransfer.files.length > 0) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    function handleFile(file) {
        // Validate extension
        const allowed = ["png", "jpg", "jpeg", "bmp", "tiff", "webp"];
        const ext = file.name.split(".").pop().toLowerCase();
        if (!allowed.includes(ext)) {
            alert("Formato no permitido. Use: PNG, JPG, BMP, TIFF o WEBP.");
            return;
        }

        // Validate size (5 MB)
        if (file.size > 5 * 1024 * 1024) {
            alert("El archivo excede el límite de 5 MB.");
            return;
        }

        selectedFile = file;

        // Show preview
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImg.src = e.target.result;
            previewName.textContent = file.name;
            preview.style.display = "block";
            dropzone.style.display = "none";
            btnImagen.disabled = false;
        };
        reader.readAsDataURL(file);

        hideResult();
    }

    // Remove file
    btnRemove.addEventListener("click", () => {
        selectedFile = null;
        fileInput.value = "";
        preview.style.display = "none";
        dropzone.style.display = "flex";
        btnImagen.disabled = true;
        hideResult();
    });

    // ─── Image Validation ───────────────────────────────────
    btnImagen.addEventListener("click", validateImage);

    async function validateImage() {
        if (!selectedFile) return;

        showLoading();
        hideResult();

        const formData = new FormData();
        formData.append("image", selectedFile);

        try {
            const res = await fetch("/api/validate", {
                method: "POST",
                body: formData,
            });
            const data = await res.json();
            hideLoading();
            showResult(data);
        } catch (err) {
            hideLoading();
            showResult({
                status: "no_detectado",
                mensaje: "Error de conexión",
                detalle: "No se pudo conectar con el servidor. Intente nuevamente.",
                serie: null,
            });
        }
    }

    // ─── Result Display ─────────────────────────────────────
    function showResult(data) {
        // Handle API errors
        if (data.error) {
            data.status = "no_detectado";
            data.detalle = data.mensaje;
            data.mensaje = "Error";
            data.serie = null;
        }

        // Remove previous status classes
        resultCard.className = "result__card";
        resultCard.classList.add("result__card--" + data.status);

        // Icon
        resultIconW.innerHTML = getStatusIcon(data.status);

        // Texts
        resultTitle.textContent = data.mensaje;
        resultDetail.textContent = data.detalle;

        // Serial number
        if (data.serie) {
            resultSerialV.textContent = data.serie;
            resultSerial.style.display = "inline-flex";
        } else {
            resultSerial.style.display = "none";
        }

        resultDiv.style.display = "block";

        // Scroll to result
        resultDiv.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    function hideResult() {
        resultDiv.style.display = "none";
    }

    function getStatusIcon(status) {
        const icons = {
            valido: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <path d="M20 6L9 17l-5-5"/>
                     </svg>`,
            prohibido: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <line x1="18" y1="6" x2="6" y2="18"/>
                        <line x1="6" y1="6" x2="18" y2="18"/>
                        </svg>`,
            no_detectado: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <circle cx="12" cy="12" r="10"/>
                        <line x1="12" y1="8" x2="12" y2="12"/>
                        <line x1="12" y1="16" x2="12.01" y2="16"/>
                        </svg>`,
            no_serie_b: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <circle cx="12" cy="12" r="10"/>
                        <line x1="12" y1="8" x2="12" y2="12"/>
                        <line x1="12" y1="16" x2="12.01" y2="16"/>
                        </svg>`,
        };
        return icons[status] || icons.no_detectado;
    }

    // ─── Loading ────────────────────────────────────────────
    function showLoading() {
        loadingDiv.style.display = "block";
    }

    function hideLoading() {
        loadingDiv.style.display = "none";
    }
})();
