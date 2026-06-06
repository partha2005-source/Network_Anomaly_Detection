document.addEventListener("DOMContentLoaded", () => {
    // 1. Unified Navigation and Active State
    initNavigation();

    // 2. Global Toast Notification Setup
    initToastContainer();

    // 3. Page Router
    const path = window.location.pathname;
    const pageName = path.substring(path.lastIndexOf('/') + 1) || "index.html";

    // Global background particles for hero pages
    if (pageName === "index.html" || pageName === "about.html" || pageName === "") {
        initHeroCanvas();
    }

    if (pageName === "index.html" || pageName === "") {
        animateCounters();
    } else if (pageName === "console.html" || pageName === "dashboard.html") {
        initConsole();
    } else if (pageName === "analytics.html") {
        initAnalytics();
    } else if (pageName === "security_portal.html") {
        initSecurityPortal();
    } else if (pageName === "reports.html") {
        initReports();
    } else if (pageName === "docs.html" || pageName === "documentation.html") {
        initDocs();
    } else if (pageName === "about.html") {
        initAbout();
    }
});

/* ==========================================
   GLOBAL UTILITIES: NAVIGATION, TOASTS & API
   ========================================== */

function initNavigation() {
    const path = window.location.pathname;
    const pageName = path.substring(path.lastIndexOf('/') + 1) || "index.html";
    
    const navLinks = document.querySelectorAll("nav a, footer .footer-links a");
    navLinks.forEach(link => {
        const href = link.getAttribute("href");
        if (href === pageName) {
            link.classList.add("active");
        } else {
            link.classList.remove("active");
        }
    });
}

function initToastContainer() {
    if (!document.getElementById("toast-container")) {
        const container = document.createElement("div");
        container.id = "toast-container";
        document.body.appendChild(container);
    }
}

function showToast(message, type = "success") {
    const container = document.getElementById("toast-container");
    if (!container) return;

    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;

    let icon = "fa-solid fa-circle-check";
    if (type === "error") icon = "fa-solid fa-circle-xmark";
    if (type === "warn") icon = "fa-solid fa-triangle-exclamation";
    if (type === "info") icon = "fa-solid fa-circle-info";

    toast.innerHTML = `
        <i class="${icon} toast-icon"></i>
        <div class="toast-message">${message}</div>
        <i class="fa-solid fa-xmark toast-close"></i>
    `;

    container.appendChild(toast);

    // Close on click
    const closeBtn = toast.querySelector(".toast-close");
    closeBtn.addEventListener("click", () => {
        toast.style.opacity = "0";
        toast.style.transform = "translateX(100%)";
        setTimeout(() => toast.remove(), 300);
    });

    // Auto dismiss
    setTimeout(() => {
        if (toast.parentNode) {
            toast.style.opacity = "0";
            toast.style.transform = "translateX(100%)";
            setTimeout(() => toast.remove(), 300);
        }
    }, 4000);
}

function checkApiStatus(statusDotId, statusTextId) {
    const statusDot = document.getElementById(statusDotId);
    const statusText = document.getElementById(statusTextId);
    if (!statusDot || !statusText) return;

    fetch("http://127.0.0.1:5000/status")
        .then(response => response.json())
        .then(data => {
            if (data.status === "online") {
                statusDot.style.backgroundColor = "#39ff14";
                statusText.innerText = "ONLINE (API Server Sync Active)";
                statusText.style.color = "var(--cyber-green)";
            } else {
                statusDot.style.backgroundColor = "#f59e0b";
                statusText.innerText = "DEGRADED (Model Uninitialized)";
                statusText.style.color = "var(--cyber-orange)";
            }
        })
        .catch(() => {
            statusDot.style.backgroundColor = "#ff2e93";
            statusText.innerText = "OFFLINE (Start backend/api.py first)";
            statusText.style.color = "var(--cyber-red)";
        });
}

/* ==========================================
   PAGE 1: HOME PAGE (index.html)
   ========================================== */

function initHeroCanvas() {
    const canvas = document.querySelector(".hero-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");

    let width = (canvas.width = canvas.offsetWidth);
    let height = (canvas.height = canvas.offsetHeight);

    window.addEventListener("resize", () => {
        width = canvas.width = canvas.offsetWidth;
        height = canvas.height = canvas.offsetHeight;
    });

    const particles = [];
    const particleCount = 60;

    for (let i = 0; i < particleCount; i++) {
        particles.push({
            x: Math.random() * width,
            y: Math.random() * height,
            radius: Math.random() * 2 + 1,
            vx: (Math.random() - 0.5) * 0.4,
            vy: (Math.random() - 0.5) * 0.4,
            alpha: Math.random() * 0.5 + 0.1
        });
    }

    function animate() {
        ctx.clearRect(0, 0, width, height);
        
        // Draw grid lines
        ctx.strokeStyle = "rgba(0, 240, 255, 0.02)";
        ctx.lineWidth = 1;
        const gridSize = 40;
        for (let x = 0; x < width; x += gridSize) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, height);
            ctx.stroke();
        }
        for (let y = 0; y < height; y += gridSize) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(width, y);
            ctx.stroke();
        }

        // Draw and connect particles
        particles.forEach((p, idx) => {
            p.x += p.vx;
            p.y += p.vy;

            if (p.x < 0 || p.x > width) p.vx *= -1;
            if (p.y < 0 || p.y > height) p.vy *= -1;

            ctx.beginPath();
            ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(0, 240, 255, ${p.alpha})`;
            ctx.fill();

            // Connect nearest particles
            for (let j = idx + 1; j < particles.length; j++) {
                const p2 = particles[j];
                const dist = Math.hypot(p.x - p2.x, p.y - p2.y);
                if (dist < 120) {
                    ctx.beginPath();
                    ctx.moveTo(p.x, p.y);
                    ctx.lineTo(p2.x, p2.y);
                    ctx.strokeStyle = `rgba(0, 240, 255, ${(1 - dist / 120) * 0.07})`;
                    ctx.stroke();
                }
            }
        });

        requestAnimationFrame(animate);
    }
    animate();
}

function animateCounters() {
    const counters = document.querySelectorAll(".stat-number");
    const speed = 150;

    counters.forEach(counter => {
        const updateCount = () => {
            const targetAttr = counter.getAttribute("data-target");
            const isFloat = targetAttr.includes(".");
            const isPercent = targetAttr.endsWith("%");
            const cleanTarget = parseFloat(targetAttr.replace("%", "").replace(/,/g, ""));
            
            const currentText = counter.innerText.replace("%", "").replace(/,/g, "");
            const count = parseFloat(currentText) || 0;

            const increment = cleanTarget / speed;

            if (count < cleanTarget) {
                const nextVal = count + increment;
                if (isFloat) {
                    counter.innerText = nextVal.toFixed(2) + (isPercent ? "%" : "");
                } else {
                    counter.innerText = Math.ceil(nextVal).toLocaleString() + (isPercent ? "%" : "");
                }
                setTimeout(updateCount, 10);
            } else {
                counter.innerText = targetAttr;
            }
        };
        updateCount();
    });
}

/* ==========================================
   PAGE 2: OPERATIONS CONSOLE (console.html)
   ========================================== */

function initConsole() {
    // API connection checking
    checkApiStatus("api-status-dot", "api-status-text");
    setInterval(() => checkApiStatus("api-status-dot", "api-status-text"), 10000);

    const form = document.getElementById("anomaly-form");
    const resultBox = document.getElementById("prediction-result");
    const presetButtons = document.querySelectorAll(".btn-preset");

    const presets = {
        normal: {
            duration: 0, protocol_type: 'tcp', service: 'http', flag: 'SF',
            src_bytes: 340, dst_bytes: 1480, land: 0, wrong_fragment: 0,
            count: 2, srv_count: 2, serror_rate: 0.0, srv_serror_rate: 0.0,
            same_srv_rate: 1.0, diff_srv_rate: 0.0, dst_host_srv_count: 255,
            dst_host_same_srv_rate: 1.0
        },
        syn_flood: {
            duration: 0, protocol_type: 'tcp', service: 'private', flag: 'S0',
            src_bytes: 0, dst_bytes: 0, land: 0, wrong_fragment: 0,
            count: 240, srv_count: 12, serror_rate: 1.0, srv_serror_rate: 1.0,
            same_srv_rate: 0.05, diff_srv_rate: 0.07, dst_host_srv_count: 12,
            dst_host_same_srv_rate: 0.05
        },
        port_sweep: {
            duration: 0, protocol_type: 'tcp', service: 'private', flag: 'REJ',
            src_bytes: 0, dst_bytes: 0, land: 0, wrong_fragment: 0,
            count: 180, srv_count: 5, serror_rate: 0.0, srv_serror_rate: 0.0,
            same_srv_rate: 0.03, diff_srv_rate: 0.45, dst_host_srv_count: 5,
            dst_host_same_srv_rate: 0.03
        }
    };

    presetButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            presetButtons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");

            const presetKey = btn.getAttribute("data-preset");
            if (presetKey === "clear") {
                form.reset();
                showToast("Form fields reset to default.", "info");
                return;
            }

            const data = presets[presetKey];
            if (data) {
                for (const key in data) {
                    const el = document.getElementById(key);
                    if (el) el.value = data[key];
                }
                showToast(`Loaded ${presetKey.replace("_", " ").toUpperCase()} preset profile.`, "info");
            }
        });
    });

    if (form) {
        form.addEventListener("submit", (e) => {
            e.preventDefault();
            
            resultBox.style.display = "block";
            resultBox.className = "status-indicator";
            resultBox.innerHTML = `<h3>🔍 Running Threat Audit...</h3><p>Ingesting packet session flags and running Random Forest classifier calculations...</p>`;
            resultBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

            const payload = {};
            const inputs = form.querySelectorAll("input, select");
            inputs.forEach(el => {
                const id = el.getAttribute("id");
                const val = el.value;
                if (el.tagName === "INPUT" && el.getAttribute("type") === "number") {
                    payload[id] = parseFloat(val) || 0;
                } else if (id === "serror_rate" || id === "srv_serror_rate" || id === "same_srv_rate" || id === "diff_srv_rate" || id === "dst_host_same_srv_rate") {
                    payload[id] = parseFloat(val) || 0.0;
                } else {
                    payload[id] = val;
                }
            });

            fetch("http://127.0.0.1:5000/predict", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    const isAnomaly = data.prediction_code === 1;
                    const badgeClass = isAnomaly ? "threat" : "safe";
                    const prob = (data.probability * 100).toFixed(2);
                    
                    resultBox.className = `status-indicator ${badgeClass}`;
                    if (isAnomaly) {
                        resultBox.innerHTML = `
                            <h3>🔴 Anomaly Detected (Threat Classification Active)</h3>
                            <p><strong>Diagnosis:</strong> Malicious connections pattern identified matching known cyber threat vectors.</p>
                            <p><strong>Anomaly Probability:</strong> <span style="color:var(--cyber-red); font-weight:700;">${prob}%</span></p>
                            <p><strong>Recommended Action:</strong> Restrict source IP, terminate active session sockets, flag packet vectors for telemetry inspection.</p>
                            <p style="font-size: 0.8rem; margin-top: 12px; color: var(--text-secondary);"><i class="fa-solid fa-clock"></i> Timestamp: ${data.timestamp}</p>
                        `;
                        showToast("Critical Anomaly Flagged by AI Core Classifier!", "error");
                        incrementConsoleCounter("threat-count-val");
                    } else {
                        resultBox.innerHTML = `
                            <h3>🟢 Normal Connection Profile</h3>
                            <p><strong>Diagnosis:</strong> Connection attributes verified as standard legitimate network transactions.</p>
                            <p><strong>Anomaly Probability:</strong> <span style="color:var(--cyber-green); font-weight:700;">${prob}%</span></p>
                            <p>Transaction allowed to proceed through the security perimeter.</p>
                            <p style="font-size: 0.8rem; margin-top: 12px; color: var(--text-secondary);"><i class="fa-solid fa-clock"></i> Timestamp: ${data.timestamp}</p>
                        `;
                        showToast("Connection signature validated as normal.", "success");
                    }
                } else {
                    resultBox.className = "status-indicator threat";
                    resultBox.innerHTML = `<h3>⚠️ Backend API Error</h3><p>${data.error}</p>`;
                }
            })
            .catch(() => {
                // FALLBACK LOCAL MOCK INFERENCE (If API is offline)
                setTimeout(() => {
                    const isAnomaly = (payload.serror_rate > 0.5 || payload.count > 150 || payload.flag === "S0" || payload.flag === "REJ");
                    const mockProb = isAnomaly ? (85 + Math.random() * 14).toFixed(2) : (1 + Math.random() * 15).toFixed(2);
                    const timestamp = new Date().toISOString().replace('T', ' ').substring(0, 19);

                    resultBox.className = `status-indicator ${isAnomaly ? 'threat' : 'safe'}`;
                    if (isAnomaly) {
                        resultBox.innerHTML = `
                            <h3>🔴 Anomaly Detected (Local Sandbox Fallback)</h3>
                            <p><strong>Diagnosis:</strong> Malicious connection attributes detected. (High SERROR/session count profile).</p>
                            <p><strong>Calculated Risk:</strong> <span style="color:var(--cyber-red); font-weight:700;">${mockProb}%</span></p>
                            <p><strong>Recommendation:</strong> Isolate socket routing, deploy active deep inspection vectors.</p>
                            <p style="font-size: 0.75rem; margin-top: 10px; color: var(--cyber-orange);"><i class="fa-solid fa-triangle-exclamation"></i> Backend API unreachable. Showing sandboxed mock logic.</p>
                        `;
                        showToast("Threat isolated by sandboxed diagnostic router.", "warn");
                        incrementConsoleCounter("threat-count-val");
                    } else {
                        resultBox.innerHTML = `
                            <h3>🟢 Normal Traffic Profile (Local Sandbox Fallback)</h3>
                            <p><strong>Diagnosis:</strong> Logged packets correspond to safe baseline configurations.</p>
                            <p><strong>Calculated Risk:</strong> <span style="color:var(--cyber-green); font-weight:700;">${mockProb}%</span></p>
                            <p style="font-size: 0.75rem; margin-top: 10px; color: var(--cyber-orange);"><i class="fa-solid fa-triangle-exclamation"></i> Backend API unreachable. Showing sandboxed mock logic.</p>
                        `;
                        showToast("Connection signature validated locally.", "success");
                    }
                }, 800);
            });
        });
    }

    // Live Telemetry Logger Simulation
    initTelemetryLogger();
}

function initTelemetryLogger() {
    const logBox = document.getElementById("console-log-box");
    const playPauseBtn = document.getElementById("log-toggle-btn");
    if (!logBox) return;

    let active = true;
    const protocols = ["TCP", "UDP", "ICMP"];
    const services = ["http", "private", "domain", "smtp", "ftp_data", "other"];
    const flags = ["SF", "S0", "REJ", "RSTR"];
    const ips = [
        "192.168.1.14", "10.0.0.124", "172.16.4.52", "192.168.1.205", 
        "8.8.8.8", "192.168.10.82", "10.0.15.5", "184.22.109.5"
    ];

    if (playPauseBtn) {
        playPauseBtn.addEventListener("click", () => {
            active = !active;
            playPauseBtn.innerHTML = active ? `<i class="fa-solid fa-pause"></i> Pause Stream` : `<i class="fa-solid fa-play"></i> Resume Stream`;
            playPauseBtn.className = active ? "btn btn-secondary btn-sm" : "btn btn-primary btn-sm";
            showToast(active ? "Telemetry log feed resumed." : "Telemetry log feed paused.", "info");
        });
    }

    function generateLog() {
        if (!active) return;

        const date = new Date();
        const timeStr = date.toTimeString().split(' ')[0] + "." + String(date.getMilliseconds()).padStart(3, '0');
        const proto = protocols[Math.floor(Math.random() * protocols.length)];
        const serv = services[Math.floor(Math.random() * services.length)];
        const flg = flags[Math.floor(Math.random() * flags.length)];
        const srcIp = ips[Math.floor(Math.random() * ips.length)];
        const destIp = "192.168.1.1";
        const bytes = Math.floor(Math.random() * 2000);

        let threatVal = "SAFE";
        let levelClass = "console-level-info";
        
        // Randomly simulate threat in stream
        if (Math.random() < 0.15) {
            threatVal = Math.random() < 0.4 ? "ANOMALY (CRITICAL)" : "ANOMALY (SUSPICIOUS)";
            levelClass = threatVal.includes("CRITICAL") ? "console-level-crit" : "console-level-warn";
        }

        const logLine = document.createElement("div");
        logLine.className = "console-line";
        logLine.innerHTML = `
            <span class="console-time">[${timeStr}]</span>
            <span class="${levelClass}">${threatVal}</span>
            <span>INBOUND ${proto} from ${srcIp} to ${destIp} | service: ${serv} | flag: ${flg} | len: ${bytes}B</span>
        `;

        logBox.appendChild(logLine);
        logBox.scrollTop = logBox.scrollHeight;

        // Maintain size cap
        if (logBox.children.length > 50) {
            logBox.removeChild(logBox.firstChild);
        }

        // Dynamically increment audited count
        incrementConsoleCounter("total-audited-val");
    }

    setInterval(generateLog, 1200);
}

function incrementConsoleCounter(id) {
    const el = document.getElementById(id);
    if (!el) return;
    const currentVal = parseInt(el.innerText.replace(/,/g, "")) || 0;
    el.innerText = (currentVal + 1).toLocaleString();
}

/* ==========================================
   PAGE 3: ANALYTICS (analytics.html)
   ========================================== */

function initAnalytics() {
    const errorBox = document.getElementById("analytics-error");
    const container = document.getElementById("analytics-container");
    if (!errorBox) return;

    fetch("http://127.0.0.1:5000/performance")
        .then(response => response.json())
        .then(data => {
            errorBox.style.display = "none";
            container.style.display = "block";

            const dt = data.decision_tree;
            const rf = data.random_forest;

            document.getElementById("dt-acc").innerText = (dt.accuracy * 100).toFixed(2) + "%";
            document.getElementById("dt-prec").innerText = (dt.precision * 100).toFixed(2) + "%";
            document.getElementById("dt-rec").innerText = (dt.recall * 100).toFixed(2) + "%";
            document.getElementById("dt-f1").innerText = (dt.f1_score * 100).toFixed(2) + "%";
            document.getElementById("dt-auc").innerText = (dt.roc_auc * 100).toFixed(2) + "%";

            document.getElementById("rf-acc").innerText = (rf.accuracy * 100).toFixed(2) + "%";
            document.getElementById("rf-prec").innerText = (rf.precision * 100).toFixed(2) + "%";
            document.getElementById("rf-rec").innerText = (rf.recall * 100).toFixed(2) + "%";
            document.getElementById("rf-f1").innerText = (rf.f1_score * 100).toFixed(2) + "%";
            document.getElementById("rf-auc").innerText = (rf.roc_auc * 100).toFixed(2) + "%";
            showToast("Successfully loaded live training performance audits.", "success");
        })
        .catch(() => {
            errorBox.style.display = "block";
            // Static metrics remain showing in the table
            showToast("API server offline. Displaying static performance audits.", "warn");
        });

    // Add interactivity to the SVG chart elements on hover
    const barCharts = document.querySelectorAll(".analytics-bar");
    barCharts.forEach(bar => {
        bar.addEventListener("mouseenter", () => {
            const val = bar.getAttribute("data-val");
            const name = bar.getAttribute("data-name");
            showToast(`Feature: ${name} | Contribution Weight: ${val}`, "info");
        });
    });
}

/* ==========================================
   PAGE 4: SECURITY PORTAL (security_portal.html)
   ========================================== */

function initSecurityPortal() {
    // Animate the Radial Threat Index Dial
    const circleFill = document.querySelector(".threat-dial-fill");
    const threatValueText = document.getElementById("soc-threat-value");
    if (circleFill && threatValueText) {
        // Animate count-up of dial
        const targetThreat = 74; // High warning index
        let currentThreat = 0;
        
        const interval = setInterval(() => {
            currentThreat++;
            threatValueText.innerText = currentThreat + "%";
            
            // stroke-dashoffset = 440 - (440 * threat%) / 100
            const offset = 440 - (440 * currentThreat) / 100;
            circleFill.style.strokeDashoffset = offset;

            // Shift colors based on severity
            if (currentThreat > 70) {
                circleFill.style.stroke = "var(--cyber-red)";
                threatValueText.style.color = "var(--cyber-red)";
            } else if (currentThreat > 40) {
                circleFill.style.stroke = "var(--cyber-orange)";
                threatValueText.style.color = "var(--cyber-orange)";
            } else {
                circleFill.style.stroke = "var(--cyber-green)";
                threatValueText.style.color = "var(--cyber-green)";
            }

            if (currentThreat >= targetThreat) {
                clearInterval(interval);
            }
        }, 15);
    }

    // Action buttons inside SOC active alerts list
    const actionButtons = document.querySelectorAll(".btn-soc-action");
    actionButtons.forEach(btn => {
        btn.addEventListener("click", (e) => {
            const action = btn.getAttribute("data-action");
            const target = btn.getAttribute("data-target");
            const row = btn.closest("tr");

            if (action === "isolate") {
                showToast(`ISOLATION TRIGGERED: Routing blocks deployed for ${target}.`, "error");
                btn.className = "btn btn-secondary btn-sm";
                btn.innerText = "Isolated";
                btn.disabled = true;
                if (row) {
                    row.style.background = "rgba(255, 46, 147, 0.08)";
                    const badge = row.querySelector(".badge");
                    if (badge) {
                        badge.className = "badge badge-danger";
                        badge.innerText = "Isolated";
                    }
                }
            } else if (action === "dismiss") {
                showToast(`Alert for ${target} dismissed from active log buffer.`, "success");
                if (row) {
                    row.style.opacity = "0.3";
                    btn.disabled = true;
                    const isolateBtn = row.querySelector("[data-action='isolate']");
                    if (isolateBtn) isolateBtn.disabled = true;
                }
            }
        });
    });
}

/* ==========================================
   PAGE 5: REPORTS (reports.html)
   ========================================== */

function initReports() {
    const downloadBtns = document.querySelectorAll(".btn-report-download");
    downloadBtns.forEach(btn => {
        btn.addEventListener("click", (e) => {
            e.preventDefault();
            const reportName = btn.getAttribute("data-report");
            showToast(`Generating and packaging: ${reportName}...`, "info");
            
            setTimeout(() => {
                showToast(`Download started: ${reportName}.pdf successfully compiled.`, "success");
            }, 1500);
        });
    });

    const exportBtnAll = document.getElementById("btn-export-all");
    if (exportBtnAll) {
        exportBtnAll.addEventListener("click", () => {
            showToast("Querying all historic network audit logs from DB...", "info");
            setTimeout(() => {
                showToast("System diagnostic log summary compiled (JSON schema export ready).", "success");
            }, 1200);
        });
    }

    // Interactive search filter in report tables
    const searchInput = document.getElementById("report-search");
    const tableRows = document.querySelectorAll(".cyber-table tbody tr");
    if (searchInput) {
        searchInput.addEventListener("input", (e) => {
            const query = e.target.value.toLowerCase();
            tableRows.forEach(row => {
                const text = row.innerText.toLowerCase();
                row.style.display = text.includes(query) ? "" : "none";
            });
        });
    }
}

/* ==========================================
   PAGE 6: DOCS (docs.html)
   ========================================== */

function initDocs() {
    // FAQ Accordion items logic
    const headers = document.querySelectorAll(".accordion-header");
    headers.forEach(header => {
        header.addEventListener("click", () => {
            const item = header.closest(".accordion-item");
            const isActive = item.classList.contains("active");

            // Close all others
            document.querySelectorAll(".accordion-item").forEach(i => {
                i.classList.remove("active");
                const c = i.querySelector(".accordion-content");
                if (c) c.style.maxHeight = null;
            });

            if (!isActive) {
                item.classList.add("active");
                const content = item.querySelector(".accordion-content");
                content.style.maxHeight = content.scrollHeight + "px";
            }
        });
    });

    // Copy to clipboard actions for code blocks
    const copyBtns = document.querySelectorAll(".code-copy-btn");
    copyBtns.forEach(btn => {
        btn.addEventListener("click", () => {
            const container = btn.closest(".code-container");
            const code = container.querySelector("code");
            if (!code) return;

            navigator.clipboard.writeText(code.innerText)
                .then(() => {
                    btn.innerText = "Copied!";
                    showToast("Code block copied to clipboard.", "success");
                    setTimeout(() => {
                        btn.innerText = "Copy";
                    }, 2000);
                })
                .catch(() => {
                    showToast("Failed to copy code to clipboard.", "error");
                });
        });
    });

    // Handle active state of documentation sidebar anchor scrollings
    const sidebarLinks = document.querySelectorAll(".sidebar-menu a");
    const docSections = document.querySelectorAll(".card[id]");

    window.addEventListener("scroll", () => {
        let currentSec = "";
        const scrollPos = window.scrollY + 160;

        docSections.forEach(sec => {
            const secTop = sec.offsetTop;
            if (scrollPos >= secTop) {
                currentSec = sec.getAttribute("id");
            }
        });

        sidebarLinks.forEach(link => {
            link.classList.remove("active");
            if (link.getAttribute("href") === `#${currentSec}`) {
                link.classList.add("active");
            }
        });
    });
}

/* ==========================================
   PAGE 8: ABOUT & CONTACT (about.html)
   ========================================== */

function initAbout() {
    const feedbackForm = document.getElementById("about-contact-form");
    if (feedbackForm) {
        feedbackForm.addEventListener("submit", (e) => {
            e.preventDefault();
            const name = document.getElementById("contact-name").value;
            const email = document.getElementById("contact-email").value;
            const message = document.getElementById("contact-message").value;

            if (!name || !email || !message) {
                showToast("Please complete all feedback form inputs.", "error");
                return;
            }

            showToast("Transmitting inquiry through security gateways...", "info");

            setTimeout(() => {
                showToast(`Success! Message received from ${name}. We'll respond shortly.`, "success");
                feedbackForm.reset();
            }, 1500);
        });
    }
}
