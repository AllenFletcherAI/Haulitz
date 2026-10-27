// State
const state = {
    documents: [],
    selectedDocument: null,
    currentPage: 0,
    totalPages: 0,
    extraction: null,
    audit: null,
    quarantine: [],
    activeTab: 'documents',
    drawerOpen: false,
};

// API Clients (mock endpoints for now, expecting REST API)
const api = {
    async request(url, options = {}) {
        try {
            const response = await fetch(url, options);
            if (!response.ok) {
                let msg = `HTTP ${response.status}`;
                try {
                    const data = await response.json();
                    if (data.detail) msg = data.detail;
                } catch(e) {}
                throw new Error(msg);
            }
            // If response is json, return it. If blob, return blob.
            const contentType = response.headers.get("content-type");
            if (contentType && contentType.includes("application/json")) {
                return await response.json();
            } else {
                return await response.blob();
            }
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    uploadDocument: async (file) => {
        const formData = new FormData();
        formData.append('file', file);
        return await api.request('/api/documents/upload', {
            method: 'POST',
            body: formData
        });
    },
    
    fetchDocuments: async () => {
        return await api.request('/api/documents');
    },
    
    fetchDocument: async (id) => {
        return await api.request(`/api/documents/${id}`);
    },
    
    fetchPage: async (id, pageNum) => {
        const blob = await api.request(`/api/documents/${id}/pages/${pageNum}`);
        return URL.createObjectURL(blob);
    },
    
    processDocument: async (id) => {
        return await api.request(`/api/documents/${id}/process`, { method: 'POST' });
    },
    
    fetchQuarantine: async () => {
        return await api.request('/api/quarantine');
    },
    
    resolveQuarantine: async (id, notes, action) => {
        return await api.request(`/api/quarantine/${id}/resolve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ notes, action })
        });
    },

    fetchStats: async () => {
        return await api.request('/api/dashboard/stats');
    }
};

// DOM Elements
const els = {
    uploadZone: document.getElementById('upload-zone'),
    fileInput: document.getElementById('file-input'),
    prevPageBtn: document.getElementById('prev-page-btn'),
    nextPageBtn: document.getElementById('next-page-btn'),
    pageIndicator: document.getElementById('page-indicator'),
    pageImage: document.getElementById('page-image'),
    viewerPlaceholder: document.getElementById('viewer-placeholder'),
    
    tabs: document.querySelectorAll('.tab-btn'),
    tabPanes: document.querySelectorAll('.tab-pane'),
    
    documentsTable: document.querySelector('#documents-table tbody'),
    
    extractionPlaceholder: document.getElementById('extraction-placeholder'),
    extractionContent: document.getElementById('extraction-content'),
    
    auditPlaceholder: document.getElementById('audit-placeholder'),
    auditContent: document.getElementById('audit-content'),
    
    dispatchPlaceholder: document.getElementById('dispatch-placeholder'),
    dispatchContent: document.getElementById('dispatch-content'),
    tmsPayloadPreview: document.getElementById('tms-payload-preview'),
    dispatchBtn: document.getElementById('dispatch-btn'),
    
    drawer: document.getElementById('quarantine-drawer'),
    toggleDrawerBtn: document.getElementById('toggle-quarantine-btn'),
    closeDrawerBtn: document.getElementById('close-drawer-btn'),
    quarantineCount: document.getElementById('quarantine-count'),
    quarantineTable: document.querySelector('#quarantine-table tbody'),
    
    toastContainer: document.getElementById('toast-container'),
};

// Initialization
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    // Initial fetch, wrap in try-catch in case endpoints aren't ready
    refreshData().catch(e => showToast('Initial data load failed (API may be offline)', 'warning'));
    
    // Polling
    setInterval(refreshData, 10000);
});

async function refreshData() {
    try {
        const docs = await api.fetchDocuments();
        state.documents = docs;
        renderDocumentsTable(docs);
        
        const qEntries = await api.fetchQuarantine();
        state.quarantine = qEntries;
        renderQuarantine(qEntries);
    } catch (e) {
        console.warn('Refresh failed:', e.message);
    }
}

// Event Listeners
function setupEventListeners() {
    // Tabs
    els.tabs.forEach(tab => {
        tab.addEventListener('click', () => switchTab(tab.dataset.tab));
    });

    // Upload Zone
    els.uploadZone.addEventListener('click', () => els.fileInput.click());
    els.uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        els.uploadZone.classList.add('drag-over');
    });
    els.uploadZone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        els.uploadZone.classList.remove('drag-over');
    });
    els.uploadZone.addEventListener('drop', handleFileDrop);
    els.fileInput.addEventListener('change', handleFileSelect);

    // Page Navigation
    els.prevPageBtn.addEventListener('click', () => navigatePage(-1));
    els.nextPageBtn.addEventListener('click', () => navigatePage(1));

    // Drawer
    els.toggleDrawerBtn.addEventListener('click', toggleDrawer);
    els.closeDrawerBtn.addEventListener('click', toggleDrawer);
    
    // Dispatch
    els.dispatchBtn.addEventListener('click', handleDispatch);
}

// UI Functions
function switchTab(tabName) {
    state.activeTab = tabName;
    els.tabs.forEach(tab => {
        tab.classList.toggle('active', tab.dataset.tab === tabName);
    });
    els.tabPanes.forEach(pane => {
        pane.classList.toggle('active', pane.id === `tab-${tabName}`);
    });
}

function toggleDrawer() {
    state.drawerOpen = !state.drawerOpen;
    els.drawer.classList.toggle('open', state.drawerOpen);
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    let title = 'Info';
    if(type === 'success') title = 'Success';
    if(type === 'error') title = 'Error';
    if(type === 'warning') title = 'Warning';
    
    toast.innerHTML = `
        <div class="toast-title">${title}</div>
        <div class="toast-msg">${message}</div>
    `;
    
    els.toastContainer.appendChild(toast);
    
    // Trigger animation
    setTimeout(() => toast.classList.add('show'), 10);
    
    // Remove after 4s
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Helpers
function getConfidenceClass(score) {
    if (score == null) return 'conf-low';
    if (score >= 0.95) return 'conf-high';
    if (score >= 0.90) return 'conf-med-high';
    if (score >= 0.80) return 'conf-med';
    return 'conf-low';
}

function formatConf(score) {
    if (score == null) return 'N/A';
    return `${(score * 100).toFixed(1)}%`;
}

// Render Functions
function renderDocumentsTable(docs) {
    els.documentsTable.innerHTML = '';
    
    docs.forEach(doc => {
        const tr = document.createElement('tr');
        if (state.selectedDocument && state.selectedDocument.id === doc.id) {
            tr.classList.add('selected');
        }
        
        const confText = doc.overall_confidence ? formatConf(doc.overall_confidence) : '-';
        const confClass = doc.overall_confidence ? getConfidenceClass(doc.overall_confidence) : '';
        
        tr.innerHTML = `
            <td>${doc.id.substring(0, 8)}</td>
            <td>${doc.filename}</td>
            <td>${doc.type || '-'}</td>
            <td><span class="status-badge status-${doc.status.toLowerCase()}">${doc.status}</span></td>
            <td><span class="conf-badge ${confClass}">${confText}</span></td>
            <td>
                <button class="btn btn-small btn-info select-doc-btn" data-id="${doc.id}">View</button>
                ${doc.status === 'INGESTED' ? `<button class="btn btn-small btn-success process-doc-btn" data-id="${doc.id}">Process</button>` : ''}
            </td>
        `;
        
        els.documentsTable.appendChild(tr);
    });
    
    // Attach events
    document.querySelectorAll('.select-doc-btn').forEach(btn => {
        btn.addEventListener('click', (e) => loadDocument(e.target.dataset.id));
    });
    document.querySelectorAll('.process-doc-btn').forEach(btn => {
        btn.addEventListener('click', (e) => processDocument(e.target.dataset.id));
    });
}

function renderExtraction(data) {
    if (!data) {
        els.extractionPlaceholder.hidden = false;
        els.extractionContent.hidden = true;
        return;
    }
    
    els.extractionPlaceholder.hidden = true;
    els.extractionContent.hidden = false;
    
    let html = '<div class="extraction-grid">';
    
    const groups = {
        'Rate Confirmation': ['load_number', 'rate', 'currency', 'equipment_type'],
        'Parties': ['carrier', 'broker', 'shipper'],
        'Dates': ['pickup_date', 'delivery_date']
    };
    
    // Basic flat rendering for now. In real app, would recurse into nested objects.
    for (const [groupName, keys] of Object.entries(groups)) {
        html += `<div class="kv-group">
            <div class="kv-header">${groupName}</div>`;
            
        keys.forEach(key => {
            const field = data[key]; // Assuming data[key] = { value, confidence }
            if (field) {
                const val = typeof field.value === 'object' ? JSON.stringify(field.value) : field.value;
                html += `
                <div class="kv-row">
                    <span class="kv-key">${key.replace('_', ' ').toUpperCase()}</span>
                    <span class="kv-val">
                        ${val} 
                        <span class="conf-badge ${getConfidenceClass(field.confidence)}">${formatConf(field.confidence)}</span>
                    </span>
                </div>`;
            }
        });
        html += `</div>`;
    }
    html += '</div>';
    
    els.extractionContent.innerHTML = html;
}

function renderAudit(auditData) {
    // Stub implementation
    if (!auditData) {
        els.auditPlaceholder.hidden = false;
        els.auditContent.hidden = true;
        return;
    }
    els.auditPlaceholder.hidden = true;
    els.auditContent.hidden = false;
    
    els.auditContent.innerHTML = `<pre class="code-preview">${JSON.stringify(auditData, null, 2)}</pre>`;
}

function renderDispatch(doc) {
    if (!doc || doc.status !== 'DISPATCHED' && doc.status !== 'AUDITED') {
        els.dispatchPlaceholder.hidden = false;
        els.dispatchContent.hidden = true;
        return;
    }
    
    els.dispatchPlaceholder.hidden = true;
    els.dispatchContent.hidden = false;
    
    els.tmsPayloadPreview.textContent = JSON.stringify({
        tms_id: "TMS-10029",
        load_ref: doc.id,
        // Mock payload
        payload: {
            source_doc: doc.filename,
            timestamp: new Date().toISOString()
        }
    }, null, 2);
    
    els.dispatchBtn.disabled = doc.status === 'DISPATCHED';
    els.dispatchBtn.textContent = doc.status === 'DISPATCHED' ? 'ALREADY DISPATCHED' : 'DISPATCH TO TMS';
}

function renderQuarantine(entries) {
    els.quarantineCount.textContent = entries.length;
    if (entries.length > 0) {
        els.toggleDrawerBtn.classList.add('btn-danger');
        els.toggleDrawerBtn.classList.remove('btn-warning');
    } else {
        els.toggleDrawerBtn.classList.add('btn-warning');
        els.toggleDrawerBtn.classList.remove('btn-danger');
    }
    
    els.quarantineTable.innerHTML = '';
    
    entries.forEach(entry => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${entry.document_id.substring(0,8)}</td>
            <td>${entry.reason}</td>
            <td>${entry.violations ? entry.violations.join(', ') : '-'}</td>
            <td><input type="text" class="form-input q-notes" placeholder="Operator notes..." data-id="${entry.id}"></td>
            <td>
                <button class="btn btn-small btn-success resolve-btn" data-id="${entry.id}" data-action="approve">Approve</button>
                <button class="btn btn-small btn-danger resolve-btn" data-id="${entry.id}" data-action="reject">Reject</button>
            </td>
        `;
        els.quarantineTable.appendChild(tr);
    });
    
    document.querySelectorAll('.resolve-btn').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            const id = e.target.dataset.id;
            const action = e.target.dataset.action;
            const input = document.querySelector(`.q-notes[data-id="${id}"]`);
            const notes = input ? input.value : '';
            
            try {
                btn.disabled = true;
                await api.resolveQuarantine(id, notes, action);
                showToast(`Quarantine entry ${action}ed`, 'success');
                refreshData();
            } catch (err) {
                showToast(`Failed to resolve: ${err.message}`, 'error');
                btn.disabled = false;
            }
        });
    });
}

// Actions
async function handleFileDrop(e) {
    e.preventDefault();
    els.uploadZone.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length) await uploadFiles(files);
}

function handleFileSelect(e) {
    if (e.target.files.length) uploadFiles(e.target.files);
}

async function uploadFiles(files) {
    for (let i = 0; i < files.length; i++) {
        try {
            showToast(`Uploading ${files[i].name}...`, 'info');
            await api.uploadDocument(files[i]);
            showToast(`${files[i].name} uploaded successfully`, 'success');
        } catch (err) {
            showToast(`Failed to upload ${files[i].name}: ${err.message}`, 'error');
        }
    }
    refreshData();
}

async function loadDocument(id) {
    try {
        const doc = await api.fetchDocument(id);
        state.selectedDocument = doc;
        
        // Update selection in table
        document.querySelectorAll('#documents-table tbody tr').forEach(tr => tr.classList.remove('selected'));
        const row = document.querySelector(`.select-doc-btn[data-id="${id}"]`)?.closest('tr');
        if (row) row.classList.add('selected');
        
        // Render UI parts
        if (doc.extraction_data) renderExtraction(doc.extraction_data);
        else renderExtraction(null);
        
        if (doc.audit_data) renderAudit(doc.audit_data);
        else renderAudit(null);
        
        renderDispatch(doc);
        
        // Load first page
        state.totalPages = doc.page_count || 1;
        state.currentPage = 1;
        await updatePageViewer();
        
    } catch (err) {
        showToast(`Failed to load document: ${err.message}`, 'error');
    }
}

async function processDocument(id) {
    try {
        showToast(`Processing document ${id.substring(0,8)}...`, 'info');
        await api.processDocument(id);
        showToast('Document processed successfully', 'success');
        refreshData();
    } catch (err) {
        showToast(`Processing failed: ${err.message}`, 'error');
    }
}

async function updatePageViewer() {
    if (!state.selectedDocument) return;
    
    els.viewerPlaceholder.hidden = true;
    els.pageImage.hidden = false;
    
    els.pageIndicator.textContent = `Page ${state.currentPage} of ${state.totalPages}`;
    els.prevPageBtn.disabled = state.currentPage <= 1;
    els.nextPageBtn.disabled = state.currentPage >= state.totalPages;
    
    try {
        const url = await api.fetchPage(state.selectedDocument.id, state.currentPage);
        els.pageImage.src = url;
    } catch (err) {
        els.pageImage.alt = "Failed to load page image";
        showToast(`Failed to load page ${state.currentPage}`, 'error');
    }
}

async function navigatePage(direction) {
    const newPage = state.currentPage + direction;
    if (newPage >= 1 && newPage <= state.totalPages) {
        state.currentPage = newPage;
        await updatePageViewer();
    }
}

async function handleDispatch() {
    if (!state.selectedDocument) return;
    
    try {
        els.dispatchBtn.disabled = true;
        els.dispatchBtn.textContent = 'DISPATCHING...';
        
        // Mock dispatch call
        // await api.request(`/api/documents/${state.selectedDocument.id}/dispatch`, { method: 'POST' });
        await new Promise(resolve => setTimeout(resolve, 1000)); // Simulating delay
        
        showToast('Document dispatched to TMS successfully', 'success');
        refreshData();
    } catch (err) {
        showToast(`Dispatch failed: ${err.message}`, 'error');
        els.dispatchBtn.disabled = false;
        els.dispatchBtn.textContent = 'DISPATCH TO TMS';
    }
}
