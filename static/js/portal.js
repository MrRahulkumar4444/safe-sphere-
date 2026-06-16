// --- Multilingual Translations ---
const translations = {
    en: {
        title: "SafeSphere Portal",
        subtitle: "AI-Powered Online Abuse Reporting Hub",
        tagline: "A safe, secure, and encrypted gateway to report cross-platform cyberbullying, hate speech, threats, and harassment.",
        nav_report: "Report Abuse",
        nav_track: "Track Case",
        nav_resources: "Support Resources",
        form_title: "File an Incident Report",
        anonymous_notice: "You can file reports anonymously. If you choose not to share your name or contact details, leave those fields blank. We do not store IP logs or user details for anonymous submissions after analysis.",
        label_name: "Full Name (Optional)",
        label_contact: "Email or Phone Number (Optional)",
        label_platform: "Abuse Platform",
        label_abuse_type: "Abuse Category (Your Assessment)",
        label_description: "Incident Description (Describe what happened)",
        desc_placeholder: "Describe the incident in detail. Include what was said, how long it has been happening, and any specific details. Type here to see live AI analysis...",
        label_evidence: "Evidence URL Links (Comma separated, optional)",
        label_file: "Attach Evidence Screenshot / Log (Optional)",
        label_severity: "How severe does this feel to you?",
        severity_low: "Low (Annoying but not threatening)",
        severity_medium: "Medium (Repeated personal attacks)",
        severity_high: "High (Threats of violence, coordinate harassment)",
        severity_critical: "Critical (Severe doxxing, active danger, self-harm coercion)",
        btn_submit: "Submit Report Securely",
        btn_submitting: "Analyzing and Encrypting...",
        btn_track_search: "Search Case Status",
        tracking_placeholder: "Enter your 16-character tracking token...",
        track_title: "Case Tracking Terminal",
        track_subtitle: "Check the audit lifecycle of your submitted report.",
        resources_title: "Victim Counseling & Legal Aid Resources",
        resources_subtitle: "If you are in immediate distress, please reach out to these national helplines."
    },
    hi: {
        title: "सेफस्फीयर पोर्टल",
        subtitle: "एआई-संचालित ऑनलाइन दुर्व्यवहार रिपोर्टिंग हब",
        tagline: "क्रॉस-प्लेटफॉर्म साइबरबुलिंग, अभद्र भाषा, धमकी और उत्पीड़न की रिपोर्ट करने के लिए एक सुरक्षित और एन्क्रिप्टेड गेटवे।",
        nav_report: "शिकायत दर्ज करें",
        nav_track: "केस ट्रैक करें",
        nav_resources: "सहायता संसाधन",
        form_title: "घटना की रिपोर्ट दर्ज करें",
        anonymous_notice: "आप गुमनाम रूप से रिपोर्ट दर्ज कर सकते हैं। यदि आप अपना नाम या संपर्क विवरण साझा नहीं करना चाहते हैं, तो उन्हें खाली छोड़ दें। हम विश्लेषण के बाद गुमनाम प्रविष्टियों के लिए आईपी लॉग संग्रहीत नहीं करते हैं।",
        label_name: "पूरा नाम (वैकल्पिक)",
        label_contact: "ईमेल या फोन नंबर (वैकल्पिक)",
        label_platform: "दुर्व्यवहार मंच (प्लेटफ़ॉर्म)",
        label_abuse_type: "दुर्व्यवहार श्रेणी (आपका मूल्यांकन)",
        label_description: "घटना का विवरण (वर्णन करें कि क्या हुआ था)",
        desc_placeholder: "घटना का विस्तार से वर्णन करें। लिखें कि क्या कहा गया था, यह कब से हो रहा है। लाइव एआई विश्लेषण देखने के लिए यहां टाइप करें...",
        label_evidence: "साक्ष्य यूआरएल लिंक (कॉमा से अलग करें, वैकल्पिक)",
        label_file: "साक्ष्य स्क्रीनशॉट / लॉग संलग्न करें (वैकल्पिक)",
        label_severity: "यह आपको कितना गंभीर महसूस होता है?",
        severity_low: "कम (परेशान करने वाला लेकिन खतरनाक नहीं)",
        severity_medium: "मध्यम (लगातार व्यक्तिगत हमले)",
        severity_high: "उच्च (हिंसा की धमकी, समन्वित उत्पीड़न)",
        severity_critical: "गंभीर (गंभीर डॉक्सिंग, सक्रिय खतरा, आत्महत्या के लिए उकसाना)",
        btn_submit: "सुरक्षित रूप से रिपोर्ट जमा करें",
        btn_submitting: "विश्लेषण और एन्क्रिप्ट किया जा रहा है...",
        btn_track_search: "केस स्थिति खोजें",
        tracking_placeholder: "अपना 16-अक्षर का ट्रैकिंग टोकन दर्ज करें...",
        track_title: "केस ट्रैकिंग टर्मिनल",
        track_subtitle: "अपनी सबमिट की गई रिपोर्ट के ऑडिट चक्र की जांच करें।",
        resources_title: "पीड़ित परामर्श और कानूनी सहायता संसाधन",
        resources_subtitle: "यदि आप तत्काल संकट में हैं, तो कृपया इन राष्ट्रीय हेल्पलाइन नंबरों पर संपर्क करें।"
    }
};

let currentLanguage = "en";

function translateUI(lang) {
    currentLanguage = lang;
    document.querySelectorAll("[data-i18n]").forEach(elem => {
        const key = elem.getAttribute("data-i18n");
        if (translations[lang] && translations[lang][key]) {
            if (elem.tagName === "INPUT" || elem.tagName === "TEXTAREA") {
                elem.setAttribute("placeholder", translations[lang][key]);
            } else {
                elem.innerHTML = translations[lang][key];
            }
        }
    });
    
    // Toggle active state on language buttons
    document.querySelectorAll(".lang-btn").forEach(btn => {
        btn.classList.toggle("active", btn.getAttribute("data-lang") === lang);
    });
}

// --- Debounce Utility ---
let debounceTimeout = null;
function debounce(func, delay) {
    return function(...args) {
        clearTimeout(debounceTimeout);
        debounceTimeout = setTimeout(() => func.apply(this, args), delay);
    };
}

// --- Live AI Pre-Analysis ---
async function runPreAnalysis(text) {
    const analysisBox = document.getElementById("preAnalysisBox");
    const analysisContent = document.getElementById("preAnalysisContent");
    
    if (!text.trim()) {
        analysisBox.classList.remove("pre-analysis-active");
        analysisContent.innerHTML = "<p class='text-secondary-dark' style='font-size:0.9rem;'>Type in the description field to trigger live AI pre-analysis.</p>";
        return;
    }
    
    analysisBox.classList.add("pre-analysis-active");
    analysisContent.innerHTML = "<div class='text-secondary-dark'><span class='warning-pulse' style='background:var(--color-primary);'></span>Analyzing text safety...</div>";
    
    try {
        const response = await fetch("/api/pre-analysis", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ description: text })
        });
        
        if (!response.ok) throw new Error("API Network error");
        
        const data = await response.json();
        
        // Render findings
        let severityBadge = "";
        const sev = data.severity;
        if (sev === "Low") severityBadge = "<span class='badge badge-low'>Low</span>";
        else if (sev === "Medium") severityBadge = "<span class='badge badge-medium'>Medium</span>";
        else if (sev === "High") severityBadge = "<span class='badge badge-high'>High</span>";
        else if (sev === "Critical") severityBadge = "<span class='badge badge-critical'>Critical</span>";
        else severityBadge = "<span class='badge badge-safe'>Safe</span>";
        
        let tagsHtml = data.tags.map(t => `<span class="flagged-word-tag">${t}</span>`).join("");
        
        let explanationText = data.explanation;
        if (currentLanguage === "hi" && data.abuse_type !== "safe") {
            explanationText = `एआई ने इस सामग्री को '${data.abuse_type}' के रूप में पहचाना है।`;
        }
        
        analysisContent.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                <span style="font-weight:600; font-size:0.95rem;">AI Assessment:</span>
                ${severityBadge}
            </div>
            <p style="font-size:0.875rem; margin-bottom:0.5rem; color:var(--color-text-primary-dark);">${explanationText}</p>
            ${tagsHtml ? `<div style="margin-top:0.5rem;"><span style="font-size:0.8rem; color:var(--color-text-secondary-dark);">Detected Tags: </span>${tagsHtml}</div>` : ""}
            <div style="font-size:0.8rem; margin-top:0.4rem; color:var(--color-text-secondary-dark);">Confidence Rating: ${(data.confidence * 100).toFixed(1)}%</div>
        `;
        
    } catch (err) {
        console.error(err);
        analysisContent.innerHTML = "<span class='text-danger'>AI Server Analysis Unavailable. Standard submission routing active.</span>";
    }
}

// --- Submit Complaint Form ---
async function handleFormSubmit(e) {
    e.preventDefault();
    const form = e.target;
    const submitBtn = document.getElementById("submitBtn");
    
    // Validate
    const desc = document.getElementById("description").value;
    if (!desc.trim()) {
        alert("Please enter a description of the incident.");
        return;
    }
    
    submitBtn.disabled = true;
    submitBtn.innerText = translations[currentLanguage].btn_submitting;
    
    const formData = new FormData(form);
    
    try {
        const response = await fetch("/api/submit-complaint", {
            method: "POST",
            body: formData // Send as multipart form to handle file uploads
        });
        
        const result = await response.json();
        
        if (!response.ok || !result.success) {
            throw new Error(result.error || "Submission failed.");
        }
        
        // Store tracking token in LocalStorage
        localStorage.setItem("safesphere_token", result.tracking_token);
        
        // Render submission success screen
        showSuccessScreen(result);
        
    } catch (err) {
        alert("Error submitting complaint: " + err.message);
        submitBtn.disabled = false;
        submitBtn.innerText = translations[currentLanguage].btn_submit;
    }
}

function showSuccessScreen(result) {
    const portalContainer = document.getElementById("portalContainer");
    portalContainer.innerHTML = `
        <div class="glass-card" style="text-align: center; max-width: 600px; margin: 2rem auto; animation: fadeInUp 0.4s ease;">
            <div style="font-size: 3rem; margin-bottom: 1rem; color: var(--color-low);">✓</div>
            <h2 style="margin-bottom: 1rem;">Report Submitted Successfully</h2>
            <p style="color: var(--color-text-secondary-dark); margin-bottom: 1.5rem;">
                Your report has been encrypted and routed to our audit queue. Personal details have been stored using AES-256 keys.
            </p>
            
            <div style="background: rgba(255, 255, 255, 0.03); padding: 1.5rem; border-radius: 10px; border: 1px solid var(--glass-border); margin-bottom: 2rem;">
                <span style="font-size: 0.85rem; color: var(--color-text-secondary-dark); text-transform: uppercase;">Your Tracking Token</span>
                <div id="tokenCopyBox" style="font-family: monospace; font-size: 1.5rem; font-weight: 700; color: var(--color-primary); margin: 0.5rem 0; cursor: pointer;" title="Click to copy">
                    ${result.tracking_token}
                </div>
                <span style="font-size: 0.75rem; color: var(--color-text-secondary-dark);">Save this token securely. It is the only way to track progress anonymously.</span>
            </div>
            
            ${result.sla_alert ? `<div class="glass-card" style="background:rgba(255, 74, 90, 0.05); border-color:rgba(255,74,90,0.2); padding:1rem; margin-bottom:1.5rem; font-size:0.875rem; color:var(--color-critical); font-weight:500;">${result.sla_alert}</div>` : ""}
            
            <div style="display:flex; justify-content:center; gap:1rem;">
                <button class="btn btn-secondary" onclick="window.location.reload()">File Another Report</button>
                <button class="btn btn-primary" onclick="loadTrackingToken('${result.tracking_token}')">Track Progress</button>
            </div>
        </div>
    `;
    
    // Add Copy Listener
    document.getElementById("tokenCopyBox").addEventListener("click", function() {
        navigator.clipboard.writeText(this.innerText.trim());
        alert("Tracking token copied to clipboard!");
    });
}

// --- Tracking Interface Handler ---
async function handleTrackSearch(e) {
    if (e) e.preventDefault();
    const token = document.getElementById("trackingTokenInput").value.trim();
    if (!token) return;
    
    const statusBox = document.getElementById("trackingStatusBox");
    statusBox.innerHTML = "<div class='text-secondary-dark'>Searching tracking records...</div>";
    
    try {
        const response = await fetch(`/api/cases/${token}`);
        if (!response.ok) {
            if (response.status === 404) {
                statusBox.innerHTML = "<div class='text-danger'>Invalid tracking token. Case record not found. Check character spelling.</div>";
            } else {
                throw new Error("Server error");
            }
            return;
        }
        
        const caseData = await response.json();
        renderTrackingTimeline(caseData);
        
    } catch (err) {
        statusBox.innerHTML = "<div class='text-danger'>Network error fetching case status.</div>";
    }
}

function renderTrackingTimeline(caseData) {
    const statusBox = document.getElementById("trackingStatusBox");
    
    const steps = ["Submitted", "Under Review", "Resolved"];
    let currentIdx = steps.indexOf(caseData.status);
    if (currentIdx === -1) currentIdx = 1; // Default "Under Review" if dismissed or other states
    if (caseData.status === "Dismissed") currentIdx = 2; // Treat Dismissed as a completed resolution state
    
    const createdDate = new Date(caseData.created_at).toLocaleString();
    const resolvedDate = caseData.resolved_at ? new Date(caseData.resolved_at).toLocaleString() : "TBD";
    
    let statusLabel = caseData.status;
    let statusClass = "badge-safe";
    if (caseData.status === "Resolved") statusClass = "badge-low";
    else if (caseData.status === "Dismissed") {
        statusClass = "badge-safe";
        statusLabel = "Resolved (Dismissed)";
    } else if (caseData.status === "Submitted") statusClass = "badge-medium";
    
    statusBox.innerHTML = `
        <div class="glass-card" style="margin-top: 1.5rem; text-align: left; animation: fadeInUp 0.3s ease;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
                <h3>Case Summary: #${caseData.tracking_token.toUpperCase()}</h3>
                <span class="badge ${statusClass}">${statusLabel}</span>
            </div>
            
            <div class="timeline">
                <div class="timeline-progress" style="width: ${(currentIdx / (steps.length - 1)) * 100}%"></div>
                <div class="timeline-step ${currentIdx >= 0 ? 'active' : ''}">1</div>
                <div class="timeline-step ${currentIdx >= 1 ? 'active' : ''}">2</div>
                <div class="timeline-step ${currentIdx >= 2 ? 'active' : ''}">3</div>
            </div>
            <div class="timeline-labels">
                <div class="timeline-label ${currentIdx >= 0 ? 'active' : ''}">Submitted</div>
                <div class="timeline-label ${currentIdx >= 1 ? 'active' : ''}">Under Review</div>
                <div class="timeline-label ${currentIdx >= 2 ? 'active' : ''}">Resolved</div>
            </div>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 2rem; border-top: 1px solid var(--glass-border); padding-top: 1.5rem; font-size: 0.9rem;">
                <div>
                    <span style="color: var(--color-text-secondary-dark); display:block;">Reported Platform:</span>
                    <strong>${caseData.platform}</strong>
                </div>
                <div>
                    <span style="color: var(--color-text-secondary-dark); display:block;">Safety Category:</span>
                    <strong>${caseData.abuse_type}</strong>
                </div>
                <div>
                    <span style="color: var(--color-text-secondary-dark); display:block;">Submitted At:</span>
                    <strong>${createdDate}</strong>
                </div>
                <div>
                    <span style="color: var(--color-text-secondary-dark); display:block;">Resolution Date:</span>
                    <strong>${resolvedDate}</strong>
                </div>
            </div>
            
            ${caseData.status === "Resolved" ? `
            <div style="background: rgba(16, 185, 129, 0.05); border: 1px solid rgba(16,185,129,0.2); border-radius: 8px; padding: 1rem; margin-top: 1.5rem; font-size:0.875rem;">
                <strong>System Notice:</strong> This case has been resolved. The offending content has been evaluated and direct platform escalations were compiled. PII removal requests are scheduled.
            </div>` : ""}
        </div>
    `;
}

function loadTrackingToken(token) {
    switchTab("track");
    document.getElementById("trackingTokenInput").value = token;
    handleTrackSearch();
}

// --- View Tabs Switcher ---
function switchTab(tabName) {
    document.querySelectorAll(".tab-view").forEach(view => {
        view.style.display = view.id === `${tabName}View` ? "block" : "none";
    });
    
    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.toggle("active", link.getAttribute("data-tab") === tabName);
    });
}

// --- Page Initialization ---
document.addEventListener("DOMContentLoaded", () => {
    // 1. Language selector event listener
    document.querySelectorAll(".lang-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            translateUI(btn.getAttribute("data-lang"));
        });
    });
    
    // 2. Navigation switcher
    document.querySelectorAll(".nav-link").forEach(link => {
        link.addEventListener("click", (e) => {
            e.preventDefault();
            switchTab(link.getAttribute("data-tab"));
        });
    });
    
    // 3. Real-time pre-analysis binding with debouncing (500ms)
    const descArea = document.getElementById("description");
    if (descArea) {
        descArea.addEventListener("input", debounce((e) => {
            runPreAnalysis(e.target.value);
        }, 500));
    }
    
    // 4. Form Submit binding
    const complaintForm = document.getElementById("complaintForm");
    if (complaintForm) {
        complaintForm.addEventListener("submit", handleFormSubmit);
    }
    
    // 5. Tracking Submit binding
    const trackingForm = document.getElementById("trackingForm");
    if (trackingForm) {
        trackingForm.addEventListener("submit", handleTrackSearch);
    }
    
    // 6. Preload tracking token if saved in storage
    const savedToken = localStorage.getItem("safesphere_token");
    if (savedToken) {
        document.getElementById("trackingTokenInput").value = savedToken;
    }
    
    // Initialize default View & English translation
    switchTab("report");
    translateUI("en");
});
