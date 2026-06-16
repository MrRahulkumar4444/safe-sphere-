let caseQueue = [];
let selectedCaseId = null;
let currentFilters = { status: "Submitted", priority: "" };

// --- 1. Load Case Queue ---
async function loadCaseQueue() {
    const queueList = document.getElementById("queueList");
    queueList.innerHTML = "<div class='text-secondary-dark' style='padding:1rem;'>Updating case queue...</div>";
    
    let url = `/api/admin/cases?status=${currentFilters.status}`;
    if (currentFilters.priority) {
        url += `&priority=${currentFilters.priority}`;
    }
    
    try {
        const response = await fetch(url);
        caseQueue = await response.json();
        
        if (caseQueue.length === 0) {
            queueList.innerHTML = "<div class='text-secondary-dark' style='padding:2rem; text-align:center;'>No complaints match the filter.</div>";
            document.getElementById("detailPanel").innerHTML = "<div class='text-secondary-dark' style='text-align:center; padding:4rem;'>Select a case from the queue to view details.</div>";
            return;
        }
        
        queueList.innerHTML = "";
        caseQueue.forEach(item => {
            const dateStr = new Date(item.created_at).toLocaleDateString();
            
            let badgeClass = "badge-low";
            if (item.severity_ai === "Critical") badgeClass = "badge-critical";
            else if (item.severity_ai === "High") badgeClass = "badge-high";
            else if (item.severity_ai === "Medium") badgeClass = "badge-medium";
            
            const isSelected = item.id === selectedCaseId;
            
            // Check SLA status for red glow
            const isBreached = item.sla_status === "Breached" || (item.status === "Submitted" && new Date(item.sla_deadline) < new Date());
            const slaGlow = isBreached ? "border-left: 4px solid var(--color-critical);" : "";
            
            const div = document.createElement("div");
            div.className = `case-item ${isSelected ? 'selected' : ''}`;
            div.style = slaGlow;
            div.innerHTML = `
                <div class="case-info">
                    <div class="case-title">#${item.tracking_token.toUpperCase()}</div>
                    <div class="case-meta">${item.abuse_type} &bull; ${item.platform}</div>
                    <div class="case-meta" style="font-size:0.75rem; color:${isBreached ? 'var(--color-critical)' : 'var(--color-text-secondary-dark)'}">
                        SLA: ${new Date(item.sla_deadline).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                    </div>
                </div>
                <div style="display:flex; flex-direction:column; align-items:flex-end; gap:0.5rem;">
                    <span class="badge ${badgeClass}">${item.severity_ai}</span>
                    <span style="font-size:0.75rem; color:var(--color-text-secondary-dark);">${dateStr}</span>
                </div>
            `;
            
            div.addEventListener("click", () => {
                selectedCaseId = item.id;
                loadCaseDetails(item.id);
                // Refresh list highlights
                document.querySelectorAll(".case-item").forEach(el => el.classList.remove("selected"));
                div.classList.add("selected");
            });
            
            queueList.appendChild(div);
        });
        
        // Auto-select first if none selected
        if (!selectedCaseId && caseQueue.length > 0) {
            selectedCaseId = caseQueue[0].id;
            loadCaseDetails(selectedCaseId);
            queueList.firstChild.classList.add("selected");
        }
        
    } catch (err) {
        queueList.innerHTML = "<div class='text-danger' style='padding:1rem;'>Failed to retrieve case records.</div>";
    }
}

// --- 2. Load Selected Case Details ---
async function loadCaseDetails(caseId) {
    const detailPanel = document.getElementById("detailPanel");
    detailPanel.innerHTML = "<div class='text-secondary-dark' style='padding:2rem;'>Loading case dossier...</div>";
    
    try {
        const response = await fetch(`/api/admin/cases/${caseId}`);
        const caseData = await response.json();
        
        let badgeClass = "badge-low";
        if (caseData.severity_ai === "Critical") badgeClass = "badge-critical";
        else if (caseData.severity_ai === "High") badgeClass = "badge-high";
        else if (caseData.severity_ai === "Medium") badgeClass = "badge-medium";
        
        let tagsHtml = caseData.tags.map(t => `<span class="flagged-word-tag">${t}</span>`).join("");
        let evidenceHtml = caseData.evidence_links.map(link => `
            <a href="#" class="case-meta" style="color:var(--color-primary); display:block; margin-top:0.25rem; word-break:break-all;" onclick="window.open('${link}', '_blank'); return false;">
                📎 ${link}
            </a>
        `).join("") || "<span class='case-meta'>No evidence URLs attached</span>";
        
        // SLA Status styling
        const isBreached = caseData.sla_status === "Breached" || (caseData.status === "Submitted" && new Date(caseData.sla_deadline) < new Date());
        const slaText = isBreached 
            ? `<span style="color:var(--color-critical); font-weight:700;">BREACHED (Deadline passed)</span>`
            : `<span>Active (Deadline: ${new Date(caseData.sla_deadline).toLocaleString()})</span>`;
            
        detailPanel.innerHTML = `
            <div class="glass-card" style="animation:fadeIn 0.25s ease;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:1.5rem; border-bottom:1px solid var(--glass-border); padding-bottom:1rem;">
                    <div>
                        <h2 style="margin:0;">Case Record: #${caseData.tracking_token.toUpperCase()}</h2>
                        <span class="case-meta">Reported Platform: <strong>${caseData.platform}</strong></span>
                    </div>
                    <span class="badge ${badgeClass}">${caseData.severity_ai}</span>
                </div>
                
                <div style="display:grid; grid-template-columns: 1fr; gap:1.25rem; font-size:0.9rem;">
                    
                    <div>
                        <span style="font-weight:600; color:var(--color-text-secondary-dark); display:block; margin-bottom:0.25rem;">Victim Profile Details</span>
                        <div style="background:rgba(255,255,255,0.02); padding:0.75rem; border-radius:6px; border:1px solid var(--glass-border);">
                            <div><strong>Name:</strong> ${caseData.name || 'Anonymous (Wiped/Not provided)'}</div>
                            <div><strong>Contact:</strong> ${caseData.contact || 'Anonymous (Wiped/Not provided)'}</div>
                            <div><strong>IP Address:</strong> ${caseData.ip_address}</div>
                        </div>
                    </div>
                    
                    <div>
                        <span style="font-weight:600; color:var(--color-text-secondary-dark); display:block; margin-bottom:0.25rem;">Reported Incident Description</span>
                        <div style="background:rgba(255,255,255,0.02); padding:0.75rem; border-radius:6px; border:1px solid var(--glass-border); white-space:pre-wrap; max-height:150px; overflow-y:auto;">
                            "${caseData.description}"
                        </div>
                    </div>
                    
                    <div>
                        <span style="font-weight:600; color:var(--color-text-secondary-dark); display:block; margin-bottom:0.25rem;">AI Forensic Insights & Explainability</span>
                        <div style="background:rgba(99,102,241,0.03); padding:0.75rem; border-radius:6px; border:1px solid rgba(99,102,241,0.2);">
                            <div><strong>Classification:</strong> ${caseData.abuse_type}</div>
                            <div><strong>Confidence Rating:</strong> ${(caseData.confidence_score*100).toFixed(1)}%</div>
                            <div><strong>Tags:</strong> ${tagsHtml || 'None'}</div>
                            <div style="margin-top:0.5rem; line-height:1.4;"><strong>Explainability Trace:</strong> ${caseData.explanation}</div>
                        </div>
                    </div>
                    
                    <div>
                        <span style="font-weight:600; color:var(--color-text-secondary-dark); display:block; margin-bottom:0.25rem;">Evidence & SLA Checklist</span>
                        <div><strong>SLA Target:</strong> ${slaText}</div>
                        <div style="margin-top:0.5rem;"><strong>Attachments / Files:</strong> ${evidenceHtml}</div>
                    </div>
                    
                    ${caseData.moderator_notes ? `
                    <div>
                        <span style="font-weight:600; color:var(--color-text-secondary-dark); display:block; margin-bottom:0.25rem;">Moderator Resolution Log</span>
                        <div style="background:rgba(255,255,255,0.02); padding:0.75rem; border-radius:6px; border:1px solid var(--glass-border); font-style:italic;">
                            "${caseData.moderator_notes}"
                        </div>
                    </div>
                    ` : ""}
                    
                </div>
                
                <div style="margin-top:2rem; border-top:1px solid var(--glass-border); padding-top:1.5rem; display:flex; flex-wrap:wrap; gap:0.75rem;">
                    ${caseData.status === "Submitted" ? `
                        <button class="btn btn-primary btn-sm" onclick="openActionModal('Resolved')">✓ Resolve Case</button>
                        <button class="btn btn-secondary btn-sm" onclick="openActionModal('Dismissed')">🗙 Dismiss Case</button>
                    ` : ""}
                    <button class="btn btn-secondary btn-sm" style="color:var(--color-high); border-color:rgba(255,152,56,0.3);" onclick="escalateCase(${caseData.id})">🛡 Escalate to Law Enforcement</button>
                    ${(caseData.name && caseData.name !== "ANONYMOUS") ? `
                        <button class="btn btn-danger btn-sm" onclick="triggerGdprErase(${caseData.id})">🗑 GDPR Erasure (PII Purge)</button>
                    ` : ""}
                </div>
            </div>
        `;
    } catch (err) {
        detailPanel.innerHTML = "<div class='text-danger' style='padding:2rem;'>Failed to retrieve case details.</div>";
    }
}

// --- 3. Moderator Actions (Resolve/Dismiss) ---
let pendingActionType = "";
function openActionModal(actionType) {
    pendingActionType = actionType;
    document.getElementById("actionModalTitle").innerText = `${actionType} Case #${selectedCaseId}`;
    document.getElementById("moderatorNotesInput").value = "";
    document.getElementById("actionModal").classList.add("active");
}

function closeActionModal() {
    document.getElementById("actionModal").classList.remove("active");
}

async function submitModeratorAction() {
    const notes = document.getElementById("moderatorNotesInput").value.trim();
    if (!notes) {
        alert("Please enter notes summarizing the resolution details.");
        return;
    }
    
    closeActionModal();
    
    try {
        const response = await fetch("/api/admin/action", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                case_id: selectedCaseId,
                status: pendingActionType,
                notes: notes,
                moderator_id: "Senior_Moderator_1"
            })
        });
        
        const result = await response.json();
        if (result.success) {
            alert(result.message + (result.takedown_trigger ? "\n\n" + result.takedown_trigger : ""));
            loadCaseQueue();
        } else {
            alert("Action failed: " + result.error);
        }
    } catch (err) {
        alert("Error executing action: " + err.message);
    }
}

// --- 4. Law Enforcement Escalation Package Export ---
async function escalateCase(caseId) {
    try {
        const response = await fetch("/api/admin/escalate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ case_id: caseId })
        });
        
        const result = await response.json();
        if (result.success) {
            // Render escalation package modal
            document.getElementById("escalationText").innerText = result.package_text;
            
            // Set up download button
            const downloadBtn = document.getElementById("downloadEscalationBtn");
            
            // Re-bind download function
            downloadBtn.onclick = function() {
                const blob = new Blob([result.package_text], { type: "text/plain;charset=utf-8" });
                const link = document.createElement("a");
                link.href = URL.createObjectURL(blob);
                link.download = result.filename;
                link.click();
            };
            
            document.getElementById("escalationModal").classList.add("active");
        } else {
            alert("Failed to generate package: " + result.error);
        }
    } catch (err) {
        alert("Escalation error: " + err.message);
    }
}

function closeEscalationModal() {
    document.getElementById("escalationModal").classList.remove("active");
}

// --- 5. GDPR PII Erasure (Right to Erasure) ---
async function triggerGdprErase(caseId) {
    const confirmErase = confirm(
        "WARNING: Fulfilling GDPR Article 17 / India DPDP Act 2023 Right to Erasure.\n\n" +
        "This will permanently purge the victim's name, email, and phone contact from the database, replacing them with 'ANONYMOUS'. This action is irreversible.\n\n" +
        "Do you want to proceed?"
    );
    
    if (!confirmErase) return;
    
    try {
        const response = await fetch("/api/admin/erase-pii", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ case_id: caseId })
        });
        
        const result = await response.json();
        if (result.success) {
            alert("Compliance Action Success: PII successfully purged from the database.");
            loadCaseDetails(caseId); // Refresh details view
        } else {
            alert("GDPR Erase failed: " + result.error);
        }
    } catch (err) {
        alert("Compliance Action Error: " + err.message);
    }
}

// --- 6. Analytics Renders & SVG Charts ---
async function loadAnalytics() {
    try {
        const response = await fetch("/api/admin/analytics");
        const data = await response.json();
        
        // Fill Text metrics
        document.getElementById("statTotalCases").innerText = data.total_cases;
        document.getElementById("statResolutionRate").innerText = `${data.resolution_rate}%`;
        document.getElementById("statPendingCases").innerText = data.pending_cases;
        document.getElementById("statSlaViolations").innerText = data.sla_violations;
        
        // Draw SVG Line Chart for Trends
        drawTrendChart(data.trends);
        
        // Draw SVG Horizontal Progress Bars for Platforms
        drawPlatformDistribution(data.platform_distribution, data.total_cases);
        
        // Draw SVG Bar Chart for Severity Distribution
        drawSeverityDistribution(data.severity_distribution);
        
    } catch (err) {
        console.error("Failed to load analytics: " + err.message);
    }
}

function drawTrendChart(trends) {
    const container = document.getElementById("trendChart");
    if (!trends || trends.length === 0) {
        container.innerHTML = "<p class='case-meta' style='text-align:center;'>No historical data to graph.</p>";
        return;
    }
    
    const maxVal = Math.max(...trends.map(t => t.count), 5);
    const width = 500;
    const height = 150;
    const padding = 20;
    
    const points = trends.map((t, idx) => {
        const x = padding + (idx * (width - padding * 2) / (trends.length - 1));
        const y = height - padding - (t.count * (height - padding * 2) / maxVal);
        return { x, y, label: t.date.substring(5), count: t.count };
    });
    
    const pathD = points.reduce((acc, p, idx) => {
        return acc + `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y}`;
    }, "");
    
    // Draw grid lines
    let gridLinesHtml = "";
    for (let i = 0; i <= 3; i++) {
        const y = padding + (i * (height - padding * 2) / 3);
        gridLinesHtml += `<line x1="${padding}" y1="${y}" x2="${width - padding}" y2="${y}" stroke="rgba(255,255,255,0.05)" stroke-width="1"/>`;
    }
    
    const circlesHtml = points.map(p => `
        <circle cx="${p.x}" cy="${p.y}" r="4" fill="var(--color-primary)"/>
        <text x="${p.x}" y="${p.y - 8}" font-size="8" fill="#fff" text-anchor="middle">${p.count}</text>
        <text x="${p.x}" y="${height - 4}" font-size="8" fill="var(--color-text-secondary-dark)" text-anchor="middle">${p.label}</text>
    `).join("");
    
    container.innerHTML = `
        <svg viewBox="0 0 ${width} ${height}" class="chart-svg">
            ${gridLinesHtml}
            <path d="${pathD}" fill="none" stroke="url(#trendGrad)" stroke-width="3" stroke-linecap="round"/>
            ${circlesHtml}
            <defs>
                <linearGradient id="trendGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="var(--color-primary)" />
                    <stop offset="100%" stop-color="var(--color-secondary)" />
                </linearGradient>
            </defs>
        </svg>
    `;
}

function drawPlatformDistribution(platforms, total) {
    const container = document.getElementById("platformChart");
    if (!platforms || Object.keys(platforms).length === 0) {
        container.innerHTML = "<p class='case-meta' style='text-align:center;'>No platform entries logged.</p>";
        return;
    }
    
    let html = "<div style='display:flex; flex-direction:column; gap:0.75rem; margin-top:1rem;'>";
    Object.entries(platforms).forEach(([name, count]) => {
        const pct = total > 0 ? (count / total) * 100 : 0;
        html += `
            <div>
                <div style="display:flex; justify-content:space-between; font-size:0.8rem; margin-bottom:0.2rem;">
                    <span>${name}</span>
                    <span>${count} cases (${pct.toFixed(0)}%)</span>
                </div>
                <div style="background:rgba(255,255,255,0.05); height:8px; border-radius:4px; overflow:hidden;">
                    <div style="background:var(--color-primary); height:100%; width:${pct}%; border-radius:4px; transition: width 0.6s ease;"></div>
                </div>
            </div>
        `;
    });
    html += "</div>";
    container.innerHTML = html;
}

function drawSeverityDistribution(sevs) {
    const container = document.getElementById("severityChart");
    const levels = ["Critical", "High", "Medium", "Low"];
    const counts = levels.map(l => sevs[l] || 0);
    const maxVal = Math.max(...counts, 2);
    
    const width = 300;
    const height = 150;
    const padding = 20;
    const barWidth = 40;
    const gap = 20;
    
    const colors = {
        Critical: "var(--color-critical)",
        High: "var(--color-high)",
        Medium: "var(--color-medium)",
        Low: "var(--color-low)"
    };
    
    const barsHtml = levels.map((lvl, idx) => {
        const count = sevs[lvl] || 0;
        const barHeight = count * (height - padding * 2) / maxVal;
        const x = padding + idx * (barWidth + gap) + 20;
        const y = height - padding - barHeight;
        
        return `
            <rect x="${x}" y="${y}" width="${barWidth}" height="${barHeight}" rx="4" fill="${colors[lvl]}"/>
            <text x="${x + barWidth/2}" y="${y - 6}" font-size="9" fill="#fff" text-anchor="middle">${count}</text>
            <text x="${x + barWidth/2}" y="${height - 4}" font-size="8" fill="var(--color-text-secondary-dark)" text-anchor="middle">${lvl}</text>
        `;
    }).join("");
    
    container.innerHTML = `
        <svg viewBox="0 0 ${width} ${height}" class="chart-svg">
            <line x1="${padding}" y1="${height - padding}" x2="${width - padding}" y2="${height - padding}" stroke="rgba(255,255,255,0.1)" stroke-width="1"/>
            ${barsHtml}
        </svg>
    `;
}

// --- 7. Compliance Audit Log Retrieval ---
async function loadAuditLogs() {
    const listBody = document.getElementById("auditLogsBody");
    listBody.innerHTML = "<tr><td colspan='4' class='text-secondary-dark'>Updating log ledger...</td></tr>";
    
    try {
        const response = await fetch("/api/admin/audit-logs");
        const logs = await response.json();
        
        if (logs.length === 0) {
            listBody.innerHTML = "<tr><td colspan='4' style='text-align:center;'>No actions audited yet.</td></tr>";
            return;
        }
        
        listBody.innerHTML = "";
        logs.forEach(log => {
            const timeStr = new Date(log.timestamp).toLocaleString();
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td><strong>${timeStr}</strong></td>
                <td><span style="color:var(--color-primary);">${log.moderator_id}</span></td>
                <td><span class="badge ${log.action.includes('GDPR') ? 'badge-critical' : 'badge-safe'}">${log.action}</span></td>
                <td>${log.details}</td>
            `;
            listBody.appendChild(tr);
        });
        
    } catch (err) {
        listBody.innerHTML = "<tr><td colspan='4' class='text-danger'>Failed to load audit trail.</td></tr>";
    }
}

// --- 8. Tab Switcher Dashboard ---
function switchAdminTab(tabName) {
    document.querySelectorAll(".admin-tab-view").forEach(view => {
        view.style.display = view.id === `${tabName}View` ? "block" : "none";
    });
    
    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.classList.toggle("active", btn.getAttribute("data-tab") === tabName);
    });
    
    if (tabName === "analytics") {
        loadAnalytics();
    } else if (tabName === "audit") {
        loadAuditLogs();
    } else {
        loadCaseQueue();
    }
}

// --- 9. Initial Load Hooks ---
document.addEventListener("DOMContentLoaded", () => {
    // Tab event bindings
    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            switchAdminTab(btn.getAttribute("data-tab"));
        });
    });
    
    // Filters selector binding
    document.getElementById("filterStatus").addEventListener("change", (e) => {
        currentFilters.status = e.target.value;
        selectedCaseId = null; // reset selection
        loadCaseQueue();
    });
    
    document.getElementById("filterPriority").addEventListener("change", (e) => {
        currentFilters.priority = e.target.value;
        selectedCaseId = null; // reset selection
        loadCaseQueue();
    });
    
    // Bind modal actions
    document.getElementById("cancelActionBtn").addEventListener("click", closeActionModal);
    document.getElementById("submitActionBtn").addEventListener("click", submitModeratorAction);
    document.getElementById("closeEscalationBtn").addEventListener("click", closeEscalationModal);
    
    // Set default dashboard view
    switchAdminTab("queue");
});
