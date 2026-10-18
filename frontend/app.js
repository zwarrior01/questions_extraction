// Q-Extract AI — HITL Wizard Frontend Logic

const API_BASE_URL = '';

function resolveMediaUrl(url) {
    if (!url) return '';
    if (url.startsWith('/static/')) {
        return API_BASE_URL + url;
    }
    return url;
}

// Utility function to escape HTML characters and prevent injection
function escapeHtml(unsafe) {
    if (unsafe === null || unsafe === undefined) return '';
    return String(unsafe)
         .replace(/&/g, "&amp;")
         .replace(/</g, "&lt;")
         .replace(/>/g, "&gt;")
         .replace(/"/g, "&quot;")
         .replace(/'/g, "&#039;");
}

// ================================================
// GLOBAL STATE
// ================================================
const wizard = {
    step: 1,
    questionFiles: [],      // File[] — original uploaded files
    keyFiles: [],           // File[] — key images (multiple)
    keyText: '',
    paperTitle: '',
    subject: '',
    modelName: 'muse-spark-1.3-contributor',
    sections: [],           // [{name, question_count}]
    pageOrder: [],          // [0, 1, 2...] — indices into questionFiles, in extraction order
    keyOrder: [],           // [0, 1, 2...] — indices into keyFiles, in extraction order
    confirmedKeyMap: {},    // {"1":"A","2":"C",...} — confirmed after Step 3
    allCollectedQuestions: [], // All questions from all pages combined
    currentPageIdx: 0,     // 0-based index into pageOrder array
    currentPageQuestions: [], // questions for the page currently being reviewed
    excludedKeys: new Set(), // Set of Q# strings that are excluded
    currentPageRawResponse: '', // Raw LLM response text for current page (for debugging)
    sessionId: null,        // UUID string for the current staging session
    batchSize: 1,           // number of pages processed per API call
    isAutomatic: true,      // auto-continue page extraction loop
};

let currentExtractedQuestions = []; // for Review tab compatibility
let savedDbQuestions = [];

// ================================================
// INIT
// ================================================
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initApiKeyHandler();
    initDropzones();
    initWizardStep1();
    initModal();
    initThemeToggle();
    loadDbQuestions();
    initGenerationStudio();
    initTaxonomyModal();
    initReviewFilterEvents();
    initSidebarToggle();
    initHeaderBatchPoller();
    loadManualReviewQueue();
    initYouTubeIngestion();
    initEmbeddingStudio();

    const refreshBtn = document.getElementById('refresh-analytics-btn');
    if (refreshBtn) refreshBtn.addEventListener('click', loadAnalytics);
    const exportAnalyticsBtn = document.getElementById('export-tokens-analytics-btn');
    if (exportAnalyticsBtn) exportAnalyticsBtn.addEventListener('click', exportTokenLogCsv);

    // View Raw LLM Response modal
    document.getElementById('view-raw-btn')?.addEventListener('click', () => {
        const pre = document.getElementById('raw-response-text');
        pre.textContent = wizard.currentPageRawResponse || '(No raw response available yet — extract a page first.)';
        document.getElementById('raw-response-modal').style.display = 'flex';
    });
    document.getElementById('close-raw-modal-btn')?.addEventListener('click', () => {
        document.getElementById('raw-response-modal').style.display = 'none';
    });
    document.getElementById('close-raw-btn')?.addEventListener('click', () => {
        document.getElementById('raw-response-modal').style.display = 'none';
    });

    // Step 4 back button
    document.getElementById('step4-back-btn')?.addEventListener('click', () => {
        const answerMode = document.getElementById('answer-mode-select').value;
        if (answerMode === 'embedded_answers') {
            goToStep(2);
        } else {
            goToStep(3);
        }
    });

    // DB Explorer filters and actions
    const dbSearchInput = document.getElementById('db-search-input');
    if (dbSearchInput) dbSearchInput.addEventListener('input', filterDbQuestions);
    
    const dbExportFilter = document.getElementById('db-export-filter');
    if (dbExportFilter) dbExportFilter.addEventListener('change', filterDbQuestions);
    
    const exportPendingBtn = document.getElementById('export-pending-btn');
    if (exportPendingBtn) exportPendingBtn.addEventListener('click', () => exportFilteredQuestions('pending'));
    
    const retryFailedBtn = document.getElementById('retry-failed-btn');
    if (retryFailedBtn) retryFailedBtn.addEventListener('click', () => exportFilteredQuestions('failed'));
});

// ================================================
// NAVIGATION
// ================================================
function initNavigation() {
    const navBtns = document.querySelectorAll('.nav-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const pageTitle = document.getElementById('page-title');
    const pageSubtitle = document.getElementById('page-subtitle');

    // Page copy lives in one place; the shell (shell.js) also reads it for breadcrumbs and the command palette.
    const titles = window.QX_PAGES || {
        'home-tab': { title: 'Overview', subtitle: 'Your question-bank pipeline at a glance' },
        'generate-tab': { title: 'Generate questions', subtitle: 'Exam-grade NEET / JEE items written from the chapter textbook' },
        'wizard-tab': { title: 'Extract from papers', subtitle: 'Pull questions from scanned papers and PDFs, with a human check at each step' },
        'review-tab': { title: 'Review queue', subtitle: 'Check rendering, read verifier feedback, fix and approve' },
        'db-tab': { title: 'Question bank', subtitle: 'Search, edit and export saved questions' },
        'analytics-tab': { title: 'Usage & cost', subtitle: 'Token usage and model performance per run' },
        'youtube-tab': { title: 'Video ingest', subtitle: 'Map lecture videos to syllabus topics' },
        'embedding-tab': { title: 'Embeddings', subtitle: 'Chunk and embed textbooks into pgvector for retrieval' },
        'settings-tab': { title: 'Settings', subtitle: 'Models per task, API keys and preferences' }
    };

    function activateTab(targetTab) {
        const targetBtn = document.querySelector(`.nav-btn[data-tab="${targetTab}"]`);
        if (!targetBtn) return;
        navBtns.forEach(b => { b.classList.remove('active'); b.removeAttribute('aria-current'); });
        tabContents.forEach(c => c.classList.remove('active'));
        targetBtn.classList.add('active');
        targetBtn.setAttribute('aria-current', 'page');
        const targetContent = document.getElementById(targetTab);
        if (targetContent) targetContent.classList.add('active');
        // Sidebar collapse is only ever meaningful on the Review & Format tab -- leaving that
        // tab (by any route: manual nav click, or one of the several programmatic tab
        // switches elsewhere that all funnel through this same function) always restores it,
        // so no other tab is ever left with a collapsed sidebar behind the user's back.
        if (targetTab !== 'review-tab') {
            document.querySelector('.sidebar')?.classList.remove('rq-sidebar-collapsed');
            updateSidebarToggleLabel(false);
        }
        if (titles[targetTab]) {
            pageTitle.textContent = titles[targetTab].title;
            pageSubtitle.textContent = titles[targetTab].subtitle;
        }
        if (targetTab === 'generate-tab') initGenerationStudio();
        if (targetTab === 'review-tab') loadManualReviewQueue();
        if (targetTab === 'db-tab') loadDbQuestions();
        if (targetTab === 'analytics-tab') loadAnalytics();
        if (targetTab === 'embedding-tab') initEmbeddingStudio();
        if (window.QXShell) window.QXShell.onTabActivated(targetTab);
    }
    window.QXActivateTab = (tab) => {
        activateTab(tab);
        const routeName = tab.replace('-tab', '');
        if (window.location.hash !== `#${routeName}`) history.replaceState(null, '', `#${routeName}`);
    };

    navBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');
            if (!targetTab) return; // plain links (e.g. Study notes) navigate on their own
            activateTab(targetTab);
            const routeName = targetTab.replace('-tab', '');
            if (window.location.hash !== `#${routeName}`) {
                window.location.hash = `#${routeName}`;
            }
        });
    });

    function handleHashRoute() {
        const hash = (window.location.hash || '').replace('#', '').toLowerCase();
        if (!hash) return;
        const mappedTab = `${hash}-tab`;
        if (titles[mappedTab]) {
            activateTab(mappedTab);
        }
    }

    window.addEventListener('hashchange', handleHashRoute);
    if (window.location.hash) {
        handleHashRoute();
    }
}

// ================================================
// SIDEBAR COLLAPSE (Review & Format tab only)
// ================================================
function updateSidebarToggleLabel(isCollapsed) {
    const icon = document.getElementById('rq-sidebar-toggle-icon');
    const label = document.getElementById('rq-sidebar-toggle-label');
    if (icon) icon.className = isCollapsed ? 'fa-solid fa-angles-right' : 'fa-solid fa-angles-left';
    if (label) label.textContent = isCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar';
}

function initSidebarToggle() {
    const btn = document.getElementById('rq-sidebar-toggle-btn');
    if (!btn) return;
    btn.addEventListener('click', () => {
        const sidebar = document.querySelector('.sidebar');
        if (!sidebar) return;
        const isNowCollapsed = sidebar.classList.toggle('rq-sidebar-collapsed');
        updateSidebarToggleLabel(isNowCollapsed);
    });
}

// ================================================
// API KEY HANDLER
// ================================================
function initApiKeyHandler() {
    const apiKeyInput = document.getElementById('api-key-input');
    const toggleBtn = document.getElementById('toggle-key-btn');
    const verifyBtn = document.getElementById('verify-key-btn');

    const savedKey = localStorage.getItem('gemini_api_key');
    if (savedKey) {
        apiKeyInput.value = savedKey;
        updateApiStatus(true, 'Cached Key Found');
    }

    toggleBtn.addEventListener('click', () => {
        const type = apiKeyInput.type === 'password' ? 'text' : 'password';
        apiKeyInput.type = type;
        toggleBtn.innerHTML = type === 'password' ? '<i class="fa-solid fa-eye"></i>' : '<i class="fa-solid fa-eye-slash"></i>';
    });

    apiKeyInput.addEventListener('input', () => {
        const val = apiKeyInput.value.trim();
        if (val) localStorage.setItem('gemini_api_key', val);
        else { localStorage.removeItem('gemini_api_key'); updateApiStatus(false, 'Key Missing'); }
    });

    verifyBtn.addEventListener('click', async () => {
        const key = apiKeyInput.value.trim();
        if (!key) { alert('Please enter a Gemini API Key first.'); return; }
        verifyBtn.disabled = true;
        verifyBtn.textContent = 'Testing...';
        try {
            const formData = new FormData();
            formData.append('api_key', key);
            const res = await fetch(API_BASE_URL + '/api/test-key', { method: 'POST', body: formData });
            const data = await res.json();
            if (res.ok && data.status === 'success') {
                updateApiStatus(true, 'Key Verified Active');
                alert('Success: Gemini API Key verified!');
            } else {
                updateApiStatus(false, 'Invalid API Key');
                alert('Error: ' + (data.detail || 'API key verification failed.'));
            }
        } catch (err) {
            updateApiStatus(false, 'Connection Failed');
            alert('Error: ' + err.message);
        } finally {
            verifyBtn.disabled = false;
            verifyBtn.textContent = 'Verify Key';
        }
    });
}

function updateApiStatus(isValid, message) {
    const apiStatus = document.getElementById('api-status');
    const dot = apiStatus.querySelector('.status-dot');
    const text = apiStatus.querySelector('.status-text');
    if (isValid) dot.classList.add('valid');
    else dot.classList.remove('valid');
    text.textContent = message;
}

// ================================================
// DROPZONES
// ================================================
function initDropzones() {
    const questionInput = document.getElementById('question-pages-input');
    const questionDropzone = document.getElementById('question-dropzone');
    const keyInput = document.getElementById('key-image-input');
    const keyDropzone = document.getElementById('key-dropzone');

    questionInput.addEventListener('change', e => {
        const files = Array.from(e.target.files);
        const pdfFile = files.find(f => f.type === 'application/pdf' || f.name.toLowerCase().endsWith('.pdf'));
        if (pdfFile) {
            handlePdfSelected(pdfFile);
        } else {
            clearSelectedPdf();
            wizard.questionFiles = [...wizard.questionFiles, ...files.filter(f => f.type.startsWith('image/'))];
            renderQuestionPreviews();
        }
    });
    setupDragEvents(questionDropzone, files => {
        const pdfFile = files.find(f => f.type === 'application/pdf' || f.name.toLowerCase().endsWith('.pdf'));
        if (pdfFile) {
            handlePdfSelected(pdfFile);
        } else {
            clearSelectedPdf();
            wizard.questionFiles = [...wizard.questionFiles, ...files.filter(f => f.type.startsWith('image/'))];
            renderQuestionPreviews();
        }
    });

    keyInput.addEventListener('change', e => {
        wizard.keyFiles = [...wizard.keyFiles, ...Array.from(e.target.files)];
        renderKeyPreviews();
    });
    setupDragEvents(keyDropzone, files => {
        wizard.keyFiles = [...wizard.keyFiles, ...files];
        renderKeyPreviews();
    });
}

function setupDragEvents(element, onDropCallback) {
    ['dragenter', 'dragover'].forEach(ev => {
        element.addEventListener(ev, e => { e.preventDefault(); element.classList.add('dragover'); }, false);
    });
    ['dragleave', 'drop'].forEach(ev => {
        element.addEventListener(ev, e => { e.preventDefault(); element.classList.remove('dragover'); }, false);
    });
    element.addEventListener('drop', e => {
        const files = Array.from(e.dataTransfer.files).filter(f => f.type.startsWith('image/') || f.type === 'application/pdf' || f.name.toLowerCase().endsWith('.pdf'));
        onDropCallback(files);
    });
}

async function handlePdfSelected(file) {
    wizard.selectedPdf = file;
    wizard.questionFiles = []; // clear images
    
    // Toggle dropzone icons
    const dropzonePdfIcon = document.getElementById('dropzone-pdf-icon');
    const dropzoneDefaultIcon = document.getElementById('dropzone-default-icon');
    if (dropzonePdfIcon) dropzonePdfIcon.style.display = 'block';
    if (dropzoneDefaultIcon) dropzoneDefaultIcon.style.display = 'none';

    // Show PDF preview card
    const container = document.getElementById('question-files-preview');
    if (container) {
        container.innerHTML = `
            <div class="pdf-preview-card" style="display: flex; align-items: center; justify-content: space-between; padding: 12px; background: rgba(255,255,255,0.05); border-radius: 6px; width: 100%; border: 1px solid var(--border-color); margin-top: 10px;">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <i class="fa-solid fa-file-pdf" style="color: var(--danger-color); font-size: 24px;"></i>
                    <div style="text-align: left;">
                        <div style="font-weight: 600; font-size: 14px;">${escapeHTML(file.name)}</div>
                        <div style="font-size: 11px; color: var(--text-muted);">${(file.size / 1024 / 1024).toFixed(2)} MB</div>
                    </div>
                </div>
                <button class="btn btn-sm btn-outline btn-danger" id="remove-pdf-btn" style="padding: 4px 8px;"><i class="fa-solid fa-trash-can"></i></button>
            </div>
        `;
        
        document.getElementById('remove-pdf-btn').addEventListener('click', () => {
            clearSelectedPdf();
        });
    }

    // Load PDF using pdf.js to get total pages
    try {
        const fileReader = new FileReader();
        fileReader.onload = async function() {
            try {
                const typedarray = new Uint8Array(this.result);
                if (typeof pdfjsLib === 'undefined') {
                    throw new Error('pdf.js library not loaded yet.');
                }
                pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
                const pdf = await pdfjsLib.getDocument({data: typedarray}).promise;
                
                const totalPages = pdf.numPages;
                wizard.pdfTotalPages = totalPages;
                
                // Show PDF options and prefill range inputs
                const pdfOptions = document.getElementById('pdf-options-container');
                if (pdfOptions) pdfOptions.style.display = 'block';
                
                const fromPageInput = document.getElementById('pdf-from-page');
                const toPageInput = document.getElementById('pdf-to-page');
                const totalLabel = document.getElementById('pdf-total-pages-label');
                
                if (fromPageInput) {
                    fromPageInput.value = 1;
                    fromPageInput.max = totalPages;
                }
                if (toPageInput) {
                    toPageInput.value = totalPages;
                    toPageInput.max = totalPages;
                }
                if (totalLabel) totalLabel.textContent = `of ${totalPages} pages`;
            } catch (err) {
                alert('Error parsing PDF: ' + err.message);
                clearSelectedPdf();
            }
        };
        fileReader.readAsArrayBuffer(file);
    } catch (err) {
        alert('FileReader error: ' + err.message);
        clearSelectedPdf();
    }
}

function clearSelectedPdf() {
    wizard.selectedPdf = null;
    wizard.pdfTotalPages = 0;
    const pdfOptions = document.getElementById('pdf-options-container');
    if (pdfOptions) pdfOptions.style.display = 'none';
    
    const container = document.getElementById('question-files-preview');
    if (container) container.innerHTML = '';
    
    // Toggle dropzone icons back
    const dropzonePdfIcon = document.getElementById('dropzone-pdf-icon');
    const dropzoneDefaultIcon = document.getElementById('dropzone-default-icon');
    if (dropzonePdfIcon) dropzonePdfIcon.style.display = 'none';
    if (dropzoneDefaultIcon) dropzoneDefaultIcon.style.display = 'block';
}

async function renderPdfPagesToImages(pdfFile, fromPage, toPage) {
    return new Promise((resolve, reject) => {
        const fileReader = new FileReader();
        fileReader.onload = async function() {
            try {
                const typedarray = new Uint8Array(this.result);
                if (typeof pdfjsLib === 'undefined') {
                    throw new Error('pdf.js library is not loaded.');
                }
                pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
                const pdf = await pdfjsLib.getDocument({data: typedarray}).promise;
                
                const renderedFiles = [];
                for (let pageNo = fromPage; pageNo <= toPage; pageNo++) {
                    const page = await pdf.getPage(pageNo);
                    const canvas = document.createElement('canvas');
                    const viewport = page.getViewport({ scale: 2.0 }); // High res for text/diagram clarity
                    canvas.width = viewport.width;
                    canvas.height = viewport.height;
                    const ctx = canvas.getContext('2d');
                    
                    // Render page to canvas context
                    await page.render({ canvasContext: ctx, viewport: viewport }).promise;
                    
                    // Convert canvas to jpeg blob
                    const blob = await new Promise(resolveBlob => canvas.toBlob(resolveBlob, 'image/jpeg', 0.95));
                    const file = new File([blob], `${pdfFile.name.replace(/\.pdf$/i, '')}_page_${pageNo}.jpg`, { type: 'image/jpeg' });
                    renderedFiles.push(file);
                }
                resolve(renderedFiles);
            } catch (err) {
                reject(err);
            }
        };
        fileReader.onerror = () => reject(fileReader.error);
        fileReader.readAsArrayBuffer(pdfFile);
    });
}

function renderQuestionPreviews() {
    const container = document.getElementById('question-files-preview');
    container.innerHTML = '';
    wizard.questionFiles.forEach((file, idx) => {
        const thumb = document.createElement('div');
        thumb.className = 'preview-thumb';
        const img = document.createElement('img');
        img.src = URL.createObjectURL(file);
        const removeBtn = document.createElement('button');
        removeBtn.className = 'remove-btn';
        removeBtn.innerHTML = '<i class="fa-solid fa-xmark"></i>';
        removeBtn.onclick = () => { wizard.questionFiles.splice(idx, 1); renderQuestionPreviews(); };
        thumb.appendChild(img);
        thumb.appendChild(removeBtn);
        container.appendChild(thumb);
    });
}

function renderKeyPreviews() {
    const container = document.getElementById('key-files-preview');
    container.innerHTML = '';
    wizard.keyFiles.forEach((file, idx) => {
        const thumb = document.createElement('div');
        thumb.className = 'preview-thumb';
        const img = document.createElement('img');
        img.src = URL.createObjectURL(file);
        const removeBtn = document.createElement('button');
        removeBtn.className = 'remove-btn';
        removeBtn.innerHTML = '<i class="fa-solid fa-xmark"></i>';
        removeBtn.onclick = () => { wizard.keyFiles.splice(idx, 1); renderKeyPreviews(); };
        thumb.appendChild(img);
        thumb.appendChild(removeBtn);
        container.appendChild(thumb);
    });
}

// ================================================
// WIZARD STEP 1 — Upload
// ================================================
function initWizardStep1() {
    // Add answer mode selector listener to hide/show key elements
    const answerModeSelect = document.getElementById('answer-mode-select');
    if (answerModeSelect) {
        // Run once on load to sync initial state
        const val = answerModeSelect.value;
        const keyImgGrp = document.getElementById('key-images-group');
        const keyTextGrp = document.getElementById('key-text-group');
        if (val === 'embedded_answers') {
            if (keyImgGrp) keyImgGrp.style.display = 'none';
            if (keyTextGrp) keyTextGrp.style.display = 'none';
        }
        
        answerModeSelect.addEventListener('change', (e) => {
            const val = e.target.value;
            const keyImgGrp = document.getElementById('key-images-group');
            const keyTextGrp = document.getElementById('key-text-group');
            if (val === 'embedded_answers') {
                if (keyImgGrp) keyImgGrp.style.display = 'none';
                if (keyTextGrp) keyTextGrp.style.display = 'none';
            } else {
                if (keyImgGrp) keyImgGrp.style.display = 'block';
                if (keyTextGrp) keyTextGrp.style.display = 'block';
            }
        });
    }

    document.getElementById('step1-next-btn').addEventListener('click', async () => {
        // If a PDF is selected, we need to render the pages
        if (wizard.selectedPdf) {
            const fromPage = parseInt(document.getElementById('pdf-from-page').value) || 1;
            const toPage = parseInt(document.getElementById('pdf-to-page').value) || 1;
            
            if (fromPage < 1 || toPage < 1 || fromPage > wizard.pdfTotalPages || toPage > wizard.pdfTotalPages) {
                alert(`Please enter a page range between 1 and ${wizard.pdfTotalPages}.`);
                return;
            }
            if (fromPage > toPage) {
                alert('From Page cannot be greater than To Page.');
                return;
            }

            const nextBtn = document.getElementById('step1-next-btn');
            const originalHTML = nextBtn.innerHTML;
            nextBtn.disabled = true;
            nextBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Rendering PDF pages...';

            try {
                // Render range pages to images
                const files = await renderPdfPagesToImages(wizard.selectedPdf, fromPage, toPage);
                if (files.length === 0) {
                    throw new Error('No pages could be rendered.');
                }
                wizard.questionFiles = files;
            } catch (err) {
                alert('PDF Rendering failed: ' + err.message);
                nextBtn.disabled = false;
                nextBtn.innerHTML = originalHTML;
                return;
            }

            nextBtn.disabled = false;
            nextBtn.innerHTML = originalHTML;
        }

        if (wizard.questionFiles.length === 0) {
            alert('Please upload at least one question page or PDF.');
            return;
        }

        wizard.paperTitle = document.getElementById('paper-title').value.trim() || 'Exam Paper';
        const subjSel = document.getElementById('export-subject-sel');
        wizard.subject = subjSel && subjSel.selectedIndex > 0 ? subjSel.options[subjSel.selectedIndex].text : '';
        wizard.modelName = document.getElementById('model-select').value;
        wizard.keyText = document.getElementById('key-text-input').value.trim();
        document.getElementById('active-model-badge').textContent = wizard.modelName;
        // Sync the Step 2 and Step 4 model dropdowns with the initial selection
        const step2Sel = document.getElementById('step2-model-select');
        if (step2Sel) step2Sel.value = wizard.modelName;
        
        const step4Sel = document.getElementById('step4-model-select');
        if (step4Sel) step4Sel.value = wizard.modelName;

        goToStep(2);
    });
    
    // Allow changing model mid-extraction in Step 2 and 4
    const syncModel = (e) => {
        wizard.modelName = e.target.value;
        const selects = ['model-select', 'step2-model-select', 'step4-model-select'];
        selects.forEach(id => {
            const sel = document.getElementById(id);
            if (sel && sel.value !== wizard.modelName) sel.value = wizard.modelName;
        });
        document.getElementById('active-model-badge').textContent = wizard.modelName;
    };

    const step2ModelSel = document.getElementById('step2-model-select');
    if (step2ModelSel) step2ModelSel.addEventListener('change', syncModel);

    const step4ModelSel = document.getElementById('step4-model-select');
    if (step4ModelSel) step4ModelSel.addEventListener('change', syncModel);
    
    // Sync API Keys across steps
    const syncApiKey = (e) => {
        const val = e.target.value;
        const inputs = ['api-key-input', 'step2-api-key-input', 'step4-api-key-input'];
        inputs.forEach(id => {
            const inp = document.getElementById(id);
            if (inp && inp.value !== val) {
                inp.value = val;
                // Trigger event so sidebar knows to test/update storage
                inp.dispatchEvent(new Event('input', { bubbles: true }));
            }
        });
    };
    
    const step2ApiKeyInp = document.getElementById('step2-api-key-input');
    if (step2ApiKeyInp) step2ApiKeyInp.addEventListener('input', syncApiKey);
    
    const step4ApiKeyInp = document.getElementById('step4-api-key-input');
    if (step4ApiKeyInp) step4ApiKeyInp.addEventListener('input', syncApiKey);
    
    // Initial sync
    const mainApiKeyInp = document.getElementById('api-key-input');
    if (mainApiKeyInp) {
        if (step2ApiKeyInp) step2ApiKeyInp.value = mainApiKeyInp.value;
        if (step4ApiKeyInp) step4ApiKeyInp.value = mainApiKeyInp.value;
    }

    // Sync Auto Extract & Batch Size settings
    const autoExtractChk = document.getElementById('auto-extract-chk');
    if (autoExtractChk) {
        wizard.isAutomatic = autoExtractChk.checked;
        autoExtractChk.addEventListener('change', (e) => {
            wizard.isAutomatic = e.target.checked;
            saveSessionState();
        });
    }

    const batchSizeSel = document.getElementById('batch-size-select');
    if (batchSizeSel) {
        wizard.batchSize = parseInt(batchSizeSel.value) || 1;
        batchSizeSel.addEventListener('change', (e) => {
            wizard.batchSize = parseInt(e.target.value) || 1;
            saveSessionState();
        });
    }

    loadSessionsList();
}

// ================================================
// WIZARD STEP 2 — Configure
// ================================================
function renderStep2() {
    // Default: one section "All Questions"
    if (wizard.sections.length === 0) {
        wizard.sections = [{ name: 'All Questions', question_count: '' }];
    }
    renderSections();

    // If a PDF is selected, we bypass the manual page sequencer drag/drop UI
    const sequencerCard = document.querySelector('.step2-sequencer-card');
    if (wizard.selectedPdf) {
        let pdfNotice = document.getElementById('step2-pdf-sequencer-notice');
        if (!pdfNotice) {
            pdfNotice = document.createElement('div');
            pdfNotice.id = 'step2-pdf-sequencer-notice';
            pdfNotice.className = 'empty-state';
            pdfNotice.style.height = '100%';
            pdfNotice.style.display = 'flex';
            pdfNotice.style.flexDirection = 'column';
            pdfNotice.style.justifyContent = 'center';
            pdfNotice.style.alignItems = 'center';
            pdfNotice.style.padding = '30px';
            pdfNotice.innerHTML = `
                <i class="fa-solid fa-file-pdf" style="font-size: 48px; color: var(--danger-color); margin-bottom: 15px;"></i>
                <h3>PDF Auto-Sequenced</h3>
                <p style="text-align: center; color: var(--text-muted); max-width: 300px; margin-top: 5px;">
                    All pages from the selected range of your PDF are automatically sequenced in continuous natural order.
                </p>
            `;
            sequencerCard.appendChild(pdfNotice);
        }
        
        // Hide standard sequencer UI
        const originalHeader = sequencerCard.querySelector('.sequencer-header');
        if (originalHeader) originalHeader.style.display = 'none';
        const originalSequencer = sequencerCard.querySelector('.page-sequencer');
        if (originalSequencer) originalSequencer.style.display = 'none';
        pdfNotice.style.display = 'flex';
    } else {
        // Show standard sequencer UI
        const pdfNotice = document.getElementById('step2-pdf-sequencer-notice');
        if (pdfNotice) pdfNotice.style.display = 'none';
        const originalHeader = sequencerCard.querySelector('.sequencer-header');
        if (originalHeader) originalHeader.style.display = 'flex';
        const originalSequencer = sequencerCard.querySelector('.page-sequencer');
        if (originalSequencer) originalSequencer.style.display = 'flex';
        
        initPageSequencer();
    }

    renderKeyOrderGrid();

    document.getElementById('add-section-btn').onclick = () => {
        wizard.sections.push({ name: '', question_count: '' });
        renderSections();
    };

    document.getElementById('step2-back-btn').onclick = () => goToStep(1);

    const nextBtn = document.getElementById('step2-next-btn');
    const answerMode = document.getElementById('answer-mode-select').value;
    if (answerMode === 'embedded_answers') {
        nextBtn.innerHTML = '<i class="fa-solid fa-bolt"></i> Start Page Extraction →';
    } else {
        nextBtn.innerHTML = '<i class="fa-solid fa-key"></i> Extract Answer Key →';
    }

    nextBtn.onclick = () => {
        collectSections();
        collectPageOrder();
        collectKeyOrder();

        const answerMode = document.getElementById('answer-mode-select').value;
        if (answerMode === 'embedded_answers') {
            // Skip Step 3 (Key Review), go straight to Step 4 (Page Extract)
            goToStep(4);
            runPageExtraction();
        } else {
            goToStep(3);
            runKeyExtraction();
        }
    };
}

function renderSections() {
    const container = document.getElementById('sections-container');
    container.innerHTML = '';
    wizard.sections.forEach((sec, idx) => {
        const row = document.createElement('div');
        row.className = 'section-row';
        row.innerHTML = `
            <input type="text" placeholder="Section name (e.g. Section A)" value="${escapeHTML(sec.name)}" data-sec-idx="${idx}" data-field="name">
            <input type="number" min="1" placeholder="# Qs" value="${sec.question_count || ''}" data-sec-idx="${idx}" data-field="question_count" title="Number of questions">
            <button class="section-remove-btn" data-rm-idx="${idx}" title="Remove section"><i class="fa-solid fa-xmark"></i></button>
        `;
        container.appendChild(row);
    });

    container.querySelectorAll('input').forEach(inp => {
        inp.addEventListener('input', () => {
            const idx = parseInt(inp.getAttribute('data-sec-idx'));
            const field = inp.getAttribute('data-field');
            wizard.sections[idx][field] = field === 'question_count' ? (parseInt(inp.value) || '') : inp.value;
            updateTotalCount();
        });
    });

    container.querySelectorAll('.section-remove-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const idx = parseInt(btn.getAttribute('data-rm-idx'));
            if (wizard.sections.length > 1) {
                wizard.sections.splice(idx, 1);
                renderSections();
            }
        });
    });

    updateTotalCount();
}

function updateTotalCount() {
    const total = wizard.sections.reduce((sum, s) => sum + (parseInt(s.question_count) || 0), 0);
    document.getElementById('total-q-count').textContent = total;
}

// ================================================
// PAGE SEQUENCER (Click-to-Assign)
// ================================================
let seqSlotAssignments = []; // null | fileIndex for each slot
let seqActiveSlot = 0;

function initPageSequencer() {
    const n = wizard.questionFiles.length;
    seqSlotAssignments = new Array(n).fill(null);
    seqActiveSlot = 0;
    renderSlotList();
    renderAvailablePhotos();
    updateSequenceStatus();

    document.getElementById('reset-sequence-btn').onclick = () => {
        seqSlotAssignments = new Array(n).fill(null);
        seqActiveSlot = 0;
        renderSlotList();
        renderAvailablePhotos();
        updateSequenceStatus();
    };
}

function renderSlotList() {
    const container = document.getElementById('page-slot-list');
    container.innerHTML = '';
    seqSlotAssignments.forEach((fileIdx, slotIdx) => {
        const div = document.createElement('div');
        const isFilled = fileIdx !== null;
        const isActive = slotIdx === seqActiveSlot;
        div.className = 'slot-item' + (isActive ? ' active' : '') + (isFilled ? ' filled' : '');

        const badge = document.createElement('div');
        badge.className = 'slot-num-badge';
        badge.textContent = `P${slotIdx + 1}`;

        const content = document.createElement('div');
        content.className = 'slot-content';

        if (isFilled) {
            const file = wizard.questionFiles[fileIdx];
            const img = document.createElement('img');
            img.className = 'slot-thumb-img';
            img.src = URL.createObjectURL(file);
            const label = document.createElement('span');
            label.className = 'slot-file-label';
            label.textContent = file.name;
            const clearBtn = document.createElement('button');
            clearBtn.className = 'slot-clear-btn';
            clearBtn.innerHTML = '<i class="fa-solid fa-xmark"></i>';
            clearBtn.title = 'Remove assignment';
            clearBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                seqSlotAssignments[slotIdx] = null;
                seqActiveSlot = slotIdx;
                renderSlotList();
                renderAvailablePhotos();
                updateSequenceStatus();
            });
            content.appendChild(img);
            content.appendChild(label);
            content.appendChild(clearBtn);
        } else {
            const hint = document.createElement('span');
            hint.className = 'slot-empty-hint';
            hint.textContent = isActive ? '← Click a photo' : 'Empty';
            content.appendChild(hint);
        }

        div.appendChild(badge);
        div.appendChild(content);

        div.addEventListener('click', () => {
            seqActiveSlot = slotIdx;
            renderSlotList();
            renderAvailablePhotos();
        });

        container.appendChild(div);
    });
}

function renderAvailablePhotos() {
    const strip = document.getElementById('available-photos-strip');
    strip.innerHTML = '';
    const assignedSet = new Set(seqSlotAssignments.filter(x => x !== null));

    wizard.questionFiles.forEach((file, fileIdx) => {
        const isAssigned = assignedSet.has(fileIdx);
        const slotNum = seqSlotAssignments.indexOf(fileIdx);

        const item = document.createElement('div');
        item.className = 'photo-strip-item' + (isAssigned ? ' assigned' : '');

        const img = document.createElement('img');
        img.src = URL.createObjectURL(file);
        img.alt = file.name;

        const name = document.createElement('span');
        name.className = 'photo-strip-name';
        name.textContent = file.name.length > 16 ? file.name.substring(0, 14) + '…' : file.name;

        if (isAssigned) {
            const overlay = document.createElement('div');
            overlay.className = 'assigned-overlay';
            const badge = document.createElement('div');
            badge.className = 'assigned-badge';
            badge.textContent = `P${slotNum + 1}`;
            item.appendChild(badge);
            item.appendChild(overlay);
        } else {
            item.addEventListener('click', () => assignPhotoToSlot(fileIdx));
        }

        item.appendChild(img);
        item.appendChild(name);
        strip.appendChild(item);
    });
}

function assignPhotoToSlot(fileIdx) {
    if (seqActiveSlot === null || seqActiveSlot < 0) return;
    // If file already assigned elsewhere, clear that slot
    seqSlotAssignments.forEach((v, i) => {
        if (v === fileIdx) seqSlotAssignments[i] = null;
    });
    seqSlotAssignments[seqActiveSlot] = fileIdx;
    // Auto-advance to next empty slot
    const nextEmpty = seqSlotAssignments.findIndex((v, i) => i > seqActiveSlot && v === null);
    if (nextEmpty !== -1) {
        seqActiveSlot = nextEmpty;
    } else {
        const anyEmpty = seqSlotAssignments.findIndex(v => v === null);
        seqActiveSlot = anyEmpty; // -1 if all filled
    }
    renderSlotList();
    renderAvailablePhotos();
    updateSequenceStatus();
}

function updateSequenceStatus() {
    const filled = seqSlotAssignments.filter(x => x !== null).length;
    const total = seqSlotAssignments.length;
    const badge = document.getElementById('sequence-status');
    if (badge) {
        badge.textContent = `${filled} / ${total} assigned`;
        badge.className = filled === total ? 'badge ok' : 'badge secondary';
    }
}

function renderKeyOrderGrid() {
    const section = document.getElementById('key-order-section');
    const grid = document.getElementById('key-order-grid');
    grid.innerHTML = '';

    if (wizard.keyFiles.length <= 1) {
        section.style.display = 'none';
        return;
    }
    section.style.display = 'block';

    wizard.keyFiles.forEach((file, idx) => {
        const div = document.createElement('div');
        div.className = 'order-thumb';
        const img = document.createElement('img');
        img.src = URL.createObjectURL(file);
        const label = document.createElement('div');
        label.className = 'order-thumb-label';
        label.textContent = file.name;
        const inp = document.createElement('input');
        inp.type = 'number';
        inp.min = '1';
        inp.max = wizard.keyFiles.length;
        inp.value = idx + 1;
        inp.setAttribute('data-key-idx', idx);
        div.appendChild(img);
        div.appendChild(label);
        div.appendChild(inp);
        grid.appendChild(div);
    });
}

function collectSections() {
    wizard.sections = wizard.sections.map(s => ({
        name: s.name || 'Section',
        question_count: parseInt(s.question_count) || 0
    }));
}

function collectPageOrder() {
    // Use sequencer assignments. Any unassigned slots are skipped.
    wizard.pageOrder = seqSlotAssignments.filter(x => x !== null);
    if (wizard.pageOrder.length === 0) {
        // Fallback: default order
        wizard.pageOrder = wizard.questionFiles.map((_, i) => i);
    }
}

function collectKeyOrder() {
    const inputs = document.querySelectorAll('#key-order-grid input[data-key-idx]');
    if (inputs.length === 0) {
        wizard.keyOrder = wizard.keyFiles.map((_, i) => i);
        return;
    }
    const pairs = [];
    inputs.forEach(inp => {
        pairs.push({ idx: parseInt(inp.getAttribute('data-key-idx')), seq: parseInt(inp.value) || 999 });
    });
    pairs.sort((a, b) => a.seq - b.seq);
    wizard.keyOrder = pairs.map(p => p.idx);
}

// ================================================
// WIZARD STEP 3 — Key Extraction & Review
// ================================================
async function testApiKey() {
    const apiKey = document.getElementById('api-key-input').value.trim();
    const modelName = document.getElementById('model-select').value;
    const statusDot = document.querySelector('#api-status .status-dot');
    const statusText = document.querySelector('#api-status .status-text');

    if (!apiKey) {
        statusDot.style.background = '#F87171';
        statusText.textContent = 'API Key is missing';
        return;
    }

    statusDot.style.background = '#FBBF24';
    statusText.textContent = 'Testing...';
    
    const formData = new FormData();
    formData.append('api_key', apiKey);
    formData.append('model_name', modelName);

    try {
        const res = await fetch(API_BASE_URL + '/api/test-key', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            statusDot.style.background = '#34D399';
            statusText.textContent = 'Valid';
        } else {
            throw new Error(data.detail || 'Invalid key');
        }
    } catch (err) {
        statusDot.style.background = '#F87171';
        statusText.textContent = 'Invalid key';
    }
}

async function runKeyExtraction() {
    const apiKey = document.getElementById('api-key-input').value.trim();
    if (!apiKey) { alert('Please enter a Gemini API Key.'); goToStep(2); return; }

    document.getElementById('key-loading').style.display = 'flex';
    document.getElementById('key-review-content').style.display = 'none';

    const formData = new FormData();
    formData.append('api_key', apiKey);
    formData.append('model_name', wizard.modelName);
    formData.append('section_config', JSON.stringify(wizard.sections));
    if (wizard.keyText) formData.append('key_text', wizard.keyText);

    // Append key images in defined order
    const orderedKeyFiles = wizard.keyOrder.map(i => wizard.keyFiles[i]).filter(Boolean);
    orderedKeyFiles.forEach(f => formData.append('key_images', f));

    // Show key image thumbs even before response
    renderKeyImageThumbs(orderedKeyFiles);

    try {
        const res = await fetch(API_BASE_URL + '/api/hitl/extract-key', { method: 'POST', body: formData });
        const data = await res.json();
        if (!res.ok || data.status !== 'success') throw new Error(data.detail || 'Key extraction failed.');

        wizard.confirmedKeyMap = data.key_map || {};
        renderKeyReviewTable(data, orderedKeyFiles);
    } catch (err) {
        alert('Key extraction error: ' + err.message);
        goToStep(2);
    } finally {
        document.getElementById('key-loading').style.display = 'none';
        document.getElementById('key-review-content').style.display = 'block';
    }
}

function renderKeyImageThumbs(files) {
    const container = document.getElementById('key-image-thumbs');
    container.innerHTML = '';
    if (!files || files.length === 0) {
        container.innerHTML = '<p style="color:var(--text-muted); font-size:13px; padding:12px;">No key images uploaded.</p>';
        return;
    }
    files.forEach(file => {
        const img = document.createElement('img');
        img.src = URL.createObjectURL(file);
        img.alt = file.name;
        container.appendChild(img);
    });
}

// ================================================
// KEY REVIEW — Section-Grouped Grid
// ================================================
let keyGridOptionStyle = '1234'; // or 'abcd'

function renderKeyReviewTable(data, keyFiles) {
    // Alias to new grid function
    renderKeyReviewGrid(data, keyFiles);
}

function renderKeyReviewGrid(data, keyFiles) {
    const keyMap = data.key_map || {};
    const totalExtracted = data.total_extracted || 0;
    const totalExpected = data.total_expected || wizard.sections.reduce((s, x) => s + (parseInt(x.question_count) || 0), 0);
    const totalMissing = totalExpected - totalExtracted;

    // Init confirmedKeyMap from extracted
    wizard.confirmedKeyMap = {};
    Object.entries(keyMap).forEach(([k, v]) => {
        const nk = k.replace(/[^\d]/g, '');
        if (nk) wizard.confirmedKeyMap[nk] = String(v).toUpperCase();
    });

    // Validation banner
    const banner = document.getElementById('key-validation-banner');
    
    // Subtract excluded keys from expected
    const excludedCount = wizard.excludedKeys ? wizard.excludedKeys.size : 0;
    const adjustedExpected = Math.max(0, totalExpected - excludedCount);
    const totalMissingAdjusted = Math.max(0, adjustedExpected - totalExtracted);
    
    if (adjustedExpected > 0 && totalExtracted !== adjustedExpected) {
        banner.style.display = 'flex';
        banner.className = 'validation-banner warn';
        banner.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i>
            <span>Key mismatch: Expected <strong>${adjustedExpected}</strong> but extracted <strong>${totalExtracted}</strong>.
            <strong>${totalMissingAdjusted}</strong> missing entries shown in red — click to fill them in.</span>`;
    } else if (adjustedExpected > 0) {
        banner.style.display = 'flex';
        banner.className = 'validation-banner ok';
        banner.innerHTML = `<i class="fa-solid fa-circle-check"></i>
            <span>Key matched: All <strong>${totalExtracted}</strong> required entries extracted correctly.</span>`;
    } else {
        banner.style.display = 'none';
    }

    document.getElementById('key-count-badge').textContent = totalExtracted;
    const missingBadge = document.getElementById('key-missing-badge');
    if (totalMissingAdjusted > 0) {
        missingBadge.style.display = 'inline-flex';
        missingBadge.textContent = `${totalMissingAdjusted} missing`;
    } else {
        missingBadge.style.display = 'none';
    }

    // Detect option style from extracted values
    const vals = Object.values(wizard.confirmedKeyMap);
    const allNums = vals.every(v => ['1','2','3','4'].includes(v));
    const allLetters = vals.every(v => ['A','B','C','D'].includes(v));
    keyGridOptionStyle = allLetters ? 'abcd' : '1234';
    document.getElementById('opts-1234').classList.toggle('active', keyGridOptionStyle === '1234');
    document.getElementById('opts-abcd').classList.toggle('active', keyGridOptionStyle === 'abcd');

    buildKeyGrid();

    // Option style toggle
    document.getElementById('opts-1234').onclick = () => {
        keyGridOptionStyle = '1234';
        document.getElementById('opts-1234').classList.add('active');
        document.getElementById('opts-abcd').classList.remove('active');
        buildKeyGrid();
    };
    document.getElementById('opts-abcd').onclick = () => {
        keyGridOptionStyle = 'abcd';
        document.getElementById('opts-abcd').classList.add('active');
        document.getElementById('opts-1234').classList.remove('active');
        buildKeyGrid();
    };

    // Search/jump to question
    document.getElementById('key-search-input').oninput = (e) => {
        const q = e.target.value.trim().replace(/[^\d]/g, '');
        if (!q) return;
        const el = document.querySelector(`[data-key-q="${q}"]`);
        if (el) {
            el.classList.add('highlighted');
            el.scrollIntoView({ behavior: 'smooth', block: 'center' });
            setTimeout(() => el.classList.remove('highlighted'), 2000);
        }
    };

    // Exclude Keys Logic
    const excludeInput = document.getElementById('exclude-keys-input');
    if (excludeInput) {
        excludeInput.oninput = (e) => {
            const val = e.target.value;
            wizard.excludedKeys = parseRangeToSet(val);
            // Re-run validation math and re-render grid
            buildKeyGrid();
        };
    }

    // Navigation
    document.getElementById('step3-back-btn').onclick = () => goToStep(2);
    document.getElementById('step3-confirm-btn').onclick = () => {
        // Remove excluded keys from confirmed map
        if (wizard.excludedKeys) {
            wizard.excludedKeys.forEach(k => {
                delete wizard.confirmedKeyMap[String(k)];
            });
        }
        wizard.currentPageIdx = 0;
        wizard.allCollectedQuestions = [];
        goToStep(4);
        runPageExtraction();
    };
}

// Helper to parse strings like "1-10, 15, 20-30" into a Set of numbers as strings
function parseRangeToSet(rangeStr) {
    const res = new Set();
    if (!rangeStr) return res;
    const parts = rangeStr.split(',');
    for (let part of parts) {
        part = part.trim();
        if (!part) continue;
        if (part.includes('-')) {
            const [start, end] = part.split('-');
            const s = parseInt(start.trim(), 10);
            const e = parseInt(end.trim(), 10);
            if (!isNaN(s) && !isNaN(e) && s <= e) {
                for (let i = s; i <= e; i++) {
                    res.add(String(i));
                }
            }
        } else {
            const n = parseInt(part, 10);
            if (!isNaN(n)) res.add(String(n));
        }
    }
    return res;
}

function buildKeyGrid() {
    const container = document.getElementById('key-sections-container');
    container.innerHTML = '';
    const opts = keyGridOptionStyle === 'abcd' ? ['A','B','C','D'] : ['1','2','3','4'];

    let qCounter = 1;
    wizard.sections.forEach((sec, secIdx) => {
        const count = parseInt(sec.question_count) || 0;
        if (count === 0) return;
        const startQ = qCounter;
        const endQ = qCounter + count - 1;

        const card = document.createElement('div');
        card.className = 'key-section-card';

        const header = document.createElement('div');
        header.className = 'key-section-header';
        header.innerHTML = `
            <h4>${escapeHTML(sec.name || `Section ${secIdx + 1}`)}</h4>
            <div class="key-section-badges">
                <span class="badge secondary" style="font-size:10px;">Q${startQ} – Q${endQ}</span>
                <span class="badge" style="font-size:10px;">${count} Qs</span>
            </div>`;
        card.appendChild(header);

        const grid = document.createElement('div');
        grid.className = 'key-answer-grid';

        for (let i = 0; i < count; i++) {
            const qNum = String(qCounter);
            const ans = wizard.confirmedKeyMap[qNum] || '';
            grid.appendChild(buildKeyQCell(qNum, ans, opts));
            qCounter++;
        }

        card.appendChild(grid);
        container.appendChild(card);
    });

    // If no sections defined, show all extracted keys
    if (wizard.sections.length === 0 || wizard.sections.every(s => !parseInt(s.question_count))) {
        const allKeys = Object.keys(wizard.confirmedKeyMap).sort((a,b) => parseInt(a)-parseInt(b));
        if (allKeys.length > 0) {
            const card = document.createElement('div');
            card.className = 'key-section-card';
            const header = document.createElement('div');
            header.className = 'key-section-header';
            header.innerHTML = `<h4>All Questions</h4><span class="badge secondary">${allKeys.length} keys</span>`;
            card.appendChild(header);
            const grid = document.createElement('div');
            grid.className = 'key-answer-grid';
            allKeys.forEach(qNum => {
                grid.appendChild(buildKeyQCell(qNum, wizard.confirmedKeyMap[qNum], opts));
            });
            card.appendChild(grid);
            container.appendChild(card);
        }
    }
}

function buildKeyQCell(qNum, selectedAns, opts) {
    const ansUp = (selectedAns || '').toUpperCase();
    const hasAns = !!ansUp && opts.includes(ansUp);

    const cell = document.createElement('div');
    const isExcluded = wizard.excludedKeys && wizard.excludedKeys.has(String(qNum));
    let cellClass = 'key-q-item';
    if (isExcluded) cellClass += ' excluded';
    else if (hasAns) cellClass += ' has-ans';
    else cellClass += ' missing-ans';
    
    cell.className = cellClass;
    cell.setAttribute('data-key-q', qNum);

    const numLabel = document.createElement('div');
    numLabel.className = 'key-q-num';
    numLabel.textContent = `Q${qNum}`;

    const optRow = document.createElement('div');
    optRow.className = 'key-opt-row';

    opts.forEach(opt => {
        const isActive = ansUp === opt;
        const btn = document.createElement('button');
        btn.className = 'key-opt-btn' + (isActive ? ' active' : '');
        btn.textContent = opt;
        btn.setAttribute('data-q', qNum);
        btn.setAttribute('data-opt', opt);
        btn.addEventListener('click', () => {
            if (isExcluded) return; // Do nothing if excluded
            
            // Deselect all in this cell
            optRow.querySelectorAll('.key-opt-btn').forEach(b => b.classList.remove('active'));
            if (wizard.confirmedKeyMap[qNum] === opt) {
                // Toggle off
                delete wizard.confirmedKeyMap[qNum];
                cell.classList.remove('has-ans');
                cell.classList.add('missing-ans');
            } else {
                btn.classList.add('active');
                wizard.confirmedKeyMap[qNum] = opt;
                cell.classList.add('has-ans');
                cell.classList.remove('missing-ans');
            }
            // Re-render the validation banner logic
            renderKeyReviewTable({key_map: wizard.confirmedKeyMap, total_extracted: Object.keys(wizard.confirmedKeyMap).length}, []);
        });
        optRow.appendChild(btn);
    });

    cell.appendChild(numLabel);
    cell.appendChild(optRow);
    return cell;
}

function buildSectionMap(sections) {
    const map = {};
    let qCounter = 1;
    sections.forEach(sec => {
        const count = parseInt(sec.question_count) || 0;
        for (let i = 0; i < count; i++) {
            map[String(qCounter++)] = sec.name;
        }
    });
    return map;
}

function updateKeyCountBadge() {
    const filled = Object.keys(wizard.confirmedKeyMap).length;
    document.getElementById('key-count-badge').textContent = filled;
    const totalExpected = wizard.sections.reduce((s, x) => s + (parseInt(x.question_count) || 0), 0);
    const missing = totalExpected - filled;
    const missingBadge = document.getElementById('key-missing-badge');
    if (missingBadge) {
        if (missing > 0) { missingBadge.style.display='inline-flex'; missingBadge.textContent=`${missing} missing`; }
        else { missingBadge.style.display='none'; }
    }
}

function updateConfirmedKeyMapFromTable() {
    // Legacy no-op: grid updates wizard.confirmedKeyMap directly via button clicks
}

// ================================================
// WIZARD STEP 4 — Page-by-Page Extraction
// ================================================
async function runPageExtraction() {
    if (wizard.retryTimer) {
        clearInterval(wizard.retryTimer);
        wizard.retryTimer = null;
    }
    
    // Hide background panel by default
    const bgPanel = document.getElementById('background-processing-panel');
    if (bgPanel) bgPanel.style.display = 'none';

    // Check if "Run on Server" is checked
    const runOnServerChk = document.getElementById('step4-run-on-server');
    const isRunOnServer = runOnServerChk ? runOnServerChk.checked : false;

    if (isRunOnServer) {
        if (wizard.sessionId) {
            try {
                const res = await fetch(API_BASE_URL + `/api/hitl/session/${wizard.sessionId}/status`);
                const json = await res.json();
                if (res.ok && json.status === 'success') {
                    const status = json.job.status;
                    if (status === 'processing') {
                        startBackgroundPolling(wizard.sessionId);
                        return;
                    } else if (status === 'completed') {
                        const qRes = await fetch(API_BASE_URL + `/api/hitl/session/${wizard.sessionId}/questions`);
                        const qJson = await qRes.json();
                        if (qRes.ok && qJson.status === 'success') {
                            wizard.allCollectedQuestions = qJson.questions || [];
                            currentExtractedQuestions = [...wizard.allCollectedQuestions];
                        }
                        showAllDonePanel();
                        return;
                    }
                }
            } catch (e) {
                console.error("Error checking background status:", e);
            }
        }
        startServerBackgroundExtraction();
        return;
    }

    const totalPages = wizard.pageOrder.length;
    const currentOrderedIdx = wizard.currentPageIdx;
    
    // Determine batch size and pages
    const batchSize = wizard.batchSize || 1;
    const batchFileIndices = [];
    const batchPageNumbers = [];
    
    for (let i = 0; i < batchSize; i++) {
        const idx = currentOrderedIdx + i;
        if (idx < totalPages) {
            batchFileIndices.push(wizard.pageOrder[idx]);
            batchPageNumbers.push(idx + 1);
        }
    }

    if (batchFileIndices.length === 0) {
        showAllDonePanel();
        return;
    }

    const pageDisplayStr = batchPageNumbers.length === 1 
        ? `Page ${batchPageNumbers[0]}` 
        : `Pages ${batchPageNumbers.join(', ')}`;

    // Reset page questions and disable confirm button until successfully loaded
    wizard.currentPageQuestions = [];
    const confirmBtn = document.getElementById('confirm-page-btn');
    if (confirmBtn) confirmBtn.disabled = true;

    // Clear current questions UI list so it doesn't show old page's questions
    const list = document.getElementById('page-questions-list');
    if (list) {
        list.innerHTML = `
            <div class="empty-state">
                <i class="fa-solid fa-spinner fa-spin"></i>
                <h3>Loading Questions</h3>
                <p>Please wait while the model extracts questions from ${pageDisplayStr}...</p>
            </div>
        `;
    }

    // Update progress UI
    updatePageProgress(batchPageNumbers[batchPageNumbers.length - 1], totalPages);

    const apiKey = document.getElementById('api-key-input').value.trim();
    if (!apiKey) { alert('Please enter a Gemini/Meta API Key.'); return; }

    document.getElementById('page-loading').style.display = 'flex';
    document.getElementById('page-extract-content').style.display = 'none';
    document.getElementById('all-done-panel').style.display = 'none';
    document.getElementById('page-loading-title').textContent = `Extracting ${pageDisplayStr} of ${totalPages}...`;
    document.getElementById('page-loading-subtitle').textContent = `AI is analyzing ${pageDisplayStr}...`;

    const formData = new FormData();
    formData.append('api_key', apiKey);
    formData.append('model_name', wizard.modelName);
    formData.append('crop_model_name', document.getElementById('step4-crop-model-select')?.value || 'gemini-3.5-flash-lite');
    formData.append('paper_title', wizard.paperTitle);
    formData.append('page_number', JSON.stringify(batchPageNumbers));
    formData.append('section_config', JSON.stringify(wizard.sections));
    formData.append('key_map', JSON.stringify(wizard.confirmedKeyMap));
    
    if (wizard.sessionId) {
        formData.append('session_id', wizard.sessionId);
    }
    
    const genExplanationCheckbox = document.getElementById('step4-generate-explanation');
    const genExplanation = genExplanationCheckbox?.checked ? 'true' : 'false';
    formData.append('generate_explanation', genExplanation);
    
    const answerMode = document.getElementById('answer-mode-select').value;
    formData.append('answer_extraction_mode', answerMode);
    
    const chapterId = document.getElementById('export-chapter-sel')?.value || '';
    formData.append('chapter_id', chapterId);
    
    batchFileIndices.forEach(idx => {
        const pageFile = wizard.questionFiles[idx];
        formData.append('page_images', pageFile);
    });

    try {
        const res = await fetch(API_BASE_URL + '/api/hitl/extract-page', { method: 'POST', body: formData });
        const data = await res.json();
        if (!res.ok || data.status !== 'success') throw new Error(data.detail || 'Extraction failed.');

        // Save raw LLM response so user can inspect it
        wizard.currentPageRawResponse = data.raw_response || '';
        const viewRawBtn = document.getElementById('view-raw-btn');
        if (viewRawBtn) viewRawBtn.style.display = 'inline-flex';

        const questionsList = data.questions || [];
        wizard.currentPageQuestions = questionsList.map(q => ({ ...q, subject: wizard.subject }));

        // Check if no printed explanation was identified on Page 1
        if (batchPageNumbers.includes(1) && genExplanation === 'false' && questionsList.length > 0) {
            const hasExplanation = questionsList.some(q => {
                if (!q.explanation) return false;
                if (typeof q.explanation === 'object') {
                    return q.explanation.summary && q.explanation.summary.trim() !== '';
                }
                return q.explanation.trim && q.explanation.trim() !== '';
            });

            if (!hasExplanation) {
                const wantAIExplanations = confirm(
                    "No printed explanations were detected on this page.\n\n" +
                    "Would you like the AI to automatically generate detailed step-by-step solutions for you?\n" +
                    "(This option will remain enabled for all remaining pages in this paper.)"
                );
                if (wantAIExplanations) {
                    if (genExplanationCheckbox) genExplanationCheckbox.checked = true;
                    // Retry page extraction with explanations enabled
                    runPageExtraction();
                    return;
                }
            }
        }

        const pageUrl = data.page_urls && data.page_urls.length > 0 ? data.page_urls[0] : '';
        renderPageExtractView(pageUrl, wizard.currentPageQuestions, batchPageNumbers[batchPageNumbers.length - 1], totalPages);
        
        // If Automatic Extraction is enabled, automatically click confirm & next
        if (wizard.isAutomatic) {
            setTimeout(() => {
                const isLast = (batchPageNumbers[batchPageNumbers.length - 1] >= totalPages);
                confirmPageAndContinue(isLast);
            }, 1000); // 1s delay for visual feedback
        }
    } catch (err) {
        console.error("Extraction failed:", err);
        document.getElementById('page-loading').style.display = 'none';
        document.getElementById('page-extract-content').style.display = 'block';
        const viewRawBtn = document.getElementById('view-raw-btn');
        if (viewRawBtn) viewRawBtn.style.display = 'none';

        // Clear existing retry timer if any
        if (wizard.retryTimer) {
            clearInterval(wizard.retryTimer);
            wizard.retryTimer = null;
        }

        const list = document.getElementById('page-questions-list');

        const showManualErrorState = (msg) => {
            if (list) {
                list.innerHTML = `
                    <div class="empty-state" style="border-color: var(--danger-color); color: var(--danger-color);">
                        <i class="fa-solid fa-circle-exclamation" style="font-size: 32px; margin-bottom: 12px;"></i>
                        <h3>Extraction Failed</h3>
                        <p>${escapeHTML(msg)}</p>
                        <p style="font-size:12px; margin-top:8px; color: var(--text-color);">Please check your API key, model selection, or server connection, then click <strong>Retry Page</strong>.</p>
                    </div>
                `;
            }
        };

        if (wizard.isAutomatic) {
            let secondsLeft = 300; // 5-minute cool down
            
            const updateRetryMessage = () => {
                if (list) {
                    list.innerHTML = `
                        <div class="empty-state" style="border-color: var(--danger-color); color: var(--danger-color); padding: 25px;">
                            <i class="fa-solid fa-clock-rotate-left" style="font-size: 36px; margin-bottom: 12px; color: var(--warning-color);"></i>
                            <h3>Extraction Cooldown (Rate Limit / Error)</h3>
                            <p>${escapeHTML(err.message)}</p>
                            <p style="font-weight: bold; margin-top: 15px; font-size: 14px;">Retrying ${pageDisplayStr} automatically in <span style="color: var(--primary-color);">${secondsLeft}s</span>...</p>
                            <div style="margin-top: 20px; display: flex; gap: 12px; justify-content: center;">
                                <button id="auto-retry-now-btn" class="btn btn-primary btn-sm" style="display: inline-flex; align-items: center; gap: 6px;">
                                    <i class="fa-solid fa-arrow-rotate-right"></i> Retry Now
                                </button>
                                <button id="auto-retry-pause-btn" class="btn btn-secondary btn-sm" style="display: inline-flex; align-items: center; gap: 6px;">
                                    <i class="fa-solid fa-pause"></i> Pause Auto-Extract
                                </button>
                            </div>
                        </div>
                    `;

                    // Bind button clicks
                    const retryBtn = document.getElementById('auto-retry-now-btn');
                    if (retryBtn) {
                        retryBtn.onclick = () => {
                            clearInterval(wizard.retryTimer);
                            wizard.retryTimer = null;
                            runPageExtraction();
                        };
                    }

                    const pauseBtn = document.getElementById('auto-retry-pause-btn');
                    if (pauseBtn) {
                        pauseBtn.onclick = () => {
                            clearInterval(wizard.retryTimer);
                            wizard.retryTimer = null;
                            wizard.isAutomatic = false;
                            showManualErrorState(err.message);
                        };
                    }
                }
            };

            updateRetryMessage();

            wizard.retryTimer = setInterval(() => {
                secondsLeft--;
                if (secondsLeft <= 0) {
                    clearInterval(wizard.retryTimer);
                    wizard.retryTimer = null;
                    runPageExtraction();
                } else {
                    updateRetryMessage();
                }
            }, 1000);

        } else {
            alert(`${pageDisplayStr} extraction error: ${err.message}`);
            showManualErrorState(err.message);
        }

        const confirmBtn = document.getElementById('confirm-page-btn');
        if (confirmBtn) confirmBtn.disabled = true;
    } finally {
        document.getElementById('page-loading').style.display = 'none';
    }
}

function updatePageProgress(current, total) {
    document.getElementById('page-progress-label').innerHTML = `Page <strong>${current}</strong> of <strong>${total}</strong>`;
    const pct = total > 0 ? Math.round((current / total) * 100) : 0;
    document.getElementById('page-progress-bar').style.width = pct + '%';
}

function renderPageExtractView(pageUrl, questions, pageNumber, totalPages) {
    const isLast = (pageNumber >= totalPages);

    document.getElementById('page-extract-content').style.display = 'block';
    document.getElementById('current-page-img').src = resolveMediaUrl(pageUrl);
    document.getElementById('page-q-count').textContent = questions.length;

    // Render questions list (compact cards)
    const list = document.getElementById('page-questions-list');
    list.innerHTML = '';
    
    if (questions.length === 0) {
        list.innerHTML = `
            <div class="empty-state">
                <i class="fa-solid fa-triangle-exclamation" style="font-size: 32px; margin-bottom: 12px;"></i>
                <h3>No Questions Found</h3>
                <p>No questions could be extracted from this page image.</p>
            </div>
        `;
    } else {
        questions.forEach((q, idx) => {
            const card = createPageMcqCard(q, idx);
            list.appendChild(card);
        });
        renderMathExpressions();
    }

    // Completion message
    const completionMsg = document.getElementById('page-completion-msg');
    if (isLast) {
        completionMsg.style.display = 'flex';
        const totalSoFar = wizard.allCollectedQuestions.length + questions.length;
        document.getElementById('total-collected-count').textContent = totalSoFar;
    } else {
        completionMsg.style.display = 'none';
    }

    // Setup and enable Confirm button
    const confirmBtn = document.getElementById('confirm-page-btn');
    if (confirmBtn) {
        confirmBtn.disabled = false;
        confirmBtn.onclick = () => confirmPageAndContinue(isLast);
    }
    document.getElementById('confirm-page-label').textContent = isLast ? 'Confirm & Finish ✓' : 'Confirm & Next Page →';

    // Retry button
    document.getElementById('retry-page-btn').onclick = runPageExtraction;
}

function createPageMcqCard(q, idx) {
    const card = document.createElement('div');
    card.className = 'page-mcq-card';

    const typeLabels = { mcq:'MCQ', tof:'True/False', mtf:'Match', subjective:'Subjective' };
    const qType = (q.question_type || 'mcq').toLowerCase();
    const typeLabel = typeLabels[qType] || 'MCQ';

    let optionsHTML = '';
    if (q.options && q.options.length > 0) {
        optionsHTML = '<div class="page-mcq-options">';
        q.options.forEach(opt => {
            const isCorrect = q.answer_key && opt.label && q.answer_key.toUpperCase() === opt.label.toUpperCase();
            optionsHTML += `<div class="page-opt-item ${isCorrect ? 'correct' : ''}">
                <span class="page-opt-label">${opt.label || ''}</span>
                <span>${escapeHTML(opt.text || '')}</span>
            </div>`;
        });
        optionsHTML += '</div>';
    }

    const keyHTML = q.answer_key
        ? `<span class="key-badge"><i class="fa-solid fa-circle-check"></i> Key: ${q.answer_key}</span>`
        : '<span class="pill" style="font-size:10px;">No Key</span>';

    const figureHTML = q.has_figure && q.figure_url
        ? `<div class="figure-container"><img src="${resolveMediaUrl(q.figure_url)}" alt="Figure" loading="lazy"></div>`
        : '';

    const explanationHTML = renderStructuredExplanation(q.explanation);

    let boundaryBadgeHTML = '';
    if (q.is_incomplete === true || q.is_incomplete === 'true') {
        boundaryBadgeHTML = `<span class="pill" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;">
            <i class="fa-solid fa-scissors"></i> Cut-off (Continues on next page)
        </span>`;
    } else if (q.is_continuation === true || q.is_continuation === 'true') {
        boundaryBadgeHTML = `<span class="pill" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;">
            <i class="fa-solid fa-link"></i> Continuation (From previous page)
        </span>`;
    }

    card.innerHTML = `
        <div class="page-mcq-header">
            <div style="display:flex; gap:6px; align-items:center;">
                <div class="q-badge" style="font-size:11px; padding:3px 8px;">Q${q.question_number || (idx+1)}</div>
                <span class="pill pill-type pill-${qType}" style="font-size:10px; padding:2px 7px;">${typeLabel}</span>
                ${boundaryBadgeHTML}
            </div>
            ${keyHTML}
            <button class="icon-btn" title="Edit" style="font-size:12px;" onclick="openPageEditModal(${idx})">
                <i class="fa-solid fa-pen-to-square"></i>
            </button>
            <button class="icon-btn" title="Crop Manually" style="font-size:12px;" onclick="openCropModal(${idx})">
                <i class="fa-solid fa-crop-simple"></i>
            </button>
            <button class="icon-btn" title="Delete" style="font-size:12px; color: var(--danger-color);" onclick="deletePageQuestion(${idx})">
                <i class="fa-solid fa-trash"></i>
            </button>
        </div>
        <div class="page-mcq-stem">${escapeHTML(q.question_text)}</div>
        ${figureHTML}
        ${optionsHTML}
        ${explanationHTML}
    `;
    return card;
}

function openPageEditModal(idx) {
    const q = wizard.currentPageQuestions[idx];
    if (!q) return;
    document.getElementById('edit-q-index').value = idx;
    document.getElementById('edit-q-source').value = 'hitl-page';
    document.getElementById('edit-q-num').value = q.question_number || '';
    document.getElementById('edit-q-type').value = q.question_type || 'mcq';
    document.getElementById('edit-q-text').value = q.question_text || '';
    const qTextPreview = document.getElementById('edit-q-text-preview');
    if (qTextPreview) {
        qTextPreview.style.display = 'block';
        qTextPreview.innerHTML = escapeHTML(q.question_text || '');
        if (typeof renderMathExpressions === 'function') renderMathExpressions();
    }
    document.getElementById('edit-q-key').value = q.answer_key || '';
    
    const explanationTextarea = document.getElementById('edit-q-explanation');
    if (q.explanation && typeof q.explanation === 'object') {
        explanationTextarea.value = JSON.stringify(q.explanation, null, 2);
    } else {
        explanationTextarea.value = q.explanation || '';
    }
    const valError = document.getElementById('explanation-validation-error');
    if (valError) valError.style.display = 'none';

    const optsContainer = document.getElementById('edit-options-container');
    optsContainer.innerHTML = '';
    
    let labelsToUse = ['A','B','C','D'];
    if (q.options && q.options.length > 0) {
        labelsToUse = q.options.map(o => o.label);
    }
    
    const keySelect = document.getElementById('edit-q-key');
    keySelect.innerHTML = '<option value="">None / Unknown</option>';
    
    labelsToUse.forEach(label => {
        // Add to key dropdown
        const optEl = document.createElement('option');
        optEl.value = label;
        optEl.textContent = label;
        keySelect.appendChild(optEl);
        
        const existing = (q.options || []).find(o => o.label && o.label.toUpperCase() === label.toUpperCase());
        const div = document.createElement('div');
        div.className = 'form-group';
        div.style.marginBottom = '8px';
        div.innerHTML = `<div style="display:flex; gap:8px; align-items:center;">
            <strong style="width:20px;">${label}:</strong>
            <input type="text" class="edit-opt-text" data-label="${label}" value="${escapeHTML(existing?.text || '')}" placeholder="Option ${label}">
        </div>`;
        optsContainer.appendChild(div);
    });
    
    document.getElementById('edit-q-key').value = q.answer_key || '';
    document.getElementById('edit-modal').style.display = 'flex';
}

function deletePageQuestion(idx) {
    if (confirm("Are you sure you want to remove this question?")) {
        const q = wizard.currentPageQuestions[idx];
        if (q && q.id) {
            fetch(API_BASE_URL + `/api/questions/${q.id}`, { method: 'DELETE' })
                .then(res => {
                    if (res.ok) console.log(`Question ${q.id} deleted from SQLite.`);
                })
                .catch(err => console.error('Error deleting question from SQLite:', err));
        }
        wizard.currentPageQuestions.splice(idx, 1);
        const pageUrl = document.getElementById('current-page-img').src;
        renderPageExtractView(pageUrl, wizard.currentPageQuestions, wizard.currentPageIdx + 1, wizard.pageOrder.length);
    }
}

function confirmPageAndContinue(isLast) {
    // Append questions that are not already in allCollectedQuestions (prevent duplicates if retrying)
    wizard.currentPageQuestions.forEach(q => {
        const exists = wizard.allCollectedQuestions.some(existing => 
            existing.id === q.id || 
            (existing.question_number === q.question_number && existing.page_number === q.page_number)
        );
        if (!exists) {
            wizard.allCollectedQuestions.push(q);
        }
    });
    currentExtractedQuestions = [...wizard.allCollectedQuestions];

    saveSessionState();

    if (isLast) {
        showAllDonePanel();
    } else {
        wizard.currentPageIdx += wizard.batchSize;
        runPageExtraction();
    }
}

function showAllDonePanel() {
    document.getElementById('page-extract-content').style.display = 'none';
    const panel = document.getElementById('all-done-panel');
    panel.style.display = 'flex';
    document.getElementById('all-done-summary').textContent =
        `${wizard.allCollectedQuestions.length} questions extracted from ${wizard.pageOrder.length} pages.`;

    document.getElementById('save-all-hitl-btn').onclick = saveAllHitlToDb;
    document.getElementById('go-review-btn').onclick = () => {
        renderReviewQuestions(wizard.allCollectedQuestions, wizard.paperTitle);
        document.querySelector('.nav-btn[data-tab="review-tab"]').click();
    };
}

async function saveAllHitlToDb() {
    if (wizard.allCollectedQuestions.length === 0) {
        alert('No questions to save.');
        return;
    }
    try {
        const res = await fetch(API_BASE_URL + '/api/save-questions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ questions: wizard.allCollectedQuestions })
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            alert(`Success! ${wizard.allCollectedQuestions.length} questions saved to database.`);
            loadDbQuestions();
            document.querySelector('.nav-btn[data-tab="db-tab"]').click();
        } else {
            alert('Error: ' + (data.detail || 'Unknown error'));
        }
    } catch (err) {
        alert('Save error: ' + err.message);
    }
}

// ================================================
// WIZARD STEP NAVIGATION
// ================================================
function goToStep(step) {
    wizard.step = step;

    // Generate session ID when leaving step 1
    if (step > 1 && !wizard.sessionId) {
        wizard.sessionId = generateUUID();
    }
    if (step > 1) {
        saveSessionState();
    }

    // Update progress indicator
    const steps = document.querySelectorAll('.wizard-step[data-step]');
    const connectors = document.querySelectorAll('.ws-connector');
    steps.forEach(s => {
        const n = parseInt(s.getAttribute('data-step'));
        s.classList.remove('active', 'done');
        if (n < step) s.classList.add('done');
        else if (n === step) s.classList.add('active');
    });
    connectors.forEach((c, i) => {
        c.classList.toggle('done', i + 1 < step);
    });

    // Show / hide step content
    [1, 2, 3, 4].forEach(n => {
        const el = document.getElementById(`wizard-step-${n}`);
        if (el) el.style.display = n === step ? '' : 'none';
    });

    // Run step-specific init
    if (step === 2) renderStep2();
}

// ================================================
// REVIEW TAB & VERIFICATION CONTROLLER
// ================================================
let currentReviewFilter = 'all';
let currentSessionFilter = 'all';
let selectedReviewQuestionIds = new Set();

function sessionFilterLabel(q) {
    if ((q.session_id || '').startsWith('exemplar_')) return `NCERT Exemplar — ${q.subject || q.session_id}`;
    const video = q.video_title || q.video_id;
    const topic = q.topic_name || q.topic_id;
    if (video && topic) return `${video} — ${topic}`;
    return q.session_id || 'Unknown Batch';
}

function populateSessionFilterOptions(allList) {
    const select = document.getElementById('filter-session-select');
    if (!select) return;

    const groups = new Map(); // session_id -> { label, count, latest }
    allList.forEach(q => {
        const sid = q.session_id || '__none__';
        if (!groups.has(sid)) {
            groups.set(sid, { label: sessionFilterLabel(q), count: 0, latest: q.created_at || '' });
        }
        const g = groups.get(sid);
        g.count += 1;
        if ((q.created_at || '') > g.latest) g.latest = q.created_at || '';
    });

    const sortedEntries = Array.from(groups.entries()).sort((a, b) => (b[1].latest || '').localeCompare(a[1].latest || ''));

    const previousValue = select.value || 'all';
    select.innerHTML = `<option value="all">All Batches (${allList.length})</option>`;
    sortedEntries.forEach(([sid, g]) => {
        const opt = document.createElement('option');
        opt.value = sid;
        opt.textContent = `${g.label} (${g.count})`;
        select.appendChild(opt);
    });

    // Preserve the active selection if it's still a valid option; otherwise reset to 'all'.
    if (previousValue !== 'all' && groups.has(previousValue)) {
        select.value = previousValue;
    } else {
        select.value = 'all';
        currentSessionFilter = 'all';
    }
}

function updateSelectedReviewCounts() {
    const selectedCount = selectedReviewQuestionIds.size;

    const countSpan = document.getElementById('selected-questions-count');
    if (countSpan) countSpan.textContent = `${selectedCount} selected`;

    const failedCountSpan = document.getElementById('selected-failed-count');
    if (failedCountSpan) failedCountSpan.textContent = selectedCount;

    // Count selected by category
    let selectedVerifiedCount = 0;
    let selectedFailedCount = 0;
    let selectedUnverifiedCount = 0;

    currentExtractedQuestions.forEach(q => {
        const qId = q.staged_id || q.id;
        if (qId && selectedReviewQuestionIds.has(qId)) {
            if (q.verified === true || q.verified === 'true') selectedVerifiedCount++;
            else if (q.verified === false || q.verified === 'false') selectedFailedCount++;
            else selectedUnverifiedCount++;
        }
    });

    const bulkApproveBtn = document.getElementById('bulk-approve-btn');
    if (bulkApproveBtn) {
        bulkApproveBtn.disabled = (selectedFailedCount + selectedUnverifiedCount) === 0;
    }

    const resendSelectedBtn = document.getElementById('resend-selected-btn');
    if (resendSelectedBtn) {
        resendSelectedBtn.disabled = (selectedFailedCount + selectedUnverifiedCount) === 0;
    }

    const bulkAutoFixBtn = document.getElementById('bulk-auto-fix-btn');
    if (bulkAutoFixBtn) {
        bulkAutoFixBtn.disabled = selectedFailedCount === 0;
    }

    const promoteSelectedBtn = document.getElementById('promote-selected-btn');
    if (promoteSelectedBtn) {
        promoteSelectedBtn.disabled = selectedVerifiedCount === 0;
    }

    const blindCheckBtn = document.getElementById('blind-check-btn');
    if (blindCheckBtn) {
        blindCheckBtn.disabled = selectedCount === 0;
    }

    const deleteSelectedBtn = document.getElementById('delete-selected-btn');
    if (deleteSelectedBtn) {
        deleteSelectedBtn.disabled = selectedCount === 0;
    }

    const relinkBtn = document.getElementById('relink-subtopics-btn');
    if (relinkBtn) {
        relinkBtn.disabled = selectedCount === 0;
    }
}

function renderReviewQuestions(questions, paperTitle) {
    const container = document.getElementById('questions-list-container');
    if (!container) return;
    
    const titleEl = document.getElementById('paper-review-title');
    if (titleEl) titleEl.textContent = paperTitle || 'Review Workspace';

    const allList = questions || [];
    const allCount = allList.length;
    const verifiedCount = allList.filter(q => q.verified === true || q.verified === 'true').length;
    const failedCount = allList.filter(q => q.verified === false || q.verified === 'false').length;
    const unverifiedCount = allList.filter(q => q.verified === null || q.verified === undefined || q.verified === 'null').length;
    const reviewCount = allList.filter(q => q.verification_data?.needs_human_review === true || q.verified === false).length;

    const filterAllCountEl = document.getElementById('filter-all-count');
    if (filterAllCountEl) filterAllCountEl.textContent = allCount;
    const filterVerifiedCountEl = document.getElementById('filter-verified-count');
    if (filterVerifiedCountEl) filterVerifiedCountEl.textContent = verifiedCount;
    const filterFailedCountEl = document.getElementById('filter-failed-count');
    if (filterFailedCountEl) filterFailedCountEl.textContent = failedCount;
    const filterUnverifiedCountEl = document.getElementById('filter-unverified-count');
    if (filterUnverifiedCountEl) filterUnverifiedCountEl.textContent = unverifiedCount;
    const filterReviewCountEl = document.getElementById('filter-review-count');
    if (filterReviewCountEl) filterReviewCountEl.textContent = reviewCount;

    populateSessionFilterOptions(allList);

    let filtered = allList;
    if (currentReviewFilter === 'verified') {
        filtered = filtered.filter(q => q.verified === true || q.verified === 'true');
    } else if (currentReviewFilter === 'failed') {
        filtered = filtered.filter(q => q.verified === false || q.verified === 'false');
    } else if (currentReviewFilter === 'unverified') {
        filtered = filtered.filter(q => q.verified === null || q.verified === undefined || q.verified === 'null');
    } else if (currentReviewFilter === 'needs_review') {
        filtered = filtered.filter(q => q.verification_data?.needs_human_review === true || q.verified === false);
    }

    if (currentSessionFilter !== 'all') {
        filtered = filtered.filter(q => (q.session_id || '__none__') === currentSessionFilter);
    }

    const countTag = document.getElementById('extracted-count-tag');
    if (countTag) countTag.textContent = `${filtered.length} of ${allCount} Questions`;
    container.innerHTML = '';

    if (filtered.length === 0) {
        container.innerHTML = `<div class="empty-state"><i class="fa-solid fa-folder-open"></i><h3>No Questions Match</h3><p>No questions found under filter "${currentReviewFilter}".</p></div>`;
        updateSelectedReviewCounts();
        return;
    }

    filtered.forEach((q, idx) => {
        const origIdx = allList.indexOf(q);
        container.appendChild(createQuestionCardHTML(q, origIdx >= 0 ? origIdx : idx, false));
    });

    const badge = document.getElementById('review-badge');
    if (badge) {
        badge.textContent = allCount;
        badge.style.display = allCount > 0 ? 'inline-block' : 'none';
    }

    renderMathExpressions();
    updateSelectedReviewCounts();
}

function updateSelectedFailedCount() {
    updateSelectedReviewCounts();
}

function createQuestionCardHTML(q, idx, isDbCard = false) {
    const card = document.createElement('div');

    // Review & Format gets its own dedicated class names (rq-*) for every element whose
    // layout/spacing this function controls, so the redesign below can never affect the
    // Database Explorer tab's cards, which keep rendering the original mcq-* classes and
    // CSS completely untouched.
    const CARD_CLS = isDbCard ? 'mcq-card' : 'rq-card';
    const HEADER_CLS = isDbCard ? 'mcq-header' : 'rq-card-header';
    const ACTIONS_CLS = isDbCard ? 'mcq-actions' : 'rq-card-actions';
    const BADGE_CLS = isDbCard ? 'q-badge' : 'rq-question-badge';
    const STEM_CLS = isDbCard ? 'q-stem' : 'rq-question-stem';
    const OPTIONS_LIST_CLS = isDbCard ? 'options-list' : 'rq-options-list';
    const OPTION_ITEM_CLS = isDbCard ? 'option-item' : 'rq-option-item';
    const OPT_LABEL_CLS = isDbCard ? 'opt-label' : 'rq-opt-label';
    const OPT_TEXT_CLS = isDbCard ? 'opt-text' : 'rq-opt-text';

    card.className = CARD_CLS;

    const typeLabels = { mcq:'MCQ', mcq_multi:'MCQ (Multi-correct)', tof:'True/False', mtf:'Match Following', theory:'Theory/Subjective', subjective:'Subjective', fib:'Numerical / Fill-in' };
    const qTypeStr = (q.question_type || 'mcq').toLowerCase();
    const typeBadge = `<span class="pill pill-type pill-${qTypeStr}">${typeLabels[qTypeStr] || 'MCQ'}</span>`;

    // Verification Status Badge & Active Batch Visibility
    let verificationBadgeHTML = '';
    const vdata = q.verification_data || {};
    const isVerified = q.verified === true || q.verified === 'true';
    const needsReview = vdata.needs_human_review === true || vdata.needs_human_review === 'true';
    const isFailed = q.verified === false || q.verified === 'false';
    const isInBatch = Boolean(q.verification_batch_id);
    const isPromoted = vdata.promoted_to_production === true || vdata.promoted_to_production === 'true';

    if (isPromoted) {
        verificationBadgeHTML = `<span class="pill" style="background: rgba(217, 119, 6, 0.15); color: #D97706; border: 1px solid rgba(217, 119, 6, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;"><i class="fa-solid fa-rocket"></i> Promoted to Production</span>`;
    } else if (isVerified) {
        verificationBadgeHTML = `<span class="pill" style="background: rgba(16, 185, 129, 0.15); color: #10B981; border: 1px solid rgba(16, 185, 129, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;"><i class="fa-solid fa-circle-check"></i> Verified Valid</span>`;
    } else if (needsReview) {
        verificationBadgeHTML = `<span class="pill" style="background: rgba(239, 68, 68, 0.15); color: #EF4444; border: 1px solid rgba(239, 68, 68, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;"><i class="fa-solid fa-triangle-exclamation"></i> Needs Human Review</span>`;
    } else if (isFailed) {
        verificationBadgeHTML = `<span class="pill" style="background: rgba(239, 68, 68, 0.15); color: #EF4444; border: 1px solid rgba(239, 68, 68, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;"><i class="fa-solid fa-circle-xmark"></i> Verification Failed</span>`;
    } else if (isInBatch) {
        verificationBadgeHTML = `<span class="pill" style="background: rgba(6, 182, 212, 0.15); color: #06B6D4; border: 1px solid rgba(6, 182, 212, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;" title="Batch ID: ${escapeHTML(q.verification_batch_id)}"><i class="fa-solid fa-clock"></i> In Verification Batch</span><span style="font-size: 11px; color: #06B6D4; margin-left: 6px; font-style: italic;">In batch — awaiting Gemini verification.</span>`;
    } else {
        verificationBadgeHTML = `<span class="pill" style="background: rgba(148, 163, 184, 0.15); color: #94A3B8; border: 1px solid rgba(148, 163, 184, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;"><i class="fa-solid fa-hourglass-half"></i> Unverified</span>`;
    }

    // Verifier Remarks Alert Banner
    let verificationBannerHTML = '';
    if ((needsReview || isFailed) && vdata.remarks) {
        verificationBannerHTML = `
            <div class="verification-alert-banner banner-danger" style="margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: 700; display: flex; align-items: center; gap: 6px;">
                        <i class="fa-solid fa-robot"></i> Verifier Remarks:
                    </span>
                    <span style="font-size: 10px; opacity: 0.85;">Attempts: ${vdata.regeneration_attempts || 0}</span>
                </div>
                <div style="font-size: 11px; white-space: pre-wrap; margin-top: 3px;">${escapeHTML(vdata.remarks)}</div>
            </div>
        `;
    }

    // Verification History Accordion
    let verificationHistoryHTML = '';
    if (vdata.history && vdata.history.length > 0) {
        let historyItems = '';
        vdata.history.forEach((h, hIdx) => {
            const hVerdict = h.verdict || h.action || h.status || 'failed';
            const isApprove = hVerdict === 'approved_by_human' || hVerdict === 'verified_true' || h.verified === true;
            const isHumanResend = hVerdict === 'human_initiated_resend' || h.action === 'human_initiated_resend';
            const color = isApprove ? '#10B981' : (isHumanResend ? '#6366F1' : '#EF4444');
            const icon = isApprove ? 'fa-circle-check' : (isHumanResend ? 'fa-arrows-rotate' : 'fa-circle-xmark');
            const dateStr = h.timestamp ? new Date(h.timestamp).toLocaleTimeString() : `Attempt #${h.attempt || (hIdx+1)}`;

            historyItems += `
                <div class="history-step-item">
                    <div class="history-step-header" style="color: ${color};">
                        <span><i class="fa-solid ${icon}"></i> ${escapeHTML(hVerdict.toUpperCase())}</span>
                        <span style="color: var(--text-muted); font-size: 10px;">${dateStr}</span>
                    </div>
                    ${h.fix_prompt ? `<div style="font-size: 10px; color: var(--primary); margin-top: 2px;">Fix Guidance: ${escapeHTML(h.fix_prompt)}</div>` : ''}
                    ${h.remarks ? `<div class="history-step-remarks">${escapeHTML(h.remarks)}</div>` : ''}
                    ${h.scratchpad_excerpt ? `<div style="font-size: 9px; color: var(--text-muted); margin-top: 2px; font-style: italic;">Scratchpad: ${escapeHTML(h.scratchpad_excerpt)}</div>` : ''}
                </div>
            `;
        });

        verificationHistoryHTML = `
            <details class="verification-history-details">
                <summary class="verification-history-summary">
                    <i class="fa-solid fa-clock-rotate-left"></i> Attempt History (${vdata.history.length})
                </summary>
                <div class="history-timeline">
                    ${historyItems}
                </div>
            </details>
        `;
    }

    let figureHTML = '';
    if (q.has_figure && q.figure_url) {
        figureHTML = `<div class="figure-container"><span class="fig-caption"><i class="fa-solid fa-crop-simple"></i> Cropped Figure</span><img src="${resolveMediaUrl(q.figure_url)}" alt="Diagram" loading="lazy"></div>`;
    }

    let optionsHTML = '';
    if (q.options && q.options.length > 0) {
        optionsHTML = `<div class="${OPTIONS_LIST_CLS}">`;
        q.options.forEach(opt => {
            const keyLetters = String(q.answer_key || '').toUpperCase().split(/[\s,]+/).filter(Boolean);
            const isCorrect = Boolean(opt.label) && keyLetters.includes(String(opt.label).trim().toUpperCase());
            optionsHTML += `<div class="${OPTION_ITEM_CLS} ${isCorrect ? 'correct' : ''}">
                <span class="${OPT_LABEL_CLS}">${opt.label || ''}</span>
                <span class="${OPT_TEXT_CLS}">${escapeHTML(opt.text || '')}</span>
            </div>`;
        });
        optionsHTML += '</div>';
    }
    const innerQD = q.question_data || {};
    if (qTypeStr === 'fib' && Array.isArray(innerQD.blanks)) {
        // Numerical-value / fill-in items: show each blank's key, unit, tolerance and word bank
        optionsHTML = `<div class="${OPTIONS_LIST_CLS}">` + innerQD.blanks.map(b => `
            <div class="${OPTION_ITEM_CLS} correct">
                <span class="${OPT_LABEL_CLS}">[${escapeHTML(String(b.id ?? ''))}]</span>
                <span class="${OPT_TEXT_CLS}">${escapeHTML(String(b.correct ?? ''))} ${escapeHTML(b.unit || '')}${b.tolerance != null && b.tolerance !== '' ? ` <small>(± ${escapeHTML(String(b.tolerance))})</small>` : ''}${Array.isArray(b.word_bank) && b.word_bank.length ? ` <small style="color: var(--text-muted);">· word bank: ${b.word_bank.map(w => escapeHTML(String(w))).join(', ')}</small>` : ''}</span>
            </div>`).join('') + '</div>';
    } else if (qTypeStr === 'mtf' && Array.isArray(innerQD.left_column) && !optionsHTML) {
        const colRows = (col) => col.map(r => `<div><strong>${escapeHTML(String(r.id ?? ''))}.</strong> ${escapeHTML(r.text || '')}</div>`).join('');
        optionsHTML = `<div class="${OPTIONS_LIST_CLS}" style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
            <div><em>Column I</em>${colRows(innerQD.left_column)}</div><div><em>Column II</em>${colRows(innerQD.right_column || [])}</div></div>`
            + (Array.isArray(innerQD.options) ? `<div class="${OPTIONS_LIST_CLS}">` + innerQD.options.map((o, i) =>
                `<div class="${OPTION_ITEM_CLS} ${o === innerQD.correct_answer ? 'correct' : ''}"><span class="${OPT_LABEL_CLS}">${'ABCD'[i] || ''}</span><span class="${OPT_TEXT_CLS}">${escapeHTML(o)}</span></div>`).join('') + '</div>' : '');
    }
    const formatLabels = { statement_set: 'Statement set', assertion_reason: 'Assertion-Reason', case_based: 'Case-based', numerical: 'Numerical value' };
    if (formatLabels[q.format]) {
        optionsHTML = `<span class="pill" style="font-size:10px;margin-bottom:6px;display:inline-block;">${formatLabels[q.format]}${q.case_group_id ? ' · ' + escapeHTML(q.case_group_id) : ''}</span>` + optionsHTML;
    }
    const keyHTML = q.answer_key
        ? `<span class="key-badge"><i class="fa-solid fa-circle-check"></i> Key: ${q.answer_key}</span>`
        : '<span class="pill">No Key Set</span>';
    const explanationHTML = renderStructuredExplanation(q.explanation);
    let exportBadgeHTML = '';
    let exportErrorHTML = '';
    if (isDbCard) {
        const status = q.export_status || 'pending';
        let statusStyle = '';
        let icon = '';
        let label = '';
        
        if (status === 'exported') {
            statusStyle = 'background: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.3);';
            icon = '<i class="fa-solid fa-circle-check"></i>';
            label = 'Exported';
        } else if (status === 'failed') {
            statusStyle = 'background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3);';
            icon = '<i class="fa-solid fa-triangle-exclamation"></i>';
            label = 'Failed';
        } else {
            statusStyle = 'background: rgba(99, 102, 241, 0.15); color: #6366f1; border: 1px solid rgba(99, 102, 241, 0.3);';
            icon = '<i class="fa-solid fa-clock"></i>';
            label = 'Pending';
        }
        
        exportBadgeHTML = `<span class="pill" style="${statusStyle} font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;" title="${status === 'failed' ? escapeHTML(q.export_error || 'Unknown error') : ''}">
            ${icon} ${label}
        </span>`;
        
        if (status === 'failed') {
            exportErrorHTML = `<div style="margin-top: 10px; padding: 8px; border-radius: 4px; background: rgba(239, 68, 68, 0.08); border-left: 3px solid #ef4444; font-size: 11px; color: #ef4444;">
                <strong><i class="fa-solid fa-circle-exclamation"></i> Export Error:</strong>
                <span style="font-family: monospace; white-space: pre-wrap; line-height: 1.3; display: block; margin-top: 3px; font-size: 10px;">${escapeHTML(q.export_error || 'Connection failed')}</span>
            </div>`;
        }
    }

    const quickApproveBtnHTML = (!isDbCard && (needsReview || isFailed || !isVerified))
        ? `<button class="icon-btn approve-q-btn" data-index="${idx}" title="Approve & Mark Verified" style="color: #10B981;"><i class="fa-solid fa-circle-check"></i></button>`
        : '';

    const actionsHTML = isDbCard
        ? `<button class="icon-btn edit-db-q-btn" data-index="${idx}" title="Edit"><i class="fa-solid fa-pen-to-square"></i></button>
           <button class="icon-btn delete-db-q-btn" data-id="${q.id}" title="Delete"><i class="fa-solid fa-trash"></i></button>`
        : `${quickApproveBtnHTML}
           <button class="icon-btn edit-q-btn" data-index="${idx}" title="Edit"><i class="fa-solid fa-pen-to-square"></i></button>
           <button class="icon-btn remove-review-q-btn" data-index="${idx}" title="Remove"><i class="fa-solid fa-xmark"></i></button>`;

    let boundaryBadgeHTML = '';
    if (q.is_incomplete === true || q.is_incomplete === 'true') {
        boundaryBadgeHTML = `<span class="pill" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;">
            <i class="fa-solid fa-scissors"></i> Cut-off (Continues on next page)
        </span>`;
    } else if (q.is_continuation === true || q.is_continuation === 'true') {
        boundaryBadgeHTML = `<span class="pill" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.3); font-size: 10px; padding: 2px 7px; display: inline-flex; align-items: center; gap: 4px; border-radius: 4px;">
            <i class="fa-solid fa-link"></i> Continuation (From previous page)
        </span>`;
    }

    let taxonomyBadgeHTML = '';
    if (!isDbCard) {
        if (q.subtopic_name) {
            const title = q.subtopic_topic_name ? `${q.subtopic_topic_name} › ${q.subtopic_name}` : q.subtopic_name;
            taxonomyBadgeHTML = `<span class="pill pill-subtopic" title="${escapeHTML(title)}"><i class="fa-solid fa-diagram-project"></i> ${escapeHTML(q.subtopic_name)}</span>`;
        } else if (q.subtopic_id) {
            taxonomyBadgeHTML = `<span class="pill pill-subtopic" title="${escapeHTML(q.subtopic_id)}"><i class="fa-solid fa-diagram-project"></i> Subtopic linked</span>`;
        } else {
            taxonomyBadgeHTML = `<span class="pill pill-unlinked" title="Select and use 'Link subtopics'"><i class="fa-solid fa-link-slash"></i> No subtopic</span>`;
        }
        if (q.source_kind === 'ncert_exemplar') {
            taxonomyBadgeHTML += `<span class="pill pill-exemplar"><i class="fa-solid fa-book"></i> NCERT Exemplar</span>`;
        }
    }

    // Item-writing engine metadata: declared difficulty, remaining rigor flags, and the design plan.
    let qualityBadgeHTML = '';
    let designHTML = '';
    if (!isDbCard) {
        const lvl = parseInt(q.difficulty_level, 10);
        if (lvl >= 1 && lvl <= 5) {
            qualityBadgeHTML += `<span class="badge secondary" title="Difficulty (rigor ladder level)">L${lvl}</span>`;
        }
        const flags = Array.isArray(q.quality_flags) ? q.quality_flags : [];
        if (flags.length) {
            qualityBadgeHTML += `<span class="badge warn" title="${escapeHTML(flags.join('\n'))}"><i class="fa-solid fa-triangle-exclamation"></i> ${flags.length} rigor flag${flags.length > 1 ? 's' : ''}</span>`;
        }
        const d = q.design && typeof q.design === 'object' ? q.design : null;
        if (d) {
            const concepts = Array.isArray(d.concepts) ? d.concepts.join(', ') : '';
            const traps = Array.isArray(d.traps) ? d.traps : [];
            designHTML = `<div class="q-design"><b>Design:</b> ${escapeHTML(d.archetype || 'item')}${d.steps ? ` · ${escapeHTML(String(d.steps))} step(s)` : ''}${concepts ? ` · <b>Concepts:</b> ${escapeHTML(concepts)}` : ''}
                ${traps.length ? `<div style="margin-top:4px"><b>Distractor traps:</b> ${traps.map(t => escapeHTML(t)).join(' · ')}</div>` : ''}
                ${flags.length ? `<div class="q-flags">${flags.map(f => `<span class="badge warn">${escapeHTML(f)}</span>`).join('')}</div>` : ''}</div>`;
        }
    }

    const importNotesHTML = (!isDbCard && Array.isArray(q.import_notes) && q.import_notes.length)
        ? `<div class="verification-alert-banner" style="margin-bottom: 12px;"><strong><i class="fa-solid fa-circle-info"></i> Import notes:</strong><ul style="margin: 4px 0 0 18px; font-size: 11px;">${q.import_notes.map(n => `<li>${escapeHTML(n)}</li>`).join('')}</ul></div>`
        : '';

    const qId = q.staged_id || q.id || '';
    let checkboxHTML = '';
    if (!isDbCard) {
        if (isInBatch) {
            checkboxHTML = `<input type="checkbox" class="q-select-checkbox" data-id="${qId}" data-index="${idx}" disabled style="width: 16px; height: 16px; margin-right: 4px; opacity: 0.4; cursor: not-allowed;" title="Question is already in an active verification batch">`;
        } else {
            const isChecked = selectedReviewQuestionIds.has(qId);
            checkboxHTML = `<input type="checkbox" class="q-select-checkbox" data-id="${qId}" data-index="${idx}" data-failed="${(isFailed || needsReview) ? 'true' : 'false'}" data-verified="${isVerified ? 'true' : 'false'}" ${isChecked ? 'checked' : ''} style="width: 16px; height: 16px; cursor: pointer; accent-color: #6366F1; margin-right: 4px;" title="Select question for bulk actions">`;
        }
    }

    const headerInnerHTML = `
        <div style="display:flex; gap:8px; align-items:center; flex-wrap: wrap;">
            ${checkboxHTML}
            <div class="${BADGE_CLS}">Question ${q.question_number || (idx+1)}</div>
            ${typeBadge}
            ${verificationBadgeHTML}
            ${taxonomyBadgeHTML}
            ${qualityBadgeHTML}
            ${boundaryBadgeHTML}
            ${exportBadgeHTML}
        </div>
        ${keyHTML}
        <div class="${ACTIONS_CLS}">${actionsHTML}</div>
        ${!isDbCard ? '<i class="fa-solid fa-chevron-down rq-chevron"></i>' : ''}
    `;

    const bodyInnerHTML = `
        ${verificationBannerHTML}
        ${importNotesHTML}
        <div class="${STEM_CLS}">${escapeHTML(q.question_text)}</div>
        ${figureHTML}${optionsHTML}${designHTML}${explanationHTML}
        ${verificationHistoryHTML}
        ${exportErrorHTML}
    `;

    // Review & Format tab: collapsed-by-default <details>/<summary> card with its own
    // dedicated rq-* classes (redesigned layout, doesn't affect Database Explorer's mcq-*
    // cards below, which keep the original always-expanded plain-div layout).
    card.innerHTML = isDbCard
        ? `<div class="${HEADER_CLS}">${headerInnerHTML}</div>${bodyInnerHTML}`
        : `<details class="rq-details">
               <summary class="${HEADER_CLS}">${headerInnerHTML}</summary>
               <div class="rq-card-body">${bodyInnerHTML}</div>
           </details>`;

    if (!isDbCard) {
        // Clicking the checkbox or any header action button must not also toggle the
        // <details> open/closed state -- both live inside <summary>, whose native click
        // handling would otherwise treat any click on them as "toggle the disclosure."
        card.querySelectorAll(`summary.${HEADER_CLS} input, summary.${HEADER_CLS} button`).forEach(el => {
            el.addEventListener('click', (e) => e.stopPropagation());
        });
    }

    if (!isDbCard) {
        const cb = card.querySelector('.q-select-checkbox');
        if (cb && !cb.disabled) {
            cb.addEventListener('change', () => {
                const targetId = cb.getAttribute('data-id');
                if (targetId) {
                    if (cb.checked) {
                        selectedReviewQuestionIds.add(targetId);
                    } else {
                        selectedReviewQuestionIds.delete(targetId);
                    }
                }
                updateSelectedReviewCounts();
            });
        }
        card.querySelector('.approve-q-btn')?.addEventListener('click', () => quickApproveQuestion(idx));
        card.querySelector('.edit-q-btn')?.addEventListener('click', () => openEditModal(idx));
        card.querySelector('.remove-review-q-btn')?.addEventListener('click', () => {
            if (!confirm('Are you sure you want to remove this question?')) return;
            const targetId = q.staged_id || q.id;
            if (targetId) selectedReviewQuestionIds.delete(targetId);
            currentExtractedQuestions.splice(idx, 1);
            if (wizard && wizard.allCollectedQuestions) {
                wizard.allCollectedQuestions.splice(idx, 1);
            }
            renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
        });
    } else {
        card.querySelector('.edit-db-q-btn')?.addEventListener('click', () => openEditModal(idx, 'db'));
        card.querySelector('.delete-db-q-btn')?.addEventListener('click', () => deleteDbQuestion(q.id));
    }
    return card;
}

// ================================================
// MODAL & APPROVAL CONTROLLER
// ================================================
function initModal() {
    const modal = document.getElementById('edit-modal');
    document.getElementById('close-modal-btn').onclick = () => modal.style.display = 'none';
    document.getElementById('cancel-modal-btn').onclick = () => modal.style.display = 'none';

    // Live preview for LaTeX
    const qTextInput = document.getElementById('edit-q-text');
    const qTextPreview = document.getElementById('edit-q-text-preview');
    
    let debounceTimer;
    qTextInput.addEventListener('input', () => {
        qTextPreview.style.display = 'block';
        qTextPreview.innerHTML = escapeHTML(qTextInput.value);
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            if (typeof renderMathExpressions === 'function') {
                renderMathExpressions();
            }
        }, 500);
    });

    document.getElementById('fix-latex-btn').onclick = async (e) => {
        const btn = e.target.closest('button');
        const originalHtml = btn.innerHTML;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Fixing...';
        btn.disabled = true;

        try {
            const qText = qTextInput.value;
            const optInputs = Array.from(document.querySelectorAll('.edit-opt-text'));
            const options = optInputs.map(input => ({
                label: input.getAttribute('data-label'),
                text: input.value
            }));

            const modelName = document.getElementById('fix-latex-model').value;
            let apiKey = document.getElementById('step4-api-key-input').value;

            const res = await fetch(API_BASE_URL + '/api/hitl/fix-latex', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    question_text: qText,
                    options: options,
                    model_name: modelName,
                    api_key: apiKey
                })
            });
            const data = await res.json();
            
            if (data.status === 'success') {
                qTextInput.value = data.question_text || '';
                qTextInput.dispatchEvent(new Event('input')); // trigger live preview

                data.options.forEach((opt, idx) => {
                    if (optInputs[idx]) {
                        optInputs[idx].value = opt.text || '';
                    }
                });
                alert('LaTeX fixed successfully!');
            } else {
                alert('Failed to fix LaTeX: ' + data.detail);
            }
        } catch (err) {
            console.error(err);
            alert('Error fixing LaTeX: ' + err.message);
        } finally {
            btn.innerHTML = originalHtml;
            btn.disabled = false;
        }
    };

    document.getElementById('btn-format-explanation').onclick = handleFormatExplanation;
    document.getElementById('btn-generate-ai-explanation').onclick = handleGenerateAIExplanation;

    document.getElementById('save-modal-btn').onclick = () => {
        const idx = parseInt(document.getElementById('edit-q-index').value);
        const source = document.getElementById('edit-q-source').value;

        const targetList = source === 'hitl-page' ? wizard.currentPageQuestions : (source === 'db' ? savedDbQuestions : currentExtractedQuestions);
        if (isNaN(idx) || !targetList[idx]) return;

        const q = targetList[idx];
        
        // Explanation JSON Validation
        const explanationVal = document.getElementById('edit-q-explanation').value.trim();
        if (explanationVal.startsWith('{') && explanationVal.endsWith('}')) {
            try {
                q.explanation = JSON.parse(explanationVal);
                const valError = document.getElementById('explanation-validation-error');
                if (valError) valError.style.display = 'none';
            } catch (e) {
                const valError = document.getElementById('explanation-validation-error');
                if (valError) {
                    valError.textContent = `Invalid JSON: ${e.message}`;
                    valError.style.display = 'block';
                }
                alert(`The explanation appears to be JSON but has invalid syntax: ${e.message}`);
                return; // block save
            }
        } else {
            q.explanation = explanationVal;
            const valError = document.getElementById('explanation-validation-error');
            if (valError) valError.style.display = 'none';
        }

        q.question_number = document.getElementById('edit-q-num').value.trim();
        q.question_type = document.getElementById('edit-q-type').value;
        q.question_text = document.getElementById('edit-q-text').value.trim();
        q.answer_key = document.getElementById('edit-q-key').value;

        const optInputs = document.querySelectorAll('.edit-opt-text');
        q.options = [];
        optInputs.forEach(input => {
            const label = input.getAttribute('data-label');
            const text = input.value.trim();
            if (label && text) q.options.push({ label, text });
        });

        modal.style.display = 'none';

        // Sync change to backend if the question has a staged_id or id
        const stagedId = q.staged_id || q.id;
        if (stagedId) {
            fetch(API_BASE_URL + `/api/generation/staged-questions/${stagedId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    question_text: q.question_text,
                    options: q.options,
                    answer_key: q.answer_key,
                    explanation: q.explanation,
                    question_type: q.question_type,
                    question_number: q.question_number
                })
            }).then(async res => {
                if (res.ok) {
                    showToast(`Question ${q.question_number} updated in Supabase.`, 'success');
                }
            }).catch(err => console.error('Staged update error:', err));
        }

        if (source === 'hitl-page') {
            renderPageExtractView(
                document.getElementById('current-page-img').src,
                wizard.currentPageQuestions,
                wizard.currentPageIdx + 1,
                wizard.pageOrder.length
            );
        } else if (source === 'db') {
            renderDbQuestions(savedDbQuestions);
        } else {
            renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
        }
    };

    // Save & Approve Action Handler
    const saveApproveBtn = document.getElementById('save-approve-modal-btn');
    if (saveApproveBtn) {
        saveApproveBtn.onclick = async () => {
            const idx = parseInt(document.getElementById('edit-q-index').value);
            const source = document.getElementById('edit-q-source').value;
            const targetList = source === 'hitl-page' ? wizard.currentPageQuestions : (source === 'db' ? savedDbQuestions : currentExtractedQuestions);
            if (isNaN(idx) || !targetList[idx]) return;

            const q = targetList[idx];

            const explanationVal = document.getElementById('edit-q-explanation').value.trim();
            if (explanationVal.startsWith('{') && explanationVal.endsWith('}')) {
                try {
                    q.explanation = JSON.parse(explanationVal);
                } catch (e) {
                    alert(`Invalid JSON in explanation: ${e.message}`);
                    return;
                }
            } else {
                q.explanation = explanationVal;
            }

            q.question_number = document.getElementById('edit-q-num').value.trim();
            q.question_type = document.getElementById('edit-q-type').value;
            q.question_text = document.getElementById('edit-q-text').value.trim();
            q.answer_key = document.getElementById('edit-q-key').value;

            const optInputs = document.querySelectorAll('.edit-opt-text');
            q.options = [];
            optInputs.forEach(input => {
                const label = input.getAttribute('data-label');
                const text = input.value.trim();
                if (label && text) q.options.push({ label, text });
            });

            q.verified = true;
            if (!q.verification_data) q.verification_data = {};
            q.verification_data.needs_human_review = false;
            q.verification_data.remarks = 'Manually reviewed and approved.';

            modal.style.display = 'none';

            const stagedId = q.staged_id || q.id;
            // Publishing a key the verification pipeline has not confirmed is a named decision with a reason.
            const vd = q.verification_data || {};
            const kv = vd.key_verification;
            const blind = vd.blind_check;
            let override = {};
            if (['mcq', 'tof'].includes(String(q.question_type || 'mcq').toLowerCase()) && !(kv && kv.passed && kv.derived_matches_key) && !(blind && blind.agrees)) {
                const detail = kv && !kv.derived_matches_key
                    ? `Verification derived ${JSON.stringify(kv.derived_answer || 'no answer')}; the key is ${JSON.stringify(kv.key)}.\n`
                    : 'This answer key has not been confirmed by verification.\n';
                const who = prompt(detail + 'To publish this key anyway, enter your name (leave empty to approve without publishing it):');
                const why = who && who.trim() ? prompt('Why is the key right? This is recorded with your name.') : '';
                if (who && who.trim() && why && why.trim()) override = { override_key_check: true, reviewed_by: who.trim(), review_notes: why.trim() };
            }
            if (stagedId) {
                try {
                    const res = await fetch(API_BASE_URL + `/api/generation/staged-questions/${stagedId}`, {
                        method: 'PUT',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            approve: true,
                            question_text: q.question_text,
                            options: q.options,
                            answer_key: q.answer_key,
                            explanation: q.explanation,
                            question_type: q.question_type,
                            question_number: q.question_number,
                            review_notes: 'Approved via Human Review Modal',
                            ...override
                        })
                    });
                    if (res.ok) {
                        showToast(`Question ${q.question_number} saved & approved in Supabase!`, 'success');
                        loadManualReviewQueue();
                    } else {
                        const err = await res.json().catch(() => ({}));
                        showToast(`Not approved: ${err.detail || res.status}`, 'error');
                    }
                } catch (err) {
                    console.error('Save & Approve sync error:', err);
                }
            } else {
                showToast(`Question ${q.question_number} approved!`, 'success');
            }

            if (source === 'db') renderDbQuestions(savedDbQuestions);
            else renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
        };
    }
}

function openEditModal(idx, source = 'review') {
    const targetList = source === 'db' ? savedDbQuestions : currentExtractedQuestions;
    const q = targetList[idx];
    if (!q) return;
    document.getElementById('edit-q-index').value = idx;
    document.getElementById('edit-q-source').value = source;
    document.getElementById('edit-q-num').value = q.question_number || '';
    document.getElementById('edit-q-type').value = q.question_type || 'mcq';
    document.getElementById('edit-q-text').value = q.question_text || '';
    const qTextPreview = document.getElementById('edit-q-text-preview');
    if (qTextPreview) {
        qTextPreview.style.display = 'block';
        qTextPreview.innerHTML = escapeHTML(q.question_text || '');
        if (typeof renderMathExpressions === 'function') renderMathExpressions();
    }
    document.getElementById('edit-q-key').value = q.answer_key || '';
    
    const explanationTextarea = document.getElementById('edit-q-explanation');
    if (q.explanation && typeof q.explanation === 'object') {
        explanationTextarea.value = JSON.stringify(q.explanation, null, 2);
    } else {
        explanationTextarea.value = q.explanation || '';
    }
    const valError = document.getElementById('explanation-validation-error');
    if (valError) valError.style.display = 'none';

    const optsContainer = document.getElementById('edit-options-container');
    optsContainer.innerHTML = '';
    
    let labelsToUse = ['A','B','C','D'];
    if (q.options && q.options.length > 0) {
        labelsToUse = q.options.map(o => o.label);
    }
    
    const keySelect = document.getElementById('edit-q-key');
    keySelect.innerHTML = '<option value="">None / Unknown</option>';
    
    labelsToUse.forEach(label => {
        const optEl = document.createElement('option');
        optEl.value = label;
        optEl.textContent = label;
        keySelect.appendChild(optEl);
        
        const existing = (q.options || []).find(o => o.label && o.label.toUpperCase() === label.toUpperCase());
        const div = document.createElement('div');
        div.className = 'form-group';
        div.style.marginBottom = '8px';
        div.innerHTML = `<div style="display:flex; gap:8px; align-items:center;">
            <strong style="width:20px;">${label}:</strong>
            <input type="text" class="edit-opt-text" data-label="${label}" value="${escapeHTML(existing?.text || '')}" placeholder="Option ${label}">
        </div>`;
        optsContainer.appendChild(div);
    });
    
    document.getElementById('edit-q-key').value = q.answer_key || '';

    // Show Save & Approve button if review needed or staged ID exists
    const saveApproveBtn = document.getElementById('save-approve-modal-btn');
    if (saveApproveBtn) {
        const needsApproval = q.verification_data?.needs_human_review === true || q.verified === false || q.staged_id || q.id;
        saveApproveBtn.style.display = needsApproval ? 'inline-flex' : 'none';
    }

    document.getElementById('edit-modal').style.display = 'flex';
}

// ================================================
// REVIEW TAB ACTIONS
// ================================================
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('assign-keys-seq-btn')?.addEventListener('click', assignKeysSequentially);
    document.getElementById('re-render-math-btn')?.addEventListener('click', renderMathExpressions);
    document.getElementById('save-all-db-btn')?.addEventListener('click', saveExtractedQuestionsToDb);
    document.getElementById('export-tokens-btn')?.addEventListener('click', exportTokenLogCsv);
    document.getElementById('export-json-btn')?.addEventListener('click', exportDbJson);
    document.getElementById('export-csv-btn')?.addEventListener('click', exportDbCsv);
    document.getElementById('clear-db-btn')?.addEventListener('click', clearDb);
    document.getElementById('db-search-input')?.addEventListener('input', filterDbQuestions);
});

function assignKeysSequentially() {
    if (!wizard || !wizard.confirmedKeyMap || !currentExtractedQuestions || currentExtractedQuestions.length === 0) {
        alert('No questions or confirmed keys available.');
        return;
    }

    // Sort the key numbers numerically
    const sortedKeyNums = Object.keys(wizard.confirmedKeyMap).sort((a, b) => parseInt(a, 10) - parseInt(b, 10));
    const flatKeys = sortedKeyNums.map(num => wizard.confirmedKeyMap[num]);

    if (flatKeys.length === 0) {
        alert('No keys confirmed in Step 3 to assign.');
        return;
    }

    const confirmMsg = `This will assign the ${flatKeys.length} confirmed keys sequentially to the ${currentExtractedQuestions.length} extracted questions (e.g. mapping Key 1 to Question 1, Key 2 to Question 2, etc. in order, ignoring question number strings).

Do you want to proceed?`;

    if (!confirm(confirmMsg)) return;

    currentExtractedQuestions.forEach((q, idx) => {
        if (idx < flatKeys.length) {
            q.answer_key = flatKeys[idx];
        } else {
            q.answer_key = ''; // Clear key for excess questions beyond available keys
        }
    });

    // Update global wizard collected questions list
    wizard.allCollectedQuestions = [...currentExtractedQuestions];

    // Re-render Review tab view
    renderReviewQuestions(currentExtractedQuestions, wizard.paperTitle);
    alert('Keys assigned sequentially successfully!');
}

async function saveExtractedQuestionsToDb() {
    if (currentExtractedQuestions.length === 0) { alert('No questions to save.'); return; }
    try {
        const res = await fetch(API_BASE_URL + '/api/save-questions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ questions: currentExtractedQuestions })
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            alert(`Saved ${currentExtractedQuestions.length} questions to database.`);
            loadDbQuestions();
            document.querySelector('.nav-btn[data-tab="db-tab"]').click();
        } else {
            alert('Error: ' + (data.detail || 'Unknown error'));
        }
    } catch (err) { alert('Error: ' + err.message); }
}

// ================================================
// DATABASE
// ================================================
async function loadDbQuestions() {
    try {
        const res = await fetch(API_BASE_URL + '/api/questions');
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            savedDbQuestions = data.questions || [];
            document.getElementById('db-badge').textContent = savedDbQuestions.length;
            renderDbQuestions(savedDbQuestions);
        }
    } catch (err) { console.error('DB load error:', err); }
}

function renderDbQuestions(questions) {
    const container = document.getElementById('db-questions-container');
    container.innerHTML = '';
    if (!questions || questions.length === 0) {
        container.innerHTML = `<div class="empty-state"><i class="fa-solid fa-database"></i><h3>Database is Empty</h3><p>Confirmed questions will appear here.</p></div>`;
        return;
    }
    questions.forEach((q, idx) => container.appendChild(createQuestionCardHTML(q, idx, true)));
    renderMathExpressions();
}

async function deleteDbQuestion(id) {
    if (!confirm('Delete this question from the database?')) return;
    try {
        const res = await fetch(API_BASE_URL + `/api/questions/${id}`, { method: 'DELETE' });
        if (res.ok) loadDbQuestions();
    } catch (err) { alert('Delete error: ' + err.message); }
}

async function clearDb() {
    if (!confirm('Clear ALL questions from the database?')) return;
    try {
        const res = await fetch(API_BASE_URL + '/api/questions', { method: 'DELETE' });
        if (res.ok) loadDbQuestions();
    } catch (err) { alert('Clear error: ' + err.message); }
}

function filterDbQuestions() {
    const term = document.getElementById('db-search-input').value.toLowerCase();
    const statusFilter = document.getElementById('db-export-filter')?.value || 'all';
    
    const filtered = savedDbQuestions.filter(q => {
        const matchesTerm = (q.question_text && q.question_text.toLowerCase().includes(term)) ||
            (q.question_number && q.question_number.toLowerCase().includes(term)) ||
            (q.paper_title && q.paper_title.toLowerCase().includes(term));
            
        const matchesStatus = statusFilter === 'all' || 
            (statusFilter === 'pending' && (q.export_status === 'pending' || !q.export_status)) ||
            (statusFilter === q.export_status);
            
        return matchesTerm && matchesStatus;
    });
    renderDbQuestions(filtered);
}

async function exportFilteredQuestions(filterType) {
    let targetQuestions = [];
    if (filterType === 'pending') {
        targetQuestions = savedDbQuestions.filter(q => q.export_status === 'pending' || !q.export_status);
    } else if (filterType === 'failed') {
        targetQuestions = savedDbQuestions.filter(q => q.export_status === 'failed');
    }
    
    if (targetQuestions.length === 0) {
        alert(`No questions found with export status: ${filterType}`);
        return;
    }
    
    const batchName = document.getElementById('export-batch-input').value.trim() || 'batch_import_1';
    
    const btn = filterType === 'pending' ? document.getElementById('export-pending-btn') : document.getElementById('retry-failed-btn');
    const originalHTML = btn ? btn.innerHTML : '';
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Exporting...`;
    }
    
    try {
        const payload = {
            batch: batchName,
            questions: targetQuestions,
            chapter_id: document.getElementById('export-chapter-sel')?.value || null
        };
        
        const res = await fetch(API_BASE_URL + '/api/supabase/export', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        const data = await res.json();
        
        if (res.ok && data.status === 'success') {
            if (data.failures && data.failures.length > 0) {
                alert(`Export completed with some errors. ${data.inserted_count} succeeded, ${data.failures.length} failed.\n\nCheck individual cards for error details.`);
            } else {
                alert(data.message);
            }
            loadDbQuestions();
        } else {
            alert("Error: " + (data.detail || "Unknown error"));
        }
    } catch (err) {
        alert("Error: " + err.message);
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = originalHTML;
        }
    }
}

// ================================================
// EXPORT
// ================================================
function exportTokenLogCsv() { window.open('/api/token-log/csv', '_blank'); }

function exportDbJson() {
    if (savedDbQuestions.length === 0) return alert('No questions to export.');
    const blob = new Blob([JSON.stringify(savedDbQuestions, null, 2)], { type: 'application/json' });
    downloadBlob(blob, 'extracted_questions.json');
}

function exportDbCsv() {
    if (savedDbQuestions.length === 0) return alert('No questions to export.');
    let csv = 'ID,Paper Title,Q#,Type,Question Text,Answer Key,Has Figure,Figure URL\n';
    savedDbQuestions.forEach(q => {
        const cleanText = (q.question_text || '').replace(/"/g, '""');
        csv += `"${q.id}","${q.paper_title || ''}","${q.question_number || ''}","${q.question_type || 'mcq'}","${cleanText}","${q.answer_key || ''}","${q.has_figure ? 'Yes' : 'No'}","${q.figure_url || ''}"\n`;
    });
    downloadBlob(new Blob([csv], { type: 'text/csv' }), 'extracted_questions.csv');
}

function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = filename; a.click();
    URL.revokeObjectURL(url);
}

// ================================================
// MATH RENDERING
// ================================================
function renderMathExpressions() {
    if (window.renderMathInElement) {
        window.renderMathInElement(document.body, {
            delimiters: [
                { left: '\\[', right: '\\]', display: true },
                { left: '\\(', right: '\\)', display: false },
                { left: '$$', right: '$$', display: true },
                { left: '$', right: '$', display: false }
            ],
            throwOnError: false
        });
    }
}

// ================================================
// ANALYTICS DASHBOARD
// ================================================
let _analyticsAllRows = [];   // full dataset
let _analyticsFiltered = [];  // after filters applied
let _analyticsPage = 1;
const ANALYTICS_PAGE_SIZE = 25;

async function loadAnalytics() {
    try {
        const res = await fetch(API_BASE_URL + '/api/token-log/json');
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            _analyticsAllRows = data.rows || [];
            _analyticsFiltered = [..._analyticsAllRows];
            _analyticsPage = 1;
            renderAnalytics(data);
            populateAnalyticsFilterOptions(_analyticsAllRows);
            wireAnalyticsControls();
        }
    } catch (err) { console.error('Analytics load error:', err); }
}

function formatNumber(n) {
    if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M';
    if (n >= 1000) return (n / 1000).toFixed(1) + 'K';
    return String(n);
}

function animateCounter(el, target) {
    const duration = 600;
    const start = performance.now();
    const isLarge = target >= 1000;
    function step(now) {
        const elapsed = Math.min(now - start, duration);
        const progress = 1 - Math.pow(1 - elapsed / duration, 3); // ease-out cubic
        const current = Math.round(progress * target);
        el.textContent = formatNumber(current);
        if (elapsed < duration) requestAnimationFrame(step);
        else el.textContent = formatNumber(target);
    }
    requestAnimationFrame(step);
}

function renderDonut(promptTokens, outputTokens) {
    const total = promptTokens + outputTokens;
    if (total === 0) return;
    const CIRC = 251.2; // 2 * pi * 40
    const promptFrac = promptTokens / total;
    const promptDash = promptFrac * CIRC;
    const outputOffset = CIRC - promptDash;

    const promptArc = document.getElementById('donut-prompt-arc');
    const outputArc = document.getElementById('donut-output-arc');
    const pctLabel  = document.getElementById('donut-pct-label');

    if (promptArc)  promptArc.setAttribute('stroke-dashoffset', String(CIRC - promptDash));
    if (outputArc)  { outputArc.setAttribute('stroke-dashoffset', String(outputOffset)); outputArc.setAttribute('stroke-dasharray', String(CIRC)); }
    
    const pFrac = Math.round(promptFrac * 100);
    if (pctLabel)   pctLabel.textContent = pFrac + '%';

    const pv = document.getElementById('donut-prompt-val');
    const ov = document.getElementById('donut-output-val');
    const tv = document.getElementById('donut-total-val');
    if (pv) pv.textContent = formatNumber(promptTokens);
    if (ov) ov.textContent = formatNumber(outputTokens);
    if (tv) tv.textContent = formatNumber(total);

    const pBadge = document.getElementById('donut-prompt-badge');
    const oBadge = document.getElementById('donut-output-badge');
    if (pBadge) pBadge.textContent = `[${pFrac}%]`;
    if (oBadge) oBadge.textContent = `[${100 - pFrac}%]`;
}

function renderAnalytics(data) {
    const fields = [
        ['stat-total-calls',   data.total_calls           || 0],
        ['stat-total-tokens',  data.total_tokens          || 0],
        ['stat-prompt-tokens', data.total_prompt_tokens   || 0],
        ['stat-output-tokens', data.total_output_tokens   || 0],
        ['stat-avg-tokens',    data.avg_tokens_per_call   || 0],
    ];
    fields.forEach(([id, val]) => {
        const el = document.getElementById(id);
        if (el) animateCounter(el, val);
    });
    renderDonut(data.total_prompt_tokens || 0, data.total_output_tokens || 0);
    renderModelBreakdown(_analyticsAllRows);
    renderDailyChart(_analyticsAllRows);
    renderAnalyticsTable(_analyticsFiltered, _analyticsPage);
}

function populateAnalyticsFilterOptions(rows) {
    const models = [...new Set(rows.map(r => r.Model_Name).filter(Boolean))].sort();
    const actions = [...new Set(rows.map(r => r.Action).filter(Boolean))].sort();
    const mSel = document.getElementById('analytics-filter-model');
    const aSel = document.getElementById('analytics-filter-action');
    mSel.innerHTML = '<option value="">All Models</option>' + models.map(m => `<option value="${m}">${m}</option>`).join('');
    aSel.innerHTML = '<option value="">All Actions</option>' + actions.map(a => `<option value="${a}">${escapeHTML(a)}</option>`).join('');
}

function wireAnalyticsControls() {
    document.getElementById('analytics-apply-filter')?.addEventListener('click', applyAnalyticsFilter);
    document.getElementById('analytics-clear-filter')?.addEventListener('click', clearAnalyticsFilter);
    document.getElementById('analytics-search')?.addEventListener('input', applyAnalyticsFilter);
    document.getElementById('analytics-prev-btn')?.addEventListener('click', () => {
        if (_analyticsPage > 1) { _analyticsPage--; renderAnalyticsTable(_analyticsFiltered, _analyticsPage); }
    });
    document.getElementById('analytics-next-btn')?.addEventListener('click', () => {
        const maxPage = Math.ceil(_analyticsFiltered.length / ANALYTICS_PAGE_SIZE);
        if (_analyticsPage < maxPage) { _analyticsPage++; renderAnalyticsTable(_analyticsFiltered, _analyticsPage); }
    });
    document.getElementById('model-breakdown-search')?.addEventListener('input', () => {
        renderModelBreakdown(_analyticsFiltered || _analyticsAllRows);
    });
}

function applyAnalyticsFilter() {
    const dateFrom = document.getElementById('analytics-date-from')?.value || '';
    const dateTo = document.getElementById('analytics-date-to')?.value || '';
    const model = document.getElementById('analytics-filter-model')?.value || '';
    const action = document.getElementById('analytics-filter-action')?.value || '';
    const search = (document.getElementById('analytics-search')?.value || '').toLowerCase();

    _analyticsFiltered = _analyticsAllRows.filter(row => {
        const ts = (row.Timestamp || '').split(' ')[0]; // date part
        if (dateFrom && ts < dateFrom) return false;
        if (dateTo && ts > dateTo) return false;
        if (model && row.Model_Name !== model) return false;
        if (action && row.Action !== action) return false;
        if (search) {
            const combined = `${row.Action} ${row.Model_Name}`.toLowerCase();
            if (!combined.includes(search)) return false;
        }
        return true;
    });
    _analyticsPage = 1;
    renderDailyChart(_analyticsFiltered);
    renderAnalyticsTable(_analyticsFiltered, _analyticsPage);
}

function clearAnalyticsFilter() {
    document.getElementById('analytics-date-from').value = '';
    document.getElementById('analytics-date-to').value = '';
    document.getElementById('analytics-filter-model').value = '';
    document.getElementById('analytics-filter-action').value = '';
    document.getElementById('analytics-search').value = '';
    _analyticsFiltered = [..._analyticsAllRows];
    _analyticsPage = 1;
    renderDailyChart(_analyticsFiltered);
    renderAnalyticsTable(_analyticsFiltered, _analyticsPage);
}

function renderModelBreakdown(rows) {
    const tbody = document.getElementById('model-breakdown-table-body');
    if (!tbody) return;
    const searchVal = (document.getElementById('model-breakdown-search')?.value || '').toLowerCase();
    
    if (!rows || rows.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; color:var(--text-muted); padding:20px;">No data yet.</td></tr>';
        return;
    }

    const byModel = {};
    rows.forEach(row => {
        const m = row.Model_Name || 'Unknown';
        if (searchVal && !m.toLowerCase().includes(searchVal)) return;

        if (!byModel[m]) byModel[m] = { calls: 0, prompt: 0, output: 0, total: 0 };
        byModel[m].calls++;
        byModel[m].prompt += row.Prompt_Tokens || 0;
        byModel[m].output += row.Output_Tokens || 0;
        byModel[m].total  += row.Total_Tokens  || 0;
    });

    const entries = Object.entries(byModel);
    if (entries.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; color:var(--text-muted); padding:20px;">No matching models.</td></tr>';
        return;
    }

    tbody.innerHTML = entries.map(([model, stats]) => {
        return `
        <tr>
            <td style="text-align:left;">${escapeHTML(model)}</td>
            <td style="text-align:right;">${stats.calls}</td>
            <td style="text-align:right; font-weight:600;">${formatNumber(stats.total)}</td>
            <td style="text-align:right; color:#818CF8;">↑ ${formatNumber(stats.prompt)}</td>
            <td style="text-align:right; color:#22D3EE;">↓ ${formatNumber(stats.output)}</td>
        </tr>`;
    }).join('');
}

function renderDailyChart(rows) {
    const chartEl = document.getElementById('token-bar-chart');
    chartEl.innerHTML = '';
    // Reset global tooltip state
    const globalTooltip = document.getElementById('chart-global-tooltip');
    if (globalTooltip) {
        globalTooltip.style.display = 'none';
        globalTooltip.style.opacity = '0';
    }

    if (!rows || rows.length === 0) {
        chartEl.innerHTML = '<div class="chart-empty"><i class="fa-solid fa-chart-column"></i><p>No data yet.</p></div>';
        return;
    }
    // Group by date (YYYY-MM-DD)
    const byDay = {};
    rows.forEach(row => {
        const day = (row.Timestamp || '').split(' ')[0] || 'Unknown';
        if (!byDay[day]) byDay[day] = { prompt: 0, output: 0, total: 0 };
        byDay[day].prompt += row.Prompt_Tokens || 0;
        byDay[day].output += row.Output_Tokens || 0;
        byDay[day].total += row.Total_Tokens || 0;
    });
    const days = Object.keys(byDay).sort();
    const maxTotal = Math.max(...days.map(d => byDay[d].total), 1);
    const MAX_HEIGHT = 110;
    days.forEach(day => {
        const d = byDay[day];
        const promptH = Math.max(2, Math.round((d.prompt / maxTotal) * MAX_HEIGHT));
        const outputH = Math.max(2, Math.round((d.output / maxTotal) * MAX_HEIGHT));
        // Short label: show month-day only
        const parts = day.split('-');
        const label = parts.length === 3 ? `${parts[1]}/${parts[2]}` : day;
        const group = document.createElement('div');
        group.className = 'chart-bar-group';
        group.innerHTML = `
            <div class="chart-bar-stack">
                <div class="chart-bar-prompt" style="height:${promptH}px;"></div>
                <div class="chart-bar-output" style="height:${outputH}px;"></div>
            </div>
            <div class="chart-bar-label" title="${day}">${label}</div>
        `;

        // Tooltip dynamic hovering event listeners to avoid clipping
        const stackEl = group.querySelector('.chart-bar-stack');
        group.addEventListener('mouseenter', () => {
            const tooltip = document.getElementById('chart-global-tooltip');
            const card = document.getElementById('daily-chart-card');
            if (!tooltip || !card) return;

            tooltip.innerHTML = `
                <strong>${day}</strong><br>
                Prompt: ${d.prompt.toLocaleString()}<br>
                Output: ${d.output.toLocaleString()}<br>
                Total: ${d.total.toLocaleString()}
            `;
            tooltip.style.display = 'block';

            // Calculate exact position relative to the daily chart card container
            const cardRect = card.getBoundingClientRect();
            const stackRect = stackEl.getBoundingClientRect();

            const leftOffset = (stackRect.left - cardRect.left) + (stackRect.width / 2);
            const topOffset = (stackRect.top - cardRect.top) - 8;

            tooltip.style.left = `${leftOffset}px`;
            tooltip.style.top = `${topOffset}px`;
            tooltip.style.transform = 'translate(-50%, -100%)';
            tooltip.style.opacity = '1';
        });

        group.addEventListener('mouseleave', () => {
            const tooltip = document.getElementById('chart-global-tooltip');
            if (tooltip) {
                tooltip.style.opacity = '0';
                tooltip.style.display = 'none';
            }
        });

        chartEl.appendChild(group);
    });
}

function renderAnalyticsTable(rows, page) {
    const tbody = document.getElementById('analytics-table-body');
    tbody.innerHTML = '';

    const total = rows.length;
    const maxPage = Math.max(1, Math.ceil(total / ANALYTICS_PAGE_SIZE));
    const curPage = Math.min(page, maxPage);
    const start = (curPage - 1) * ANALYTICS_PAGE_SIZE;
    const end = Math.min(start + ANALYTICS_PAGE_SIZE, total);
    const pageRows = rows.slice(start, end);

    // Update row count label
    const countLabel = document.getElementById('analytics-row-count');
    if (countLabel) countLabel.textContent = total > 0 ? `(${total.toLocaleString()} rows)` : '';

    // Update pagination
    const pageInfo = document.getElementById('analytics-page-info');
    if (pageInfo) pageInfo.textContent = total > 0 ? `Page ${curPage} of ${maxPage}` : '—';
    const prevBtn = document.getElementById('analytics-prev-btn');
    const nextBtn = document.getElementById('analytics-next-btn');
    if (prevBtn) prevBtn.disabled = curPage <= 1;
    if (nextBtn) nextBtn.disabled = curPage >= maxPage;

    if (!pageRows || pageRows.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" style="text-align:center;color:var(--text-muted);padding:32px;">No matching records.</td></tr>';
        return;
    }

    pageRows.forEach((row, idx) => {
        const absIdx = start + idx + 1;
        const ts = (row.Timestamp || '').split(' ');
        const dateStr = ts[0] || '—';
        const timeStr = ts[1] ? ts[1].substring(0, 5) : '—'; // HH:MM only
        const actionLower = (row.Action || '').toLowerCase();
        let pillClass = 'extraction';
        if (actionLower.includes('key')) pillClass = 'key';
        if (actionLower.includes('crop')) pillClass = 'retry';
        if (actionLower.includes('fix')) pillClass = 'retry';
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td class="mono" style="color:var(--text-muted);">${absIdx}</td>
            <td class="mono" style="font-size:11px;">${dateStr}</td>
            <td class="mono" style="font-size:11px; color:var(--text-muted);">${timeStr}</td>
            <td><span class="action-pill ${pillClass}">${escapeHTML(row.Action || '?')}</span></td>
            <td style="font-size:11px; max-width:140px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${escapeHTML(row.Model_Name || '')}">${escapeHTML(row.Model_Name || '—')}</td>
            <td class="num">${row.Items_Count || 0}</td>
            <td class="num" style="color:#818CF8;">${(row.Prompt_Tokens || 0).toLocaleString()}</td>
            <td class="num" style="color:#22D3EE;">${(row.Output_Tokens || 0).toLocaleString()}</td>
            <td class="num" style="font-weight:600;">${(row.Total_Tokens || 0).toLocaleString()}</td>
        `;
        tbody.appendChild(tr);
    });
}


// ================================================
// THEME TOGGLE
// ================================================
function initThemeToggle() {
    // Theme (light / dark / system, persisted) is owned by shell.js.
}

// ================================================
// UTILITY
// ================================================
function escapeHTML(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

// ================================================
// SUPABASE EXPORT LOGIC
// ================================================
function initSupabaseExport() {
    document.getElementById('export-board-sel').addEventListener('change', loadSubjects);
    document.getElementById('export-class-sel').addEventListener('change', loadSubjects);
    document.getElementById('export-subject-sel').addEventListener('change', loadChapters);
    
    // Override the save buttons to directly trigger export
    const overrideBtn = (id) => {
        const btn = document.getElementById(id);
        if (btn) {
            // Remove old listeners by cloning
            const newBtn = btn.cloneNode(true);
            btn.parentNode.replaceChild(newBtn, btn);
            newBtn.addEventListener('click', performSupabaseExport);
        }
    };
    
    overrideBtn('save-all-hitl-btn');
    overrideBtn('save-all-db-btn');
    
    // Load initial Boards and Classes right away on Step 1
    loadBoards();
    loadClasses();
}

async function fetchSupabaseData(endpoint, selectId, placeholder) {
    const sel = document.getElementById(selectId);
    sel.innerHTML = `<option value="">Loading...</option>`;
    sel.disabled = true;
    try {
        const res = await fetch(API_BASE_URL + endpoint);
        const json = await res.json();
        if (json.status === 'success') {
            sel.innerHTML = `<option value="">${placeholder}</option>`;
            json.data.forEach(item => {
                const opt = document.createElement('option');
                opt.value = item.id;
                opt.textContent = item.name || item.title || `ID: ${item.id}`;
                sel.appendChild(opt);
            });
            sel.disabled = false;
        } else {
            sel.innerHTML = `<option value="">Error loading</option>`;
        }
    } catch (err) {
        sel.innerHTML = `<option value="">Error loading</option>`;
    }
}

async function loadBoards() {
    await fetchSupabaseData('/api/supabase/boards', 'export-board-sel', 'Select Board / Branch');
}

async function loadClasses() {
    await fetchSupabaseData('/api/supabase/classes', 'export-class-sel', 'Select Class');
}

async function loadSubjects() {
    const boardId = document.getElementById('export-board-sel').value;
    const classId = document.getElementById('export-class-sel').value;
    if (!boardId || !classId) {
        document.getElementById('export-subject-sel').innerHTML = '<option value="">Select Board & Class first</option>';
        document.getElementById('export-subject-sel').disabled = true;
        return;
    }
    await fetchSupabaseData(`/api/supabase/subjects?board_id=${boardId}&class_id=${classId}`, 'export-subject-sel', 'Select Subject');
}

async function loadChapters() {
    const subjectId = document.getElementById('export-subject-sel').value;
    if (!subjectId) {
        document.getElementById('export-chapter-sel').innerHTML = '<option value="">Select Subject first</option>';
        document.getElementById('export-chapter-sel').disabled = true;
        return;
    }
    await fetchSupabaseData(`/api/supabase/chapters?subject_id=${subjectId}`, 'export-chapter-sel', 'Select Chapter');
}

async function performSupabaseExport() {
    const batchName = document.getElementById('export-batch-input').value.trim();
    
    if (!batchName) {
        alert("Please enter a Batch Name in Step 1.");
        return;
    }
    
    const targetQuestions = (wizard && wizard.allCollectedQuestions && wizard.allCollectedQuestions.length > 0) 
        ? wizard.allCollectedQuestions 
        : (typeof currentExtractedQuestions !== 'undefined' ? currentExtractedQuestions : []);
        
    if (!targetQuestions || targetQuestions.length === 0) {
        alert("No questions to export!");
        return;
    }
        
    const saveBtn = document.getElementById('save-all-hitl-btn') || document.getElementById('save-all-db-btn');
    const originalText = saveBtn ? saveBtn.innerHTML : "Save All to Database";
    
    if (saveBtn) {
        saveBtn.disabled = true;
        saveBtn.textContent = "Exporting to Supabase...";
    }
    
    // Count mismatches where AI prediction doesn't match the confirmed key
    const mismatches = [];
    targetQuestions.forEach((q, idx) => {
        const type = (q.question_type || '').toLowerCase();
        if ((type === 'mcq' || type === 'tof') && q.answer_key && q.predicted_answer) {
            const cleanPred = q.predicted_answer.trim().toUpperCase();
            const cleanKey = q.answer_key.trim().toUpperCase();
            if (cleanPred !== cleanKey) {
                mismatches.push({ index: idx, question: q });
            }
        }
    });

    if (mismatches.length > 0) {
        let wantRegen = false;
        let proceed = true;
        
        if (confirm(`Warning: There are ${mismatches.length} questions where the AI solved answer mismatches the confirmed key.\n\nWould you like the AI to automatically regenerate these explanations to align with the correct answer keys before exporting?`)) {
            wantRegen = true;
        } else {
            if (!confirm(`Do you want to proceed with exporting these questions as-is? (Click Cancel to abort and review them manually)`)) {
                proceed = false;
            }
        }
        
        if (!proceed) {
            if (saveBtn) {
                saveBtn.disabled = false;
                saveBtn.innerHTML = originalText;
            }
            return;
        }
        
        if (wantRegen) {
            if (saveBtn) {
                saveBtn.textContent = "Regenerating explanations...";
            }
            const apiKey = document.getElementById('api-key-input').value.trim();
            const modelName = wizard.modelName || 'gemini-3.5-flash-lite';

            const overlay = document.getElementById('loading-overlay');
            const title = document.getElementById('loading-title');
            const subtitle = document.getElementById('loading-subtitle');
            if (overlay) {
                title.textContent = "Regenerating Explanations...";
                subtitle.textContent = `Correcting explanation for 1 of ${mismatches.length}...`;
                overlay.style.display = 'flex';
            }

            for (let i = 0; i < mismatches.length; i++) {
                const item = mismatches[i];
                const q = item.question;
                if (subtitle) {
                    subtitle.textContent = `Correcting explanation for ${i + 1} of ${mismatches.length} (Q${q.question_number})...`;
                }

                try {
                    const res = await fetch(API_BASE_URL + '/api/hitl/generate-explanation', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            question_text: q.question_text,
                            options: q.options || [],
                            correct_answer: q.answer_key,
                            model_name: modelName,
                            api_key: apiKey
                        })
                    });

                    if (res.ok) {
                        const data = await res.json();
                        if (data.status === 'success') {
                            q.explanation = data.explanation;
                            q.predicted_answer = q.answer_key; // Update prediction to match key now
                        }
                    }
                } catch (e) {
                    console.error(`Error regenerating explanation for question index ${item.index}:`, e);
                }
            }

            if (overlay) {
                overlay.style.display = 'none';
            }
            
            renderReviewQuestions(targetQuestions, wizard.paperTitle || 'Exam Paper');
            
            // Restore button text for export phase
            if (saveBtn) {
                saveBtn.textContent = "Exporting to Supabase...";
            }
        }
    }
    
    try {
        const payload = {
            batch: batchName,
            questions: targetQuestions,
            chapter_id: document.getElementById('export-chapter-sel')?.value || null
        };
        
        const res = await fetch(API_BASE_URL + '/api/supabase/export', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        const data = await res.json();
        
        if (res.ok && data.status === 'success') {
            alert(data.message);
            // Switch to DB view
            loadDbQuestions();
            const dbTabBtn = document.querySelector('.nav-btn[data-tab="db-tab"]');
            if(dbTabBtn) dbTabBtn.click();
        } else {
            alert("Error: " + (data.detail || "Unknown error"));
        }
    } catch (err) {
        alert("Error: " + err.message);
    } finally {
        if (saveBtn) {
            saveBtn.disabled = false;
            saveBtn.innerHTML = originalText;
        }
    }
}

// Call initSupabaseExport on load
document.addEventListener('DOMContentLoaded', () => {
    // Wait a bit to ensure elements are created
    setTimeout(initSupabaseExport, 500);
});

// --- Manual Cropping Logic ---
let cropperInstance = null;

function openCropModal(idx) {
    const q = wizard.currentPageQuestions[idx];
    if (!q) return;
    
    document.getElementById('crop-q-index').value = idx;
    
    const pageUrl = document.getElementById('current-page-img').src;
    document.getElementById('crop-page-url').value = pageUrl;
    
    const cropImg = document.getElementById('cropper-image');
    cropImg.src = pageUrl;
    
    document.getElementById('crop-modal').style.display = 'flex';
    
    if (cropperInstance) {
        cropperInstance.destroy();
    }
    
    setTimeout(() => {
        cropperInstance = new Cropper(cropImg, {
            viewMode: 1,
            dragMode: 'crop',
            autoCropArea: 0.2,
            restore: false,
            guides: true,
            center: true,
            highlight: false,
            cropBoxMovable: true,
            cropBoxResizable: true,
            toggleDragModeOnDblclick: false,
        });
    }, 100);
}

document.addEventListener('DOMContentLoaded', () => {
    const closeCropBtn = document.getElementById('close-crop-modal-btn');
    const cancelCropBtn = document.getElementById('cancel-crop-btn');
    if (closeCropBtn) closeCropBtn.onclick = closeCropModal;
    if (cancelCropBtn) cancelCropBtn.onclick = closeCropModal;
});

function closeCropModal() {
    document.getElementById('crop-modal').style.display = 'none';
    if (cropperInstance) {
        cropperInstance.destroy();
        cropperInstance = null;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const saveCropBtn = document.getElementById('save-crop-btn');
    if (!saveCropBtn) return;
    saveCropBtn.onclick = async () => {
    if (!cropperInstance) return;
    
    const idx = parseInt(document.getElementById('crop-q-index').value, 10);
    const q = wizard.currentPageQuestions[idx];
    const pageUrl = document.getElementById('crop-page-url').value;
    
    const btn = document.getElementById('save-crop-btn');
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Saving...';
    btn.disabled = true;
    
    const cropData = cropperInstance.getData(true);
    const imgData = cropperInstance.getImageData();
    const naturalWidth = imgData.naturalWidth;
    const naturalHeight = imgData.naturalHeight;
    
    const xmin = (cropData.x / naturalWidth) * 1000;
    const xmax = ((cropData.x + cropData.width) / naturalWidth) * 1000;
    const ymin = (cropData.y / naturalHeight) * 1000;
    const ymax = ((cropData.y + cropData.height) / naturalHeight) * 1000;
    
    const box = [ymin, xmin, ymax, xmax];
    
    try {
        const response = await fetch(API_BASE_URL + '/api/hitl/manual-crop', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ page_url: pageUrl, box: box })
        });
        
        if (!response.ok) {
            let detail = 'Crop failed';
            try {
                const errData = await response.json();
                detail = errData.detail || detail;
            } catch (_) {}
            throw new Error(detail);
        }
        const data = await response.json();
        
        q.figure_url = data.figure_url;
        q.has_figure = true;
        
        const list = document.getElementById('page-questions-list');
        const oldCard = list.children[idx];
        const newCard = createPageMcqCard(q, idx);
        list.replaceChild(newCard, oldCard);
        renderMathExpressions();
        
        closeCropModal();
    } catch (err) {
        console.error(err);
        alert('Failed to save crop: ' + err.message);
    } finally {
        btn.innerHTML = '<i class="fa-solid fa-check"></i> Save Crop';
        btn.disabled = false;
    }
    };
});

function renderStructuredExplanation(explanation) {
    if (!explanation) return '';
    
    let data = explanation;
    if (typeof explanation === 'string') {
        try {
            data = JSON.parse(explanation);
        } catch (e) {
            // Fallback for raw text
            return `<div class="explanation-box" style="margin-top: 10px;"><strong>Explanation:</strong> ${escapeHTML(explanation)}</div>`;
        }
    }
    
    if (data && typeof data === 'object') {
        let html = `<div class="explanation-box structured-explanation" style="margin-top: 10px; padding: 12px; border: 1px solid var(--border-color); border-radius: 6px; background: rgba(255, 255, 255, 0.02);">
            <h4 style="margin: 0 0 8px 0; font-size: 13px; border-bottom: 1px solid var(--border-color); padding-bottom: 4px; display: flex; align-items: center; gap: 6px; color: var(--text-color);">
                <i class="fa-solid fa-graduation-cap"></i> Solution Explanation
            </h4>`;
            
        if (data.summary) {
            html += `<div style="margin-bottom: 8px; font-size: 13px; line-height: 1.4;"><strong>Summary:</strong> ${escapeHTML(data.summary)}</div>`;
        }
        
        if (data.definition) {
            html += `<div style="margin-bottom: 8px; padding: 8px 10px; border-left: 3px solid #3b82f6; background: rgba(59, 130, 246, 0.06); border-radius: 4px; font-size: 12px; line-height: 1.4;">
                <strong style="color: #3b82f6;">Key Formula / Definition:</strong>
                <div style="margin-top: 2px;">${escapeHTML(data.definition)}</div>
            </div>`;
        }
        
        if (data.steps && Array.isArray(data.steps) && data.steps.length > 0) {
            html += `<div style="margin-bottom: 8px; font-size: 13px;">
                <strong>Steps:</strong>
                <ol style="margin: 4px 0 0 0; padding-left: 18px;">`;
            data.steps.forEach(step => {
                const titleStr = step.title ? `<strong>${escapeHTML(step.title)}:</strong> ` : '';
                const textStr = escapeHTML(step.text || '');
                const imgStr = step.image_url ? `<div style="margin-top: 4px;"><img src="${escapeHTML(step.image_url)}" style="max-height: 120px; border-radius: 4px;"></div>` : '';
                html += `<li style="margin-bottom: 6px; line-height: 1.4;">${titleStr}${textStr}${imgStr}</li>`;
            });
            html += `</ol></div>`;
        }
        
        if (data.common_mistake) {
            html += `<div style="padding: 8px 10px; border-left: 3px solid #f59e0b; background: rgba(245, 158, 11, 0.06); border-radius: 4px; font-size: 12px; line-height: 1.4;">
                <strong style="color: #f59e0b;"><i class="fa-solid fa-triangle-exclamation"></i> Common Pitfall:</strong>
                <div style="margin-top: 2px;">${escapeHTML(data.common_mistake)}</div>
            </div>`;
        }
        
        html += `</div>`;
        return html;
    }
    
    return `<div class="explanation-box" style="margin-top: 10px;"><strong>Explanation:</strong> ${escapeHTML(String(explanation))}</div>`;
}

function handleFormatExplanation() {
    const textarea = document.getElementById('edit-q-explanation');
    const val = textarea.value.trim();
    if (!val) {
        const template = {
            "summary": "",
            "definition": "",
            "steps": [],
            "common_mistake": ""
        };
        textarea.value = JSON.stringify(template, null, 2);
        return;
    }
    
    try {
        const parsed = JSON.parse(val);
        textarea.value = JSON.stringify(parsed, null, 2);
        document.getElementById('explanation-validation-error').style.display = 'none';
    } catch (e) {
        if (val.startsWith('{') || val.startsWith('[')) {
            alert(`Unable to format. Invalid JSON syntax: ${e.message}`);
        } else {
            // Convert plain text explanation to the structured schema format
            const schema = {
                "summary": val,
                "definition": "",
                "steps": [],
                "common_mistake": ""
            };
            textarea.value = JSON.stringify(schema, null, 2);
            document.getElementById('explanation-validation-error').style.display = 'none';
        }
    }
}

async function handleGenerateAIExplanation() {
    const btn = document.getElementById('btn-generate-ai-explanation');
    const correctKey = document.getElementById('edit-q-key').value;
    
    if (!correctKey) {
        alert('Please select a Correct Answer Key (A, B, C, or D) first, so the AI knows what to explain.');
        return;
    }
    
    const questionText = document.getElementById('edit-q-text').value.trim();
    if (!questionText) {
        alert('Question text is empty.');
        return;
    }
    
    const optInputs = document.querySelectorAll('.edit-opt-text');
    const options = [];
    optInputs.forEach(input => {
        const label = input.getAttribute('data-label');
        const text = input.value.trim();
        if (label && text) options.push({ label, text });
    });
    
    const apiKey = document.getElementById('api-key-input')?.value || '';
    const modelName = wizard.modelName || 'gemini-3.5-flash-lite';
    
    const origHtml = btn.innerHTML;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating...';
    btn.disabled = true;
    
    try {
        const res = await fetch(API_BASE_URL + '/api/hitl/generate-explanation', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question_text: questionText,
                options: options,
                correct_answer: correctKey,
                model_name: modelName,
                api_key: apiKey
            })
        });
        
        const data = await res.json();
        if (!res.ok || data.status !== 'success') {
            throw new Error(data.detail || 'Explanation generation failed.');
        }
        
        const formatted = JSON.stringify(data.explanation, null, 2);
        document.getElementById('edit-q-explanation').value = formatted;
        document.getElementById('explanation-validation-error').style.display = 'none';
        alert('AI Explanation generated successfully!');
    } catch (err) {
        console.error(err);
        alert(`Error generating AI Explanation: ${err.message}`);
    } finally {
        btn.innerHTML = origHtml;
        btn.disabled = false;
    }
}

// ================================================
// FAIL-PROOF SESSION UTILITIES
// ================================================
function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        var r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

async function saveSessionState() {
    if (!wizard.sessionId) return;
    try {
        const payload = {
            session_id: wizard.sessionId,
            paper_title: wizard.paperTitle || 'Exam Paper',
            model_name: wizard.modelName || 'muse-spark-1.3-contributor',
            answer_mode: document.getElementById('answer-mode-select')?.value || 'separate_key',
            page_order: wizard.pageOrder || [],
            confirmed_key_map: wizard.confirmedKeyMap || {},
            sections: wizard.sections || [],
            current_page_idx: wizard.currentPageIdx || 0,
            batch_size: wizard.batchSize || 1,
            is_automatic: wizard.isAutomatic
        };
        await fetch(API_BASE_URL + '/api/hitl/session', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
    } catch (e) {
        console.error('Failed to save session state:', e);
    }
}

async function loadSessionsList() {
    try {
        const res = await fetch(API_BASE_URL + '/api/hitl/sessions');
        const json = await res.json();
        if (res.ok && json.status === 'success') {
            const list = document.getElementById('sessions-list');
            const card = document.getElementById('resume-sessions-card');
            if (!list || !card) return;
            
            if (json.data && json.data.length > 0) {
                card.style.display = 'block';
                list.innerHTML = '';
                json.data.forEach(sess => {
                    const item = document.createElement('div');
                    item.className = 'session-list-item';
                    item.style.cssText = 'display:flex; justify-content:space-between; align-items:center; padding:10px; background:rgba(255,255,255,0.03); border:1px solid var(--border-color); border-radius:4px; font-size:12px; margin-bottom: 8px;';
                    
                    const info = document.createElement('div');
                    info.innerHTML = `<strong>${escapeHTML(sess.paper_title)}</strong><br><span style="font-size:10px; color:var(--text-muted);">${sess.model_name} | Page index: ${sess.current_page_idx}</span>`;
                    
                    const btnGroup = document.createElement('div');
                    btnGroup.style.display = 'flex';
                    btnGroup.style.gap = '5px';
                    
                    const resumeBtn = document.createElement('button');
                    resumeBtn.className = 'btn btn-sm btn-primary';
                    resumeBtn.style.padding = '3px 8px';
                    resumeBtn.textContent = 'Resume';
                    resumeBtn.onclick = () => resumeSession(sess.session_id);
                    
                    const deleteBtn = document.createElement('button');
                    deleteBtn.className = 'btn btn-sm btn-outline';
                    deleteBtn.style.cssText = 'padding:3px 8px; border-color:var(--danger-color); color:var(--danger-color); background:transparent;';
                    deleteBtn.innerHTML = '<i class="fa-solid fa-trash-can"></i>';
                    deleteBtn.onclick = async () => {
                        if (confirm(`Are you sure you want to delete session "${sess.paper_title}" and its staged questions?`)) {
                            await deleteSession(sess.session_id);
                            loadSessionsList();
                        }
                    };
                    
                    btnGroup.appendChild(resumeBtn);
                    btnGroup.appendChild(deleteBtn);
                    
                    item.appendChild(info);
                    item.appendChild(btnGroup);
                    list.appendChild(item);
                });
            } else {
                card.style.display = 'none';
            }
        }
    } catch (e) {
        console.error('Error loading sessions:', e);
    }
}

async function deleteSession(sessionId) {
    try {
        await fetch(API_BASE_URL + `/api/hitl/session/${sessionId}`, { method: 'DELETE' });
    } catch (e) {
        console.error('Error deleting session:', e);
    }
}

async function resumeSession(sessionId) {
    try {
        // First check status to see if it is/was running in the background
        const statusRes = await fetch(API_BASE_URL + `/api/hitl/session/${sessionId}/status`);
        const statusJson = await statusRes.json();
        
        let isBgActive = false;
        if (statusRes.ok && statusJson.status === 'success') {
            const status = statusJson.job.status;
            if (status === 'processing' || status === 'completed' || status === 'failed' || status === 'idle') {
                isBgActive = true;
            }
        }

        // If not running in background and no files are uploaded, alert
        if (!isBgActive && wizard.questionFiles.length === 0) {
            alert('Please drop or browse files in Step 1 first, so we can restore the file references.');
            return;
        }
        
        const res = await fetch(API_BASE_URL + `/api/hitl/session/${sessionId}`);
        const json = await res.json();
        if (res.ok && json.status === 'success') {
            const sess = json.data;
            wizard.sessionId = sess.session_id;
            wizard.paperTitle = sess.paper_title;
            wizard.modelName = sess.model_name;
            wizard.batchSize = sess.batch_size || 1;
            wizard.isAutomatic = sess.is_automatic === 1;
            wizard.confirmedKeyMap = sess.confirmed_key_map || {};
            wizard.sections = sess.sections || [];
            wizard.currentPageIdx = sess.current_page_idx || 0;
            wizard.pageOrder = sess.page_order || [];
            
            // Sync form elements
            document.getElementById('paper-title').value = wizard.paperTitle;
            document.getElementById('model-select').value = wizard.modelName;
            document.getElementById('batch-size-select').value = wizard.batchSize;
            document.getElementById('auto-extract-chk').checked = wizard.isAutomatic;
            document.getElementById('answer-mode-select').value = sess.answer_mode || 'separate_key';
            
            // Check "Run on Server" checkbox if background files are present
            const runOnServerChk = document.getElementById('step4-run-on-server');
            if (runOnServerChk) runOnServerChk.checked = isBgActive;
            
            // Sync badges
            document.getElementById('active-model-badge').textContent = wizard.modelName;
            const step2Sel = document.getElementById('step2-model-select');
            if (step2Sel) step2Sel.value = wizard.modelName;
            const step4Sel = document.getElementById('step4-model-select');
            if (step4Sel) step4Sel.value = wizard.modelName;
            
            // Load staged questions from database
            const qRes = await fetch(API_BASE_URL + `/api/hitl/session/${sessionId}/questions`);
            const qJson = await qRes.json();
            if (qRes.ok && qJson.status === 'success') {
                wizard.allCollectedQuestions = qJson.questions || [];
                currentExtractedQuestions = [...wizard.allCollectedQuestions];
            }
            
            goToStep(4);
            
            // If background session is currently processing, failed, or idle, show progress polling immediately
            if (isBgActive && (statusJson.job.status === 'processing' || statusJson.job.status === 'failed' || statusJson.job.status === 'idle')) {
                startBackgroundPolling(sessionId);
            } else if (isBgActive && statusJson.job.status === 'completed') {
                showAllDonePanel();
            } else {
                runPageExtraction();
            }
        }
    } catch (e) {
        alert('Failed to resume session: ' + e.message);
    }
}

async function startServerBackgroundExtraction() {
    const bgPanel = document.getElementById('background-processing-panel');
    const loadingDiv = document.getElementById('page-loading');
    const extractContentDiv = document.getElementById('page-extract-content');
    
    if (loadingDiv) loadingDiv.style.display = 'flex';
    if (extractContentDiv) extractContentDiv.style.display = 'none';
    if (bgPanel) bgPanel.style.display = 'none';
    
    document.getElementById('page-loading-title').textContent = 'Uploading files to server...';
    document.getElementById('page-loading-subtitle').textContent = 'Please wait while we transfer the images to Render.';

    if (!wizard.sessionId) {
        wizard.sessionId = generateUUID();
    }

    const apiKey = document.getElementById('step4-api-key-input')?.value.trim() || document.getElementById('api-key-input')?.value.trim();
    if (!apiKey) {
        alert('Please enter a Gemini/Meta API Key.');
        if (loadingDiv) loadingDiv.style.display = 'none';
        return;
    }

    const formData = new FormData();
    formData.append('session_id', wizard.sessionId);
    formData.append('api_key', apiKey);
    formData.append('model_name', wizard.modelName);
    formData.append('crop_model_name', document.getElementById('step4-crop-model-select')?.value || 'gemini-3.5-flash-lite');
    formData.append('paper_title', wizard.paperTitle);
    
    const pageNumbers = wizard.pageOrder.map(idx => idx + 1);
    formData.append('page_order', JSON.stringify(pageNumbers));
    formData.append('section_config', JSON.stringify(wizard.sections));
    formData.append('key_map', JSON.stringify(wizard.confirmedKeyMap));
    
    const genExplanationCheckbox = document.getElementById('step4-generate-explanation');
    const genExplanation = genExplanationCheckbox?.checked ? 'true' : 'false';
    formData.append('generate_explanation', genExplanation);
    
    const answerMode = document.getElementById('answer-mode-select')?.value || 'separate_key';
    formData.append('answer_extraction_mode', answerMode);
    
    const chapterId = document.getElementById('export-chapter-sel')?.value || '';
    formData.append('chapter_id', chapterId);
    
    let fileAdded = false;
    wizard.pageOrder.forEach((pageIdx) => {
        const file = wizard.questionFiles[pageIdx];
        if (file) {
            formData.append('page_images', file);
            fileAdded = true;
        }
    });

    if (!fileAdded) {
        alert('No page images found to upload. Please upload PDF or images first.');
        if (loadingDiv) loadingDiv.style.display = 'none';
        return;
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/hitl/session/start-background', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        if (!res.ok || data.status !== 'success') {
            throw new Error(data.detail || 'Failed to start background extraction.');
        }

        if (loadingDiv) loadingDiv.style.display = 'none';
        startBackgroundPolling(wizard.sessionId);
    } catch (err) {
        alert('Failed to start server-side extraction: ' + err.message);
        if (loadingDiv) loadingDiv.style.display = 'none';
        
        const list = document.getElementById('page-questions-list');
        if (list) {
            list.innerHTML = `
                <div class="empty-state" style="border-color: var(--danger-color); color: var(--danger-color);">
                    <i class="fa-solid fa-triangle-exclamation" style="font-size: 32px; margin-bottom: 12px;"></i>
                    <h3>Server Connection Failed</h3>
                    <p>${escapeHTML(err.message)}</p>
                    <p style="font-size:12px; margin-top:8px;">Ensure your Render backend is running, then try again.</p>
                </div>
            `;
        }
    }
}

let bgPollingInterval = null;

function startBackgroundPolling(sessionId) {
    const extractContentDiv = document.getElementById('page-extract-content');
    if (extractContentDiv) extractContentDiv.style.display = 'none';
    const loadingDiv = document.getElementById('page-loading');
    if (loadingDiv) loadingDiv.style.display = 'none';

    const bgPanel = document.getElementById('background-processing-panel');
    if (bgPanel) bgPanel.style.display = 'flex';

    if (bgPollingInterval) {
        clearInterval(bgPollingInterval);
    }

    const progressBar = document.getElementById('bg-progress-bar');
    const progressLabel = document.getElementById('bg-progress-label');
    const cancelBtn = document.getElementById('bg-cancel-btn');
    const resumePrompt = document.getElementById('bg-resume-prompt');
    const resumeRunBtn = document.getElementById('bg-resume-run-btn');
    const liveList = document.getElementById('bg-live-questions-list');
    const liveCountBadge = document.getElementById('bg-live-count-badge');

    // Hide resume prompt initially
    if (resumePrompt) resumePrompt.style.display = 'none';

    if (cancelBtn) {
        cancelBtn.onclick = async () => {
            if (confirm("Are you sure you want to cancel this session and delete its questions?")) {
                clearInterval(bgPollingInterval);
                bgPollingInterval = null;
                await deleteSession(sessionId);
                goToStep(1);
            }
        };
    }

    if (resumeRunBtn) {
        resumeRunBtn.onclick = async () => {
            const apiKey = document.getElementById('step4-api-key-input')?.value.trim() || document.getElementById('api-key-input')?.value.trim();
            if (!apiKey) {
                const promptKey = prompt("Please enter your API Key to resume:");
                if (!promptKey) return;
                document.getElementById('step4-api-key-input').value = promptKey;
            }
            
            resumeRunBtn.disabled = true;
            resumeRunBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Resuming...';
            
            try {
                const formData = new FormData();
                formData.append('api_key', document.getElementById('step4-api-key-input')?.value.trim() || '');
                
                const res = await fetch(API_BASE_URL + `/api/hitl/session/${sessionId}/resume-background`, {
                    method: 'POST',
                    body: formData
                });
                const data = await res.json();
                if (!res.ok || data.status !== 'success') {
                    throw new Error(data.detail || 'Failed to resume background extraction.');
                }
                
                if (resumePrompt) resumePrompt.style.display = 'none';
                startBackgroundPolling(sessionId);
            } catch (err) {
                alert("Failed to resume session: " + err.message);
            } finally {
                resumeRunBtn.disabled = false;
                resumeRunBtn.innerHTML = '<i class="fa-solid fa-play"></i> Resume Extraction now';
            }
        };
    }

    const poll = async () => {
        try {
            // 1. Fetch current status
            const res = await fetch(API_BASE_URL + `/api/hitl/session/${sessionId}/status`);
            const json = await res.json();
            if (res.ok && json.status === 'success') {
                const job = json.job;
                const status = job.status;
                const current = job.current_page_idx;
                const total = job.total_pages;

                const pct = total > 0 ? Math.round((current / total) * 100) : 0;
                if (progressBar) progressBar.style.width = pct + '%';
                if (progressLabel) progressLabel.textContent = `Processing Page ${current} of ${total}...`;

                // 2. Fetch live questions list
                const qRes = await fetch(API_BASE_URL + `/api/hitl/session/${sessionId}/questions`);
                const qJson = await qRes.json();
                if (qRes.ok && qJson.status === 'success') {
                    const questions = qJson.questions || [];
                    
                    // Render questions live list
                    if (liveList) {
                        if (questions.length === 0) {
                            liveList.innerHTML = `
                                <div class="empty-state" style="padding: 20px 10px;">
                                    <p style="font-size: 12px; color: var(--text-muted); margin: 0;">No questions extracted yet. Processing page ${current + 1}...</p>
                                </div>
                            `;
                        } else {
                            liveList.innerHTML = questions.map((q, idx) => {
                                const qTextClean = escapeHTML(q.question_text || "").substring(0, 120);
                                const qNum = q.question_number ? `Q${q.question_number}` : `Question ${idx + 1}`;
                                const pageNumLabel = q.page_number ? `<span class="badge badge-outline" style="border-color: var(--primary-color); color: var(--primary-color); font-size: 11px; padding: 2px 6px;">Page ${q.page_number}</span>` : '';
                                return `
                                    <div style="display: flex; flex-direction: column; gap: 4px; padding: 10px; border: 1px solid var(--border-color); border-radius: 6px; background: rgba(255,255,255,0.02); font-size: 13px;">
                                        <div style="display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 12px; color: var(--text-muted);">
                                            <span>${qNum}</span>
                                            ${pageNumLabel}
                                        </div>
                                        <div style="color: var(--text-color); font-weight: 500;">${qTextClean}${q.question_text && q.question_text.length > 120 ? '...' : ''}</div>
                                    </div>
                                `;
                            }).join('');
                        }
                    }
                    if (liveCountBadge) {
                        liveCountBadge.textContent = `${questions.length} questions`;
                    }
                }

                // 3. Handle status transitions
                if (status === 'completed') {
                    clearInterval(bgPollingInterval);
                    bgPollingInterval = null;
                    
                    const finalQRes = await fetch(API_BASE_URL + `/api/hitl/session/${sessionId}/questions`);
                    const finalQJson = await finalQRes.json();
                    if (finalQRes.ok && finalQJson.status === 'success') {
                        wizard.allCollectedQuestions = finalQJson.questions || [];
                        currentExtractedQuestions = [...wizard.allCollectedQuestions];
                    }
                    
                    if (bgPanel) bgPanel.style.display = 'none';
                    showAllDonePanel();
                } else if (status === 'failed' || status === 'idle') {
                    clearInterval(bgPollingInterval);
                    bgPollingInterval = null;
                    
                    // Show resume prompt instead of simple alert
                    if (resumePrompt) {
                        resumePrompt.style.display = 'block';
                        const titleEl = resumePrompt.querySelector('h4');
                        const pEl = resumePrompt.querySelector('p');
                        if (titleEl) {
                            titleEl.innerHTML = status === 'idle' ? 
                                '<i class="fa-solid fa-play"></i> Extraction Ready' : 
                                '<i class="fa-solid fa-triangle-exclamation"></i> Extraction Interrupted';
                        }
                        if (pEl) {
                            pEl.textContent = status === 'idle' ? 
                                'The extraction task has not started yet. Click below to begin server-side background extraction.' : 
                                'The extraction task was interrupted (possibly due to a server restart). However, all questions extracted so far are safe in Supabase! You can resume extraction from where it left off.';
                        }
                    } else {
                        alert("Background extraction is idle/failed: " + (job.error || "Unknown error"));
                    }
                }
            }
        } catch (e) {
            console.error("Error polling session status:", e);
        }
    };

    poll();
    bgPollingInterval = setInterval(poll, 3000);
}

// ================================================
// TOAST NOTIFICATIONS HELPER
// ================================================
function showToast(message, type = 'info') {
    if (window.QXShell) return window.QXShell.toast(message, type);
    const existing = document.querySelector('.toast-notification');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.className = 'toast-notification';
    
    let icon = '<i class="fa-solid fa-circle-info" style="color: var(--primary);"></i>';
    if (type === 'success') icon = '<i class="fa-solid fa-circle-check" style="color: #10B981;"></i>';
    if (type === 'error' || type === 'danger') icon = '<i class="fa-solid fa-triangle-exclamation" style="color: #EF4444;"></i>';
    if (type === 'warning') icon = '<i class="fa-solid fa-triangle-exclamation" style="color: #F59E0B;"></i>';

    toast.innerHTML = `${icon} <span>${escapeHTML(message)}</span>`;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.transition = 'opacity 0.4s, transform 0.4s';
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(20px)';
        setTimeout(() => toast.remove(), 400);
    }, 4000);
}

// ================================================
// GENERATION STUDIO CONTROLLER
// ================================================
let genStudioInitialized = false;

function initGenerationStudio() {
    if (genStudioInitialized) return;
    genStudioInitialized = true;

    // Difficulty slider label
    const diffRange = document.getElementById('gen-difficulty-range');
    const diffVal = document.getElementById('gen-diff-val');
    const diffLabels = {
        '0': 'Auto (Flexible Multi-Level 1-5)',
        '1': '1 (Easy / Direct)',
        '2': '2 (Easy-Moderate)',
        '3': '3 (Moderate / NEET Standard)',
        '4': '4 (Advanced / JEE Main)',
        '5': '5 (Hard / Olympiad / Multi-Concept)'
    };
    if (diffRange && diffVal) {
        diffRange.addEventListener('input', () => {
            diffVal.textContent = diffLabels[diffRange.value] || diffRange.value;
        });
    }

    // Taxonomy cascading listeners
    const boardSel = document.getElementById('gen-board-sel');
    const classSel = document.getElementById('gen-class-sel');
    const subjectSel = document.getElementById('gen-subject-sel');
    const chapterSel = document.getElementById('gen-chapter-sel');
    const topicSel = document.getElementById('gen-topic-sel');
    const subtopicSel = document.getElementById('gen-subtopic-sel');
    const customSubtopicInput = document.getElementById('gen-custom-subtopic');

    if (boardSel) boardSel.addEventListener('change', loadGenSubjects);
    if (classSel) classSel.addEventListener('change', loadGenSubjects);
    if (subjectSel) subjectSel.addEventListener('change', loadGenChapters);
    if (chapterSel) chapterSel.addEventListener('change', () => {
        loadGenTopics();
        loadGenChapterSources();
    });
    if (topicSel) topicSel.addEventListener('change', loadGenSubtopics);
    if (subtopicSel) {
        subtopicSel.addEventListener('change', () => {
            const selectedText = subtopicSel.options[subtopicSel.selectedIndex]?.text;
            if (selectedText && subtopicSel.value) {
                if (customSubtopicInput) customSubtopicInput.value = selectedText;
            }
        });
    }

    // Generation triggers
    const startBtn = document.getElementById('start-generation-btn');
    if (startBtn) startBtn.addEventListener('click', handleStartGeneration);

    const planBtn = document.getElementById('start-plan-btn');
    if (planBtn) planBtn.addEventListener('click', handleGeneratePlan);

    const addRowBtn = document.getElementById('add-blueprint-row-btn');
    if (addRowBtn) addRowBtn.addEventListener('click', handleAddBlueprintRow);

    const closeBpBtn = document.getElementById('close-blueprint-btn');
    if (closeBpBtn) closeBpBtn.addEventListener('click', () => {
        const bpContainer = document.getElementById('blueprint-container');
        if (bpContainer) bpContainer.style.display = 'none';
    });

    const resetBpBtn = document.getElementById('reset-blueprint-btn');
    if (resetBpBtn) resetBpBtn.addEventListener('click', handleResetBlueprint);

    const approveExecBtn = document.getElementById('approve-execute-blueprint-btn');
    if (approveExecBtn) approveExecBtn.addEventListener('click', handleApproveAndExecuteBlueprint);

    document.getElementById('exemplar-import-btn')?.addEventListener('click', handleExemplarImport);
    document.getElementById('exemplar-open-review-btn')?.addEventListener('click', openExemplarReview);

    // Initialize HITL Taxonomy Review Modal
    initTaxonomyModal();

    // Initial load
    loadGenBoards();
    loadGenClasses();
}

async function loadGenBoards() {
    await fetchSupabaseData('/api/supabase/boards', 'gen-board-sel', 'Select Board / Branch');
}

async function loadGenClasses() {
    await fetchSupabaseData('/api/supabase/classes', 'gen-class-sel', 'Select Class');
}

async function loadGenSubjects() {
    const boardId = document.getElementById('gen-board-sel')?.value;
    const classId = document.getElementById('gen-class-sel')?.value;
    const subjectSel = document.getElementById('gen-subject-sel');
    if (!subjectSel) return;

    if (!boardId || !classId) {
        subjectSel.innerHTML = '<option value="">Select Board & Class first</option>';
        subjectSel.disabled = true;
        return;
    }
    await fetchSupabaseData(`/api/supabase/subjects?board_id=${boardId}&class_id=${classId}`, 'gen-subject-sel', 'Select Subject');
}

async function loadGenChapters() {
    const subjectId = document.getElementById('gen-subject-sel')?.value;
    const chapterSel = document.getElementById('gen-chapter-sel');
    if (!chapterSel) return;

    if (!subjectId) {
        chapterSel.innerHTML = '<option value="">Select Subject first</option>';
        chapterSel.disabled = true;
        return;
    }
    await fetchSupabaseData(`/api/supabase/chapters?subject_id=${subjectId}`, 'gen-chapter-sel', 'Select Chapter');
}

async function loadGenTopics() {
    const chapterId = document.getElementById('gen-chapter-sel')?.value;
    const topicSel = document.getElementById('gen-topic-sel');
    if (!topicSel) return;

    if (!chapterId) {
        topicSel.innerHTML = '<option value="">Select Chapter first</option>';
        topicSel.disabled = true;
        return;
    }
    await fetchSupabaseData(`/api/supabase/topics?chapter_id=${chapterId}`, 'gen-topic-sel', 'Select Topic');
}

async function loadGenSubtopics() {
    const topicId = document.getElementById('gen-topic-sel')?.value;
    const subtopicSel = document.getElementById('gen-subtopic-sel');
    if (!subtopicSel) return;

    if (!topicId) {
        subtopicSel.innerHTML = '<option value="">Select Topic first</option>';
        subtopicSel.disabled = true;
        return;
    }
    await fetchSupabaseData(`/api/supabase/subtopics?topic_id=${topicId}`, 'gen-subtopic-sel', 'Select Subtopic');
}

async function handleStartGeneration() {
    const chapterSel = document.getElementById('gen-chapter-sel');
    const topicSel = document.getElementById('gen-topic-sel');
    const subtopicSel = document.getElementById('gen-subtopic-sel');
    const customSubtopicInput = document.getElementById('gen-custom-subtopic');
    const qtypeSel = document.getElementById('gen-qtype-sel');
    const sectionSel = document.getElementById('gen-section-sel');
    const diffRange = document.getElementById('gen-difficulty-range');
    const numQInput = document.getElementById('gen-num-q');
    const modelSel = document.getElementById('gen-model-sel');

    const chapterId = chapterSel?.value || null;
    // Only real subtopic UUIDs are sent; a typed focus is passed as subtopic_name and resolved server-side.
    const subtopicId = (subtopicSel?.value && subtopicSel.value !== "") ? subtopicSel.value : null;
    const subtopicName = customSubtopicInput?.value || (subtopicSel?.options[subtopicSel.selectedIndex]?.text && subtopicSel.value ? subtopicSel.options[subtopicSel.selectedIndex].text : '');
    const chapterName = chapterSel?.options[chapterSel.selectedIndex]?.text && chapterSel.value ? chapterSel.options[chapterSel.selectedIndex].text : '';
    const topicName = (topicSel?.options[topicSel.selectedIndex]?.text && topicSel.value) ? topicSel.options[topicSel.selectedIndex].text : (chapterName || 'General');

    if (!chapterId && !subtopicId && !subtopicName) {
        alert('Please select at least a Chapter or enter a Target Subtopic name.');
        if (chapterSel && !chapterSel.disabled) chapterSel.focus();
        else customSubtopicInput?.focus();
        return;
    }

    const questionType = qtypeSel?.value || 'mixed';
    const sectionOption = sectionSel?.options[sectionSel?.selectedIndex];
    const rawSectionLabel = sectionOption?.value || 'auto';
    const sectionLabel = rawSectionLabel === 'auto' ? 'auto' : rawSectionLabel;
    const rawSectionIndex = parseInt(sectionOption?.getAttribute('data-index') || '-1', 10);
    const sectionIndex = rawSectionIndex >= 0 ? rawSectionIndex : null;
    const rawDiff = parseInt(diffRange?.value || '0', 10);
    const difficultyLevel = rawDiff > 0 ? rawDiff : null;
    const numQuestions = parseInt(numQInput?.value || '5', 10);
    const modelName = modelSel?.value || 'muse-spark-1.3-contributor';

    // 3-Tier Sources
    const sources = [];
    const tbTitle = document.getElementById('source-textbook-title')?.value.trim();
    const tbContent = document.getElementById('source-textbook-content')?.value.trim();
    if (tbTitle || tbContent) {
        sources.push({
            type: 'textbook',
            title: tbTitle || 'NCERT Textbook Truth',
            content: tbContent
        });
    }

    const pyqTitle = document.getElementById('source-pyq-title')?.value.trim();
    const pyqContent = document.getElementById('source-pyq-content')?.value.trim();
    if (pyqTitle || pyqContent) {
        sources.push({
            type: 'open_source_qa',
            title: pyqTitle || 'PYQ Exemplar Reference',
            content: pyqContent
        });
    }

    const privTitle = document.getElementById('source-private-title')?.value.trim();
    const privContent = document.getElementById('source-private-content')?.value.trim();
    if (privTitle || privContent) {
        sources.push({
            type: 'private_reference',
            title: privTitle || 'Coaching Pattern Reference',
            content: privContent
        });
    }

    const payload = {
        chapter_id: chapterId,
        subtopic_id: subtopicId,
        topic_name: topicName,
        subtopic_name: subtopicName,
        question_type: questionType,
        section_label: sectionLabel,
        section_index: sectionIndex,
        difficulty_level: difficultyLevel,
        num_questions: numQuestions,
        model_name: modelName,
        exam_target: document.getElementById('gen-exam-sel')?.value || 'mixed',
        sources: sources.length > 0 ? sources : null
    };

    const startBtn = document.getElementById('start-generation-btn');
    const statusMsg = document.getElementById('gen-status-msg');
    const statusText = document.getElementById('gen-status-text');

    const origBtnHtml = startBtn.innerHTML;
    startBtn.disabled = true;
    startBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating with Meta AI...';
    if (statusMsg) {
        statusMsg.style.display = 'block';
        if (statusText) statusText.textContent = `Prompting Meta model for ${numQuestions} ${questionType.toUpperCase()} questions...`;
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (res.ok && data.status === 'success') {
            const generatedQuestions = data.questions || [];
            showToast(`Successfully generated ${generatedQuestions.length} questions and auto-staged in Supabase!`, 'success');

            // Set global review questions
            currentExtractedQuestions = generatedQuestions;
            if (wizard) wizard.allCollectedQuestions = [...generatedQuestions];

            // Switch to review tab
            const reviewNavBtn = document.querySelector('.nav-btn[data-tab="review-tab"]');
            if (reviewNavBtn) reviewNavBtn.click();
            renderReviewQuestions(currentExtractedQuestions, subtopicName ? `${topicName} - ${subtopicName}` : topicName);
        } else {
            alert('Generation failed: ' + (data.detail || 'Unknown server error'));
            showToast('Generation failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Generation error:', err);
        alert('Network/API error during generation: ' + err.message);
        showToast('Error: ' + err.message, 'danger');
    } finally {
        startBtn.disabled = false;
        startBtn.innerHTML = origBtnHtml;
        if (statusMsg) statusMsg.style.display = 'none';
    }
}

// ================================================
// CHAPTER SOURCES & NCERT EXEMPLAR IMPORT
// ================================================
let genChapterSources = null;
let exemplarPollTimer = null;

function sourceChip(ok, label, href) {
    const icon = ok ? 'fa-circle-check' : 'fa-circle-minus';
    const cls = ok ? 'source-chip ok' : 'source-chip missing';
    const link = ok && href ? ` <a href="${escapeHtml(href)}" target="_blank" rel="noopener" title="Open source"><i class="fa-solid fa-arrow-up-right-from-square"></i></a>` : '';
    return `<span class="${cls}"><i class="fa-solid ${icon}"></i> ${label}${link}</span>`;
}

async function loadGenChapterSources() {
    const chapterId = document.getElementById('gen-chapter-sel')?.value;
    const body = document.getElementById('gen-chapter-sources-body');
    const panel = document.getElementById('exemplar-import-panel');
    genChapterSources = null;
    if (!body) return;
    if (!chapterId) {
        body.innerHTML = '<p class="muted-note">Select a chapter: its NCERT textbook and exemplar links are read from the chapter record automatically &mdash; no URLs to paste.</p>';
        if (panel) panel.style.display = 'none';
        return;
    }
    body.innerHTML = '<p class="muted-note"><i class="fa-solid fa-spinner fa-spin"></i> Checking chapter sources...</p>';
    try {
        const res = await fetch(`${API_BASE_URL}/api/chapters/${encodeURIComponent(chapterId)}/sources`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Failed to load chapter sources');
        genChapterSources = data;
        body.innerHTML = `
            <div class="source-chip-row">
                ${sourceChip(data.has_textbook, 'Textbook', data.textbook_url)}
                ${sourceChip(data.has_exemplar, 'Exemplar Questions', data.exemplar_questions_url)}
                ${sourceChip(data.has_exemplar_answers, 'Exemplar Answers', data.exemplar_answers_url)}
            </div>
            <div class="source-stats">
                <span><strong>${data.topics_count}</strong> topics</span>
                <span><strong>${data.subtopics_count}</strong> subtopics</span>
                <span><strong>${data.textbook_chunks_count}</strong> embedded chunks</span>
                <span><strong>${data.exemplar_staged_count}</strong> exemplar Qs staged</span>
            </div>
            <p class="muted-note">${data.has_textbook
                ? 'Generation, blueprints and taxonomy extraction use this chapter\'s textbook automatically. Only the sections relevant to the requested subtopics are sent to the model.'
                : 'No textbook link on this chapter: add <code>textbook_url</code> to the chapter row, or paste an excerpt under Extra References.'}</p>`;
        if (data.has_exemplar && data.exemplar_answers_inline) {
            body.insertAdjacentHTML('beforeend', '<p class="muted-note"><i class="fa-solid fa-circle-info"></i> Answers are read from the questions PDF (printed under each question).</p>');
        }
        if (panel) panel.style.display = data.has_exemplar ? 'block' : 'none';
        const reviewBtn = document.getElementById('exemplar-open-review-btn');
        if (reviewBtn) reviewBtn.style.display = data.exemplar_staged_count > 0 ? 'inline-flex' : 'none';
        if (data.has_exemplar && !data.has_exemplar_answers && !exemplarNoKeyChosen(chapterId)) {
            openExemplarAnswersModal(data);
        }
    } catch (err) {
        body.innerHTML = `<p class="muted-note" style="color: #EF4444;">Could not load chapter sources: ${escapeHtml(err.message)}</p>`;
        if (panel) panel.style.display = 'none';
    }
}

function setExemplarProgress(pct, text) {
    const wrap = document.getElementById('exemplar-progress');
    const bar = document.getElementById('exemplar-progress-bar');
    const label = document.getElementById('exemplar-progress-text');
    if (wrap) wrap.style.display = 'block';
    if (bar && typeof pct === 'number') bar.style.width = `${Math.max(0, Math.min(100, pct))}%`;
    if (label && text) label.textContent = text;
}

// ---- Missing exemplar answer key: ask once per chapter ----
function exemplarNoKeyChosen(chapterId) {
    try { return localStorage.getItem('exemplar_no_key_' + chapterId) === '1'; } catch (e) { return false; }
}

function openExemplarAnswersModal(sources) {
    const modal = document.getElementById('exemplar-answers-modal');
    if (!modal) return;
    document.getElementById('exemplar-answers-chapter').textContent = sources.chapter_name || 'This chapter';
    document.getElementById('exemplar-answers-error').style.display = 'none';
    document.getElementById('exemplar-answers-url').value = '';
    modal.dataset.chapterId = sources.chapter_id;
    modal.style.display = 'flex';
}

function closeExemplarAnswersModal() {
    const modal = document.getElementById('exemplar-answers-modal');
    if (modal) modal.style.display = 'none';
}

async function saveExemplarAnswers() {
    const modal = document.getElementById('exemplar-answers-modal');
    const chapterId = modal?.dataset.chapterId;
    const mode = document.querySelector('input[name="exemplar-answers-mode"]:checked')?.value || 'same';
    const errBox = document.getElementById('exemplar-answers-error');
    const btn = document.getElementById('exemplar-answers-save');
    if (!chapterId) return;
    if (mode === 'none') {
        try { localStorage.setItem('exemplar_no_key_' + chapterId, '1'); } catch (e) { /* private mode */ }
        closeExemplarAnswersModal();
        showToast('Import will work out answers from the textbook and park them for your review.', 'info');
        return;
    }
    const url = document.getElementById('exemplar-answers-url').value.trim();
    if (mode === 'url' && !url) {
        errBox.textContent = 'Paste the answers PDF link, or choose another option.';
        errBox.style.display = 'block';
        return;
    }
    btn.disabled = true;
    try {
        const res = await fetch(`${API_BASE_URL}/api/chapters/${encodeURIComponent(chapterId)}/exemplar-answers`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: mode === 'url' ? url : '', same_as_questions: mode === 'same' })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Could not save the answers link');
        closeExemplarAnswersModal();
        showToast(mode === 'same' ? 'Answers will be read from the questions PDF.' : 'Answers link saved.', 'success');
        loadGenChapterSources();
    } catch (err) {
        errBox.textContent = err.message;
        errBox.style.display = 'block';
    } finally {
        btn.disabled = false;
    }
}

function initExemplarAnswersModal() {
    document.getElementById('exemplar-answers-close')?.addEventListener('click', closeExemplarAnswersModal);
    document.getElementById('exemplar-answers-later')?.addEventListener('click', closeExemplarAnswersModal);
    document.getElementById('exemplar-answers-save')?.addEventListener('click', saveExemplarAnswers);
    document.querySelectorAll('input[name="exemplar-answers-mode"]').forEach(r => r.addEventListener('change', () => {
        const urlInput = document.getElementById('exemplar-answers-url');
        urlInput.disabled = document.querySelector('input[name="exemplar-answers-mode"]:checked')?.value !== 'url';
        if (!urlInput.disabled) urlInput.focus();
    }));
}
document.addEventListener('DOMContentLoaded', initExemplarAnswersModal);

async function handleExemplarImport() {
    const chapterId = document.getElementById('gen-chapter-sel')?.value;
    if (!chapterId || !genChapterSources?.has_exemplar) {
        showToast('Select a chapter that has exemplar links first.', 'warning');
        return;
    }
    if (!genChapterSources.has_exemplar_answers && !exemplarNoKeyChosen(chapterId)) {
        openExemplarAnswersModal(genChapterSources);
        return;
    }
    const btn = document.getElementById('exemplar-import-btn');
    const replace = document.getElementById('exemplar-replace-chk')?.checked || false;
    if (replace && !confirm('This deletes the previously staged exemplar questions for this chapter before re-importing. Continue?')) return;

    btn.disabled = true;
    setExemplarProgress(2, 'Starting exemplar import...');
    try {
        const res = await fetch(API_BASE_URL + '/api/exemplar/import', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chapter_id: chapterId,
                replace_existing: replace,
                meta_model: document.getElementById('gen-model-sel')?.value || null
            })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Could not start import');
        pollExemplarJob(data.job_id);
    } catch (err) {
        btn.disabled = false;
        setExemplarProgress(0, `Import failed to start: ${err.message}`);
        showToast('Exemplar import error: ' + err.message, 'danger');
    }
}

function pollExemplarJob(jobId) {
    clearTimeout(exemplarPollTimer);
    const btn = document.getElementById('exemplar-import-btn');
    const tick = async () => {
        try {
            const res = await fetch(`${API_BASE_URL}/api/exemplar/status/${jobId}`);
            const job = await res.json();
            if (!res.ok) throw new Error(job.detail || 'Status unavailable');
            setExemplarProgress(job.progress, job.message);
            if (job.status === 'completed') {
                btn.disabled = false;
                showToast(job.result?.message || 'Exemplar import completed.', 'success');
                loadGenChapterSources();
                return;
            }
            if (job.status === 'failed') {
                btn.disabled = false;
                showToast('Exemplar import failed: ' + (job.error || 'unknown error'), 'danger');
                return;
            }
            exemplarPollTimer = setTimeout(tick, 3000);
        } catch (err) {
            btn.disabled = false;
            setExemplarProgress(null, `Lost track of the import: ${err.message}`);
        }
    };
    tick();
}

async function openExemplarReview() {
    const reviewNavBtn = document.querySelector('.nav-btn[data-tab="review-tab"]');
    if (reviewNavBtn) reviewNavBtn.click();
    await loadAllStagedQuestions('all');
    const chapterId = document.getElementById('gen-chapter-sel')?.value || '';
    const sessionId = 'exemplar_' + chapterId.replace(/-/g, '').slice(0, 12);
    const select = document.getElementById('filter-session-select');
    if (select && Array.from(select.options).some(o => o.value === sessionId)) {
        select.value = sessionId;
        currentSessionFilter = sessionId;
        renderReviewQuestions(currentExtractedQuestions, 'NCERT Exemplar Import');
    }
}

// ================================================
// HITL CURRICULUM BLUEPRINTING & MASS GENERATION
// ================================================
let currentBlueprint = [];
let initialGeneratedBlueprint = [];
let blueprintTargetCount = 20;
let blueprintChapterContext = { id: '', name: '' };

// HITL Taxonomy Discovery State
let currentExtractedTaxonomy = [];
let pendingTaxonomyContext = {
    chapterId: '',
    chapterName: '',
    sources: [],
    modelName: 'muse-spark-1.3-contributor',
    totalQuestions: 20
};

function initTaxonomyModal() {
    const modal = document.getElementById('taxonomy-review-modal');
    const closeBtn = document.getElementById('close-taxonomy-modal-btn');
    const cancelBtn = document.getElementById('cancel-taxonomy-modal-btn');
    const addTopicBtn = document.getElementById('tax-add-topic-btn');
    const saveBtn = document.getElementById('save-taxonomy-modal-btn');

    if (closeBtn) closeBtn.onclick = () => { if (modal) modal.style.display = 'none'; };
    if (cancelBtn) cancelBtn.onclick = () => { if (modal) modal.style.display = 'none'; };
    if (addTopicBtn) addTopicBtn.onclick = handleAddTaxonomyTopic;
    if (saveBtn) saveBtn.onclick = handleSaveTaxonomyModal;
}

async function handleGeneratePlan() {
    const chapterSel = document.getElementById('gen-chapter-sel');
    const topicSel = document.getElementById('gen-topic-sel');
    const numQInput = document.getElementById('gen-num-q');
    const modelSel = document.getElementById('gen-model-sel');

    const chapterId = chapterSel?.value || null;
    const chapterName = chapterSel?.options[chapterSel.selectedIndex]?.text && chapterSel.value ? chapterSel.options[chapterSel.selectedIndex].text : '';
    const topicName = (topicSel?.options[topicSel.selectedIndex]?.text && topicSel.value) ? topicSel.options[topicSel.selectedIndex].text : (chapterName || 'General STEM');

    if (!chapterId && !chapterName) {
        alert('Please select at least a Chapter to generate a Curriculum Blueprint.');
        if (chapterSel && !chapterSel.disabled) chapterSel.focus();
        return;
    }

    const totalQuestions = parseInt(numQInput?.value || '20', 10);
    const modelName = modelSel?.value || 'muse-spark-1.3-contributor';
    const autoCount = document.getElementById('gen-auto-count-chk')?.checked || false;
    if (autoCount && !chapterId) {
        alert('Auto count needs a chapter.');
        return;
    }

    blueprintChapterContext = { id: chapterId, name: topicName };
    blueprintTargetCount = totalQuestions;

    // 3-Tier Sources
    const sources = [];
    const tbTitle = document.getElementById('source-textbook-title')?.value.trim();
    const tbContent = document.getElementById('source-textbook-content')?.value.trim();
    if (tbTitle || tbContent) {
        sources.push({ type: 'textbook', title: tbTitle || 'NCERT Textbook Truth', content: tbContent });
    }
    const pyqTitle = document.getElementById('source-pyq-title')?.value.trim();
    const pyqContent = document.getElementById('source-pyq-content')?.value.trim();
    if (pyqTitle || pyqContent) {
        sources.push({ type: 'open_source_qa', title: pyqTitle || 'PYQ Exemplar Reference', content: pyqContent });
    }
    const privTitle = document.getElementById('source-private-title')?.value.trim();
    const privContent = document.getElementById('source-private-content')?.value.trim();
    if (privTitle || privContent) {
        sources.push({ type: 'private_reference', title: privTitle || 'Coaching Pattern Reference', content: privContent });
    }

    // Step 1: Check if syllabus taxonomy exists in database for this chapter
    if (chapterId) {
        try {
            const checkRes = await fetch(API_BASE_URL + '/api/generation/check-taxonomy', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ chapter_id: chapterId })
            });
            const checkData = await checkRes.json();

            if (checkRes.ok && !checkData.has_taxonomy) {
                const proceedExtraction = confirm(
                    `No syllabus Topics or Subtopics found in database for "${topicName}".\n\n` +
                    `Would you like Meta AI to extract the official syllabus Topics & Subtopics from the chapter's textbook now?`
                );
                if (proceedExtraction) {
                    await handleExtractTaxonomy(chapterId, topicName, sources, modelName, totalQuestions);
                    return;
                }
            }
        } catch (err) {
            console.warn('Taxonomy check warning, proceeding to plan:', err);
        }
    }

    // Step 2: Proceed to direct blueprint generation
    await executePlanGeneration(chapterId, topicName, totalQuestions, sources, modelName, autoCount);
}

async function handleExtractTaxonomy(chapterId, chapterName, sources, modelName, totalQuestions) {
    pendingTaxonomyContext = {
        chapterId: chapterId,
        chapterName: chapterName,
        sources: sources,
        modelName: modelName,
        totalQuestions: totalQuestions
    };

    const planBtn = document.getElementById('start-plan-btn');
    const statusMsg = document.getElementById('gen-status-msg');
    const statusText = document.getElementById('gen-status-text');

    const origHtml = planBtn ? planBtn.innerHTML : '';
    if (planBtn) {
        planBtn.disabled = true;
        planBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Extracting Taxonomy...';
    }
    if (statusMsg) {
        statusMsg.style.display = 'block';
        if (statusText) statusText.textContent = `Meta AI is extracting official Topics & Subtopics from your Textbook Source for "${chapterName}"...`;
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/extract-taxonomy', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chapter_id: chapterId,
                chapter_name: chapterName,
                sources: sources.length > 0 ? sources : null,
                model_name: modelName
            })
        });

        const data = await res.json();
        if (res.ok && data.status === 'success') {
            currentExtractedTaxonomy = data.topics || [];
            showToast(`Extracted ${data.topics_count} topics and ${data.subtopics_count} subtopics from textbook source!`, 'success');

            // Open Taxonomy Review Modal
            const modal = document.getElementById('taxonomy-review-modal');
            const chapSpan = document.getElementById('tax-modal-chapter-name');
            if (chapSpan) chapSpan.textContent = chapterName;
            
            renderTaxonomyTree();
            if (modal) modal.style.display = 'flex';
        } else {
            alert('Taxonomy extraction failed: ' + (data.detail || 'Unknown server error'));
            showToast('Taxonomy extraction failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Taxonomy extraction error:', err);
        alert('Error extracting taxonomy: ' + err.message);
        showToast('Error: ' + err.message, 'danger');
    } finally {
        if (planBtn) {
            planBtn.disabled = false;
            planBtn.innerHTML = origHtml;
        }
        if (statusMsg) statusMsg.style.display = 'none';
    }
}

function renderTaxonomyTree() {
    const container = document.getElementById('taxonomy-tree-container');
    if (!container) return;

    if (!currentExtractedTaxonomy || currentExtractedTaxonomy.length === 0) {
        container.innerHTML = '<div style="text-align: center; padding: 20px; color: var(--text-muted);">No topics defined. Click "+ Add Topic" to add one.</div>';
        return;
    }

    container.innerHTML = currentExtractedTaxonomy.map((topic, tIdx) => {
        const tName = topic.name || '';
        const subs = topic.subtopics || [];

        const subHtml = subs.map((sub, sIdx) => {
            const sName = typeof sub === 'object' ? (sub.name || '') : sub;
            const focus = typeof sub === 'object' && Array.isArray(sub.focus_concepts) ? sub.focus_concepts.join(', ') : '';

            return `
                <div class="tax-subtopic-row" data-topic-idx="${tIdx}" data-sub-idx="${sIdx}" style="display: flex; gap: 8px; align-items: center; margin-bottom: 8px; background: rgba(0,0,0,0.25); padding: 8px 10px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.06);">
                    <div style="font-size: 11px; color: var(--text-muted); width: 24px; text-align: center; font-weight: bold;">${sIdx + 1}.</div>
                    <div style="flex: 1.3;">
                        <input type="text" class="tax-subtopic-name" value="${escapeHtml(sName)}" placeholder="Subtopic Name (e.g. Lens Maker Formula)" style="width: 100%; font-size: 12px; padding: 5px 8px;">
                    </div>
                    <div style="flex: 1.1;">
                        <input type="text" class="tax-subtopic-focus" value="${escapeHtml(focus)}" placeholder="Focus concepts (comma-separated)" style="width: 100%; font-size: 11px; padding: 5px 8px; color: #818CF8;">
                    </div>
                    <button class="btn btn-sm btn-outline" style="color: #EF4444; border-color: rgba(239,68,68,0.3); padding: 4px 8px;" onclick="handleDeleteTaxonomySubtopic(${tIdx}, ${sIdx})" title="Delete subtopic">
                        <i class="fa-solid fa-trash-can"></i>
                    </button>
                </div>
            `;
        }).join('');

        return `
            <div class="tax-topic-card" data-topic-idx="${tIdx}" style="background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(99, 102, 241, 0.3); border-radius: 8px; padding: 14px;">
                <div style="display: flex; gap: 10px; align-items: center; margin-bottom: 12px;">
                    <div style="font-size: 12px; font-weight: bold; color: var(--primary);"><i class="fa-solid fa-folder-open"></i> Topic ${tIdx + 1}:</div>
                    <input type="text" class="tax-topic-name" value="${escapeHtml(tName)}" placeholder="Topic Name (e.g. Refraction of Light)" style="flex: 1; font-weight: 600; font-size: 13px; padding: 6px 10px;">
                    <button class="btn btn-sm btn-outline" style="color: #EF4444; border-color: rgba(239,68,68,0.3); padding: 4px 8px;" onclick="handleDeleteTaxonomyTopic(${tIdx})" title="Delete topic">
                        <i class="fa-solid fa-trash-can"></i>
                    </button>
                </div>

                <div class="tax-subtopics-list" style="margin-left: 12px; margin-bottom: 10px;">
                    ${subHtml || '<div style="color: var(--text-muted); font-size: 11px; margin-bottom: 8px;">No subtopics. Click below to add one.</div>'}
                </div>

                <div style="margin-left: 12px;">
                    <button class="btn btn-sm btn-outline" onclick="handleAddTaxonomySubtopic(${tIdx})" style="font-size: 11px; padding: 3px 8px;">
                        <i class="fa-solid fa-plus"></i> Add Subtopic
                    </button>
                </div>
            </div>
        `;
    }).join('');
}

function syncTaxonomyFromDOM() {
    const topicCards = document.querySelectorAll('.tax-topic-card');
    const synced = [];

    topicCards.forEach(card => {
        const topInput = card.querySelector('.tax-topic-name');
        const topName = topInput ? topInput.value.trim() : '';
        if (!topName) return;

        const subRows = card.querySelectorAll('.tax-subtopic-row');
        const subs = [];

        subRows.forEach(row => {
            const subInput = row.querySelector('.tax-subtopic-name');
            const focusInput = row.querySelector('.tax-subtopic-focus');
            const subName = subInput ? subInput.value.trim() : '';
            if (!subName) return;

            const focusArr = (focusInput ? focusInput.value : '').split(',').map(s => s.trim()).filter(Boolean);
            subs.push({
                name: subName,
                focus_concepts: focusArr
            });
        });

        synced.push({
            name: topName,
            subtopics: subs
        });
    });

    currentExtractedTaxonomy = synced;
    return synced;
}

function handleAddTaxonomyTopic() {
    syncTaxonomyFromDOM();
    currentExtractedTaxonomy.push({
        name: 'New Chapter Topic',
        subtopics: [
            { name: 'Core Subtopic 1', focus_concepts: [] }
        ]
    });
    renderTaxonomyTree();
}

function handleDeleteTaxonomyTopic(tIdx) {
    syncTaxonomyFromDOM();
    if (tIdx >= 0 && tIdx < currentExtractedTaxonomy.length) {
        currentExtractedTaxonomy.splice(tIdx, 1);
        renderTaxonomyTree();
    }
}

function handleAddTaxonomySubtopic(tIdx) {
    syncTaxonomyFromDOM();
    if (tIdx >= 0 && tIdx < currentExtractedTaxonomy.length) {
        if (!currentExtractedTaxonomy[tIdx].subtopics) currentExtractedTaxonomy[tIdx].subtopics = [];
        currentExtractedTaxonomy[tIdx].subtopics.push({
            name: `New Subtopic ${currentExtractedTaxonomy[tIdx].subtopics.length + 1}`,
            focus_concepts: []
        });
        renderTaxonomyTree();
    }
}

function handleDeleteTaxonomySubtopic(tIdx, sIdx) {
    syncTaxonomyFromDOM();
    if (tIdx >= 0 && tIdx < currentExtractedTaxonomy.length) {
        const subs = currentExtractedTaxonomy[tIdx].subtopics;
        if (subs && sIdx >= 0 && sIdx < subs.length) {
            subs.splice(sIdx, 1);
            renderTaxonomyTree();
        }
    }
}

async function handleSaveTaxonomyModal() {
    const topics = syncTaxonomyFromDOM();
    if (!topics || topics.length === 0) {
        alert('Please define at least one Topic with Subtopics before saving.');
        return;
    }

    const chapterId = pendingTaxonomyContext.chapterId;
    if (!chapterId) {
        alert('No chapter selected.');
        return;
    }

    const modal = document.getElementById('taxonomy-review-modal');
    const saveBtn = document.getElementById('save-taxonomy-modal-btn');
    const statusDiv = document.getElementById('tax-modal-status');

    if (saveBtn) saveBtn.disabled = true;
    if (statusDiv) statusDiv.style.display = 'block';

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/save-taxonomy', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chapter_id: chapterId,
                topics: topics
            })
        });

        const data = await res.json();
        if (res.ok && data.status === 'success') {
            showToast('Taxonomy saved to database! Generating Curriculum Blueprint...', 'success');
            if (modal) modal.style.display = 'none';

            // Refresh topics dropdown in Generation Studio
            loadGenTopics();

            // Seamlessly generate blueprint with the new taxonomy
            await executePlanGeneration(
                pendingTaxonomyContext.chapterId,
                pendingTaxonomyContext.chapterName,
                pendingTaxonomyContext.totalQuestions,
                pendingTaxonomyContext.sources,
                pendingTaxonomyContext.modelName
            );
        } else {
            alert('Failed to save taxonomy: ' + (data.detail || 'Unknown server error'));
            showToast('Save failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Save taxonomy error:', err);
        alert('Error saving taxonomy: ' + err.message);
        showToast('Error: ' + err.message, 'danger');
    } finally {
        if (saveBtn) saveBtn.disabled = false;
        if (statusDiv) statusDiv.style.display = 'none';
    }
}

async function executePlanGeneration(chapterId, chapterName, totalQuestions, sources, modelName, autoCount = false) {
    const planBtn = document.getElementById('start-plan-btn');
    const statusMsg = document.getElementById('gen-status-msg');
    const statusText = document.getElementById('gen-status-text');

    const origHtml = planBtn ? planBtn.innerHTML : '';
    if (planBtn) {
        planBtn.disabled = true;
        planBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Planning Blueprint...';
    }
    if (statusMsg) {
        statusMsg.style.display = 'block';
        if (statusText) statusText.textContent = `Meta AI is architecting a curriculum blueprint for ${totalQuestions} questions across syllabus...`;
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/plan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chapter_id: chapterId,
                chapter_name: chapterName,
                total_questions: autoCount ? null : totalQuestions,
                auto_count: autoCount,
                sources: sources && sources.length > 0 ? sources : null,
                model_name: modelName
            })
        });

        const data = await res.json();
        if (res.ok && data.status === 'success') {
            currentBlueprint = data.blueprint || [];
            if (autoCount) {
                blueprintTargetCount = data.total_questions || 0;
                showToast(data.message, 'info');
                if (!currentBlueprint.length) return;
            }
            initialGeneratedBlueprint = JSON.parse(JSON.stringify(currentBlueprint));
            showToast(`Generated blueprint with ${currentBlueprint.length} quota slots totaling ${data.total_questions} questions!`, 'success');

            const container = document.getElementById('blueprint-container');
            if (container) {
                container.style.display = 'block';
                renderBlueprintTable();
                container.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        } else {
            alert('Blueprint planning failed: ' + (data.detail || 'Unknown error'));
            showToast('Planning failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Plan generation error:', err);
        alert('Network/API error during blueprint planning: ' + err.message);
        showToast('Error: ' + err.message, 'danger');
    } finally {
        if (planBtn) {
            planBtn.disabled = false;
            planBtn.innerHTML = origHtml;
        }
        if (statusMsg) statusMsg.style.display = 'none';
    }
}

function renderBlueprintTable() {
    const tbody = document.getElementById('blueprint-table-body');
    if (!tbody) return;

    if (!currentBlueprint || currentBlueprint.length === 0) {
        tbody.innerHTML = '<tr><td colspan="10" style="text-align: center; padding: 20px; color: var(--text-muted);">No blueprint slots defined. Click "+ Add Slot" to create a quota.</td></tr>';
        updateBlueprintTotals();
        return;
    }

    tbody.innerHTML = currentBlueprint.map((slot, idx) => {
        const slotNum = idx + 1;
        const topicName = slot.topic_name || blueprintChapterContext.name || '';
        const subtopicName = slot.subtopic_name || '';
        const focusStr = Array.isArray(slot.focus_concepts) ? slot.focus_concepts.join(', ') : (slot.focus_concepts || '');
        const isHybridChecked = slot.is_hybrid ? 'checked' : '';

        return `
            <tr data-slot-index="${idx}" style="border-bottom: 1px solid rgba(255,255,255,0.06);">
                <td style="padding: 8px 6px; text-align: center; font-weight: 600; color: var(--text-muted);">${slotNum}</td>
                <td style="padding: 8px 6px;">
                    <input type="text" class="bp-input bp-topic" value="${escapeHtml(topicName)}" placeholder="Topic Name" style="width: 100%; font-size: 11px; padding: 4px 6px;">
                </td>
                <td style="padding: 8px 6px;">
                    <input type="text" class="bp-input bp-subtopic" value="${escapeHtml(subtopicName)}" placeholder="Subtopic Name" style="width: 100%; font-size: 11px; padding: 4px 6px;">
                </td>
                <td style="padding: 8px 6px;">
                    <select class="bp-input bp-type" style="width: 100%; font-size: 11px; padding: 4px 4px;">
                        <option value="mcq" ${slot.question_type === 'mcq' ? 'selected' : ''}>MCQ</option>
                        <option value="theory" ${slot.question_type === 'theory' ? 'selected' : ''}>Theory</option>
                        <option value="tof" ${slot.question_type === 'tof' ? 'selected' : ''}>TOF</option>
                        <option value="mtf" ${slot.question_type === 'mtf' ? 'selected' : ''}>MTF</option>
                    </select>
                </td>
                <td style="padding: 8px 6px;">
                    <select class="bp-input bp-section" style="width: 100%; font-size: 11px; padding: 4px 4px;">
                        <option value="Section A" data-index="0" ${slot.section_label === 'Section A' ? 'selected' : ''}>Section A</option>
                        <option value="Section B" data-index="1" ${slot.section_label === 'Section B' ? 'selected' : ''}>Section B</option>
                        <option value="Section C" data-index="2" ${slot.section_label === 'Section C' ? 'selected' : ''}>Section C</option>
                        <option value="Section D" data-index="3" ${slot.section_label === 'Section D' ? 'selected' : ''}>Section D</option>
                    </select>
                </td>
                <td style="padding: 8px 4px; text-align: center;">
                    <input type="number" class="bp-input bp-diff" min="1" max="5" value="${slot.difficulty_level || 3}" style="width: 46px; text-align: center; font-size: 11px; padding: 4px 2px;">
                </td>
                <td style="padding: 8px 4px; text-align: center;">
                    <input type="number" class="bp-input bp-count" min="1" max="50" value="${slot.count || 1}" style="width: 50px; text-align: center; font-size: 11px; font-weight: bold; color: var(--primary); padding: 4px 2px;" oninput="updateBlueprintTotals()">
                </td>
                <td style="padding: 8px 6px;">
                    <input type="text" class="bp-input bp-focus" value="${escapeHtml(focusStr)}" placeholder="e.g. lens_formula, critical_angle" style="width: 100%; font-size: 11px; padding: 4px 6px;">
                </td>
                <td style="padding: 8px 4px; text-align: center;">
                    <input type="checkbox" class="bp-input bp-hybrid" ${isHybridChecked} style="cursor: pointer;">
                </td>
                <td style="padding: 8px 4px; text-align: center;">
                    <button class="btn btn-sm btn-outline" style="color: #EF4444; border-color: rgba(239,68,68,0.3); padding: 2px 6px;" onclick="handleDeleteBlueprintRow(${idx})" title="Delete slot">
                        <i class="fa-solid fa-trash-can"></i>
                    </button>
                </td>
            </tr>
        `;
    }).join('');

    updateBlueprintTotals();
}

function updateBlueprintTotals() {
    const rows = document.querySelectorAll('#blueprint-table-body tr');
    let totalCount = 0;

    rows.forEach(tr => {
        const countInput = tr.querySelector('.bp-count');
        if (countInput) {
            const val = parseInt(countInput.value, 10);
            if (!isNaN(val) && val > 0) totalCount += val;
        }
    });

    const totalSpan = document.getElementById('blueprint-total-count');
    const targetSpan = document.getElementById('blueprint-target-count');
    const pill = document.getElementById('blueprint-quota-pill');

    if (totalSpan) totalSpan.textContent = totalCount;
    if (targetSpan) targetSpan.textContent = blueprintTargetCount;

    if (pill) {
        if (totalCount === blueprintTargetCount) {
            pill.style.background = 'rgba(16, 185, 129, 0.15)';
            pill.style.color = '#10B981';
            pill.style.borderColor = 'rgba(16, 185, 129, 0.4)';
        } else {
            pill.style.background = 'rgba(245, 158, 11, 0.15)';
            pill.style.color = '#F59E0B';
            pill.style.borderColor = 'rgba(245, 158, 11, 0.4)';
        }
    }
}

function syncCurrentBlueprintFromDOM() {
    const rows = document.querySelectorAll('#blueprint-table-body tr');
    const updated = [];

    rows.forEach((tr, idx) => {
        const topicInput = tr.querySelector('.bp-topic');
        const subtopicInput = tr.querySelector('.bp-subtopic');
        const typeSel = tr.querySelector('.bp-type');
        const secSel = tr.querySelector('.bp-section');
        const diffInput = tr.querySelector('.bp-diff');
        const countInput = tr.querySelector('.bp-count');
        const focusInput = tr.querySelector('.bp-focus');
        const hybridCheckbox = tr.querySelector('.bp-hybrid');

        if (!subtopicInput) return;

        const origSlot = currentBlueprint[idx] || {};
        const focusArr = (focusInput?.value || '').split(',').map(s => s.trim()).filter(Boolean);
        const secOpt = secSel?.options[secSel?.selectedIndex];
        const secIndex = parseInt(secOpt?.getAttribute('data-index') || '1', 10);

        updated.push({
            slot_index: idx + 1,
            topic_name: topicInput?.value.trim() || origSlot.topic_name || blueprintChapterContext.name || 'General STEM',
            subtopic_id: origSlot.subtopic_id || '',
            subtopic_name: subtopicInput.value.trim() || `Subtopic ${idx + 1}`,
            question_type: typeSel?.value || 'mcq',
            section_label: secSel?.value || 'Section B',
            section_index: secIndex,
            difficulty_level: parseInt(diffInput?.value || '3', 10),
            count: parseInt(countInput?.value || '1', 10),
            focus_concepts: focusArr,
            is_hybrid: Boolean(hybridCheckbox?.checked)
        });
    });

    currentBlueprint = updated;
    return updated;
}

function handleAddBlueprintRow() {
    syncCurrentBlueprintFromDOM();
    currentBlueprint.push({
        slot_index: currentBlueprint.length + 1,
        topic_name: blueprintChapterContext.name || 'General STEM',
        subtopic_id: '',
        subtopic_name: 'Custom Target Concept Slot',
        question_type: 'mcq',
        section_label: 'Section B',
        section_index: 1,
        difficulty_level: 3,
        count: 2,
        focus_concepts: [],
        is_hybrid: false
    });
    renderBlueprintTable();
}

function handleDeleteBlueprintRow(idx) {
    syncCurrentBlueprintFromDOM();
    if (idx >= 0 && idx < currentBlueprint.length) {
        currentBlueprint.splice(idx, 1);
        renderBlueprintTable();
    }
}

function handleResetBlueprint() {
    if (initialGeneratedBlueprint && initialGeneratedBlueprint.length > 0) {
        currentBlueprint = JSON.parse(JSON.stringify(initialGeneratedBlueprint));
        renderBlueprintTable();
        showToast('Reset blueprint to initial AI plan.', 'info');
    }
}

async function handleApproveAndExecuteBlueprint() {
    const blueprint = syncCurrentBlueprintFromDOM();
    if (!blueprint || blueprint.length === 0) {
        alert('Please add at least one blueprint slot before generating.');
        return;
    }

    const totalCount = blueprint.reduce((acc, row) => acc + (row.count || 0), 0);
    const modelSel = document.getElementById('gen-model-sel');
    const modelName = modelSel?.value || 'muse-spark-1.3-contributor';

    // 3-Tier Sources
    const sources = [];
    const tbTitle = document.getElementById('source-textbook-title')?.value.trim();
    const tbContent = document.getElementById('source-textbook-content')?.value.trim();
    if (tbTitle || tbContent) {
        sources.push({ type: 'textbook', title: tbTitle || 'NCERT Textbook Truth', content: tbContent });
    }
    const pyqTitle = document.getElementById('source-pyq-title')?.value.trim();
    const pyqContent = document.getElementById('source-pyq-content')?.value.trim();
    if (pyqTitle || pyqContent) {
        sources.push({ type: 'open_source_qa', title: pyqTitle || 'PYQ Exemplar Reference', content: pyqContent });
    }
    const privTitle = document.getElementById('source-private-title')?.value.trim();
    const privContent = document.getElementById('source-private-content')?.value.trim();
    if (privTitle || privContent) {
        sources.push({ type: 'private_reference', title: privTitle || 'Coaching Pattern Reference', content: privContent });
    }

    const execBtn = document.getElementById('approve-execute-blueprint-btn');
    const statusMsg = document.getElementById('blueprint-status-msg');
    const statusText = document.getElementById('blueprint-status-text');

    const origHtml = execBtn.innerHTML;
    execBtn.disabled = true;
    execBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Executing Batches...';
    if (statusMsg) {
        statusMsg.style.display = 'block';
        if (statusText) statusText.textContent = `Executing chunked generation for ${totalCount} questions across ${blueprint.length} blueprint slots...`;
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/execute-plan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chapter_id: blueprintChapterContext.id,
                chapter_name: blueprintChapterContext.name,
                blueprint: blueprint,
                sources: sources.length > 0 ? sources : null,
                model_name: modelName,
                exam_target: document.getElementById('gen-exam-sel')?.value || 'mixed',
                max_chunk_size: 15
            })
        });

        // Strict error checking before JSON parse to prevent HTML/502 Bad Gateway crashes
        if (!res.ok) {
            const errorText = await res.text();
            console.error(`Server error response (${res.status}):`, errorText);
            alert(`Server error (${res.status}). Check backend logs.`);
            showToast(`Server error (${res.status}). Check backend logs.`, 'danger');
            throw new Error(`Server error (${res.status}). Check backend logs.`);
        }

        const data = await res.json();

        // Case A: Background task execution (Non-blocking)
        if (data.status === 'processing') {
            const sessionId = data.session_id;
            const targetQuestions = data.total_planned || totalCount;
            showToast(`Blueprint generation started in background (${targetQuestions} questions)...`, 'info');

            // Progressive background polling loop
            let pollAttempts = 0;
            const maxPollAttempts = 100; // 5 minutes max (3s interval)
            let finalQuestions = [];

            while (pollAttempts < maxPollAttempts) {
                await new Promise(r => setTimeout(r, 3000));
                pollAttempts++;

                try {
                    const sessionRes = await fetch(API_BASE_URL + `/api/generation/session/${sessionId}`);
                    if (sessionRes.ok) {
                        const sessionData = await sessionRes.json();
                        const stagedCount = sessionData.count || 0;
                        finalQuestions = sessionData.questions || [];

                        if (statusText) {
                            statusText.textContent = `Generating & staging questions in background: ${stagedCount} of ${targetQuestions} completed...`;
                        }

                        // If all expected questions are generated
                        if (stagedCount >= targetQuestions && targetQuestions > 0) {
                            break;
                        }
                    }
                } catch (pollErr) {
                    console.warn('Session poll check warning:', pollErr);
                }
            }

            if (finalQuestions.length > 0) {
                showToast(`Successfully generated ${finalQuestions.length} questions from blueprint and staged in Supabase!`, 'success');
                currentExtractedQuestions = finalQuestions;
                if (wizard) wizard.allCollectedQuestions = [...finalQuestions];

                // Switch to review tab
                const reviewNavBtn = document.querySelector('.nav-btn[data-tab="review-tab"]');
                if (reviewNavBtn) reviewNavBtn.click();
                renderReviewQuestions(currentExtractedQuestions, `Blueprint: ${blueprintChapterContext.name}`);
            } else {
                showToast('Background generation in progress. Check Supabase or Review tab shortly.', 'info');
            }
        }
        // Case B: Synchronous immediate execution fallback
        else if (data.status === 'success') {
            const questions = data.questions || [];
            showToast(`Successfully generated ${questions.length} questions from blueprint and auto-staged in Supabase!`, 'success');

            currentExtractedQuestions = questions;
            if (wizard) wizard.allCollectedQuestions = [...questions];

            // Switch to review tab
            const reviewNavBtn = document.querySelector('.nav-btn[data-tab="review-tab"]');
            if (reviewNavBtn) reviewNavBtn.click();
            renderReviewQuestions(currentExtractedQuestions, `Blueprint: ${blueprintChapterContext.name}`);
        } else {
            alert('Blueprint execution failed: ' + (data.detail || 'Unknown server error'));
            showToast('Execution failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Blueprint execution error:', err);
        showToast('Error: ' + err.message, 'danger');
    } finally {
        execBtn.disabled = false;
        execBtn.innerHTML = origHtml;
        if (statusMsg) statusMsg.style.display = 'none';
    }
}

// ================================================
// REVIEW FILTER & QUEUE CONTROLLER
// ================================================
function initReviewFilterEvents() {
    const filterBtns = document.querySelectorAll('.review-filter-group .filter-pill');
    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            filterBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentReviewFilter = btn.getAttribute('data-filter') || 'all';
            renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
        });
    });

    const fetchQueueBtn = document.getElementById('fetch-manual-queue-btn');
    if (fetchQueueBtn) {
        fetchQueueBtn.addEventListener('click', async () => {
            await loadAllStagedQuestions('all');
        });
    }

    const selectAllBtn = document.getElementById('select-all-visible-btn') || document.getElementById('select-all-failed-btn');
    if (selectAllBtn) {
        selectAllBtn.addEventListener('click', handleSelectAllVisibleToggle);
    }

    const bulkApproveBtn = document.getElementById('bulk-approve-btn');
    if (bulkApproveBtn) {
        bulkApproveBtn.addEventListener('click', handleBulkApproveSubmit);
    }

    const resendBtn = document.getElementById('resend-selected-btn');
    if (resendBtn) {
        resendBtn.addEventListener('click', openResendModal);
    }

    const confirmResendBtn = document.getElementById('confirm-resend-btn');
    if (confirmResendBtn) {
        confirmResendBtn.addEventListener('click', handleResendSelectedSubmit);
    }

    const closeResendModalBtn = document.getElementById('close-resend-modal-btn');
    if (closeResendModalBtn) {
        closeResendModalBtn.addEventListener('click', closeResendModal);
    }

    const cancelResendModalBtn = document.getElementById('cancel-resend-modal-btn');
    if (cancelResendModalBtn) {
        cancelResendModalBtn.addEventListener('click', closeResendModal);
    }

    const bulkAutoFixBtn = document.getElementById('bulk-auto-fix-btn');
    if (bulkAutoFixBtn) {
        bulkAutoFixBtn.addEventListener('click', handleBulkAutoFixSubmit);
    }

    const promoteSelectedBtn = document.getElementById('promote-selected-btn');
    if (promoteSelectedBtn) {
        promoteSelectedBtn.addEventListener('click', handlePromoteSelectedSubmit);
    }

    const blindCheckBtn = document.getElementById('blind-check-btn');
    if (blindCheckBtn) {
        blindCheckBtn.addEventListener('click', handleBlindCheckSubmit);
    }

    const promoteAllBtn = document.getElementById('promote-all-btn');
    if (promoteAllBtn) {
        promoteAllBtn.addEventListener('click', handlePromoteAllVerifiedSubmit);
    }

    const submitBatchBtn = document.getElementById('submit-batch-verify-btn');
    if (submitBatchBtn) {
        submitBatchBtn.addEventListener('click', handleBatchVerificationSubmit);
    }

    document.getElementById('relink-subtopics-btn')?.addEventListener('click', handleRelinkSubtopicsSubmit);
    document.getElementById('requeue-latex-btn')?.addEventListener('click', async () => {
        try {
            const res = await fetch(API_BASE_URL + '/api/generation/requeue-latex-failures', { method: 'POST' });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Reset failed');
            showToast(data.message, data.reset_count ? 'success' : 'info');
            if (data.reset_count) await loadAllStagedQuestions('all');
        } catch (err) {
            showToast('Reset LaTeX failures error: ' + err.message, 'danger');
        }
    });

    const sessionFilterSelect = document.getElementById('filter-session-select');
    if (sessionFilterSelect) {
        sessionFilterSelect.addEventListener('change', () => {
            currentSessionFilter = sessionFilterSelect.value || 'all';
            renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
        });
    }

    const deleteSelectedBtn = document.getElementById('delete-selected-btn');
    if (deleteSelectedBtn) {
        deleteSelectedBtn.addEventListener('click', openDeleteConfirmModal);
    }

    const closeDeleteModalBtn = document.getElementById('close-delete-modal-btn');
    if (closeDeleteModalBtn) {
        closeDeleteModalBtn.addEventListener('click', closeDeleteConfirmModal);
    }

    const cancelDeleteModalBtn = document.getElementById('cancel-delete-modal-btn');
    if (cancelDeleteModalBtn) {
        cancelDeleteModalBtn.addEventListener('click', closeDeleteConfirmModal);
    }

    const confirmDeleteBtn = document.getElementById('confirm-delete-btn');
    if (confirmDeleteBtn) {
        confirmDeleteBtn.addEventListener('click', handleConfirmDeleteSelected);
    }
}

function handleSelectAllVisibleToggle() {
    const visibleCheckboxes = Array.from(document.querySelectorAll('#questions-list-container .q-select-checkbox:not([disabled])'));
    if (visibleCheckboxes.length === 0) {
        showToast('No selectable questions currently displayed.', 'info');
        return;
    }

    const allChecked = visibleCheckboxes.every(cb => cb.checked);
    visibleCheckboxes.forEach(cb => {
        cb.checked = !allChecked;
        const targetId = cb.getAttribute('data-id');
        if (targetId) {
            if (!allChecked) {
                selectedReviewQuestionIds.add(targetId);
            } else {
                selectedReviewQuestionIds.delete(targetId);
            }
        }
    });

    updateSelectedReviewCounts();
}

// Maps a /api/generation/staged-questions row onto the review-card shape (shared by all staged views).
function formatStagedRow(r) {
    const qdata = r.question_data || {};
    return {
        id: r.id,
        staged_id: r.id,
        question_number: r.question_number || qdata.question_number || '1',
        question_text: qdata.question_text || '',
        question_type: qdata.question_type || 'mcq',
        options: qdata.options || [],
        answer_key: qdata.answer_key || qdata.correct_answer || '',
        explanation: qdata.explanation || null,
        verified: r.verified,
        verification_batch_id: r.verification_batch_id || null,
        verification_data: r.verification_data || {},
        sources: r.sources || [],
        session_id: r.session_id,
        video_id: r.video_id || null,
        topic_id: r.topic_id || null,
        video_title: r.video_title || null,
        topic_name: r.topic_name || null,
        subtopic_id: qdata.subtopic_id || null,
        subtopic_name: r.subtopic_name || null,
        subtopic_topic_name: r.subtopic_topic_name || null,
        chapter_id: qdata.chapter_id || null,
        subject: qdata.subject || null,
        source_kind: qdata.source_kind || null,
        has_figure: qdata.has_figure || false,
        figure_url: qdata.figure_url || null,
        import_notes: qdata.import_notes || [],
        created_at: r.created_at
    };
}

async function loadAllStagedQuestions(statusFilter = 'all') {
    const fetchBtn = document.getElementById('fetch-manual-queue-btn');
    const origHtml = fetchBtn ? fetchBtn.innerHTML : '';
    if (fetchBtn) {
        fetchBtn.disabled = true;
        fetchBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Loading...';
    }

    try {
        const res = await fetch(API_BASE_URL + `/api/generation/staged-questions?status=${encodeURIComponent(statusFilter)}`);
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            const rawQuestions = data.questions || [];
            const formattedList = rawQuestions.map(formatStagedRow);

            currentExtractedQuestions = formattedList;
            
            // Set active filter to 'all' and render
            currentReviewFilter = 'all';
            const filterBtns = document.querySelectorAll('.review-filter-group .filter-pill');
            filterBtns.forEach(b => {
                if (b.getAttribute('data-filter') === 'all') b.classList.add('active');
                else b.classList.remove('active');
            });

            renderReviewQuestions(currentExtractedQuestions, 'Staged Questions (Supabase)');
            showToast(`Loaded ${formattedList.length} staged question(s) from Supabase.`, formattedList.length > 0 ? 'success' : 'info');

            // Refresh top-nav badge for items needing review
            loadManualReviewQueue();

            return formattedList.length;
        } else {
            showToast('Failed to fetch staged questions: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Failed to load staged questions:', err);
        showToast('Error fetching staged questions: ' + err.message, 'danger');
    } finally {
        if (fetchBtn) {
            fetchBtn.disabled = false;
            fetchBtn.innerHTML = origHtml || '<i class="fa-solid fa-cloud-arrow-down"></i> Fetch staged';
        }
    }
    return 0;
}

async function handleBulkApproveSubmit() {
    const targetIds = Array.from(selectedReviewQuestionIds).filter(id => {
        const q = currentExtractedQuestions.find(item => (item.staged_id || item.id) === id);
        return q && (q.verified !== true && q.verified !== 'true');
    });

    if (targetIds.length === 0) {
        showToast('Please select at least one unverified or failed question to approve.', 'warning');
        return;
    }

    const btn = document.getElementById('bulk-approve-btn');
    const origHtml = btn ? btn.innerHTML : '';
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Approving (${targetIds.length})...`;
    }

    let successCount = 0;
    let failCount = 0;

    try {
        const results = await Promise.allSettled(
            targetIds.map(async (stagedId) => {
                const q = currentExtractedQuestions.find(item => (item.staged_id || item.id) === stagedId) || {};
                const payload = {
                    approve: true,
                    question_text: q.question_text,
                    options: q.options,
                    answer_key: q.answer_key,
                    explanation: q.explanation,
                    question_type: q.question_type,
                    review_notes: 'Approved via Bulk Action'
                };
                const res = await fetch(API_BASE_URL + `/api/generation/staged-questions/${stagedId}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                if (!res.ok) {
                    const errData = await res.json().catch(() => ({}));
                    throw new Error(errData.detail || 'Failed to approve');
                }
                return stagedId;
            })
        );

        results.forEach((r, idx) => {
            if (r.status === 'fulfilled') {
                successCount++;
                selectedReviewQuestionIds.delete(targetIds[idx]);
            } else {
                failCount++;
            }
        });

        showToast(`Approval complete: ${successCount} approved, ${failCount} failed.`, successCount > 0 ? 'success' : 'danger');
        await loadAllStagedQuestions('all');
    } catch (err) {
        console.error('Bulk approval error:', err);
        showToast('Error approving questions: ' + err.message, 'danger');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = origHtml;
        }
    }
}

function openDeleteConfirmModal() {
    const targetIds = Array.from(selectedReviewQuestionIds);
    if (targetIds.length === 0) {
        showToast('Please select at least one question to delete.', 'warning');
        return;
    }

    const targetQuestions = targetIds
        .map(id => currentExtractedQuestions.find(item => (item.staged_id || item.id) === id))
        .filter(Boolean);

    let unverifiedCount = 0;
    let failedCount = 0;
    let verifiedNotPromotedCount = 0;
    let promotedCount = 0;

    targetQuestions.forEach(q => {
        const vdata = q.verification_data || {};
        const isVerified = q.verified === true || q.verified === 'true';
        const isFailed = q.verified === false || q.verified === 'false';
        const isPromoted = vdata.promoted_to_production === true || vdata.promoted_to_production === 'true';

        if (isPromoted) promotedCount++;
        else if (isVerified) verifiedNotPromotedCount++;
        else if (isFailed) failedCount++;
        else unverifiedCount++;
    });

    const countEl = document.getElementById('delete-modal-count');
    if (countEl) countEl.textContent = targetIds.length;

    const breakdownEl = document.getElementById('delete-modal-breakdown');
    if (breakdownEl) {
        const items = [];
        if (unverifiedCount > 0) items.push(`<li>${unverifiedCount} unverified</li>`);
        if (failedCount > 0) items.push(`<li>${failedCount} failed</li>`);
        if (verifiedNotPromotedCount > 0) items.push(`<li>${verifiedNotPromotedCount} verified — NOT yet promoted</li>`);
        if (promotedCount > 0) items.push(`<li>${promotedCount} already promoted to production (safe to delete)</li>`);
        breakdownEl.innerHTML = items.join('');
    }

    const warningEl = document.getElementById('delete-modal-warning');
    if (warningEl) warningEl.style.display = verifiedNotPromotedCount > 0 ? 'block' : 'none';

    const confirmLabel = document.getElementById('confirm-delete-btn-label');
    if (confirmLabel) confirmLabel.textContent = `Delete ${targetIds.length}`;

    const modal = document.getElementById('delete-confirm-modal');
    if (modal) modal.style.display = 'flex';
}

function closeDeleteConfirmModal() {
    const modal = document.getElementById('delete-confirm-modal');
    if (modal) modal.style.display = 'none';
}

async function handleConfirmDeleteSelected() {
    const targetIds = Array.from(selectedReviewQuestionIds);
    if (targetIds.length === 0) {
        closeDeleteConfirmModal();
        return;
    }

    const btn = document.getElementById('confirm-delete-btn');
    const origHtml = btn ? btn.innerHTML : '';
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Deleting...';
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/staged-questions', {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question_ids: targetIds })
        });
        const data = await res.json();

        if (res.ok && data.status === 'success') {
            const deletedIds = new Set(data.deleted_ids || targetIds);

            currentExtractedQuestions = currentExtractedQuestions.filter(q => !deletedIds.has(q.staged_id || q.id));
            deletedIds.forEach(id => selectedReviewQuestionIds.delete(id));

            closeDeleteConfirmModal();
            renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
            showToast(`Deleted ${data.deleted_count || deletedIds.size} question(s).`, 'success');
        } else {
            showToast('Failed to delete questions: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Delete error:', err);
        showToast('Error deleting questions: ' + err.message, 'danger');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = origHtml;
        }
    }
}

function openResendModal() {
    const targetIds = Array.from(selectedReviewQuestionIds).filter(id => {
        const q = currentExtractedQuestions.find(item => (item.staged_id || item.id) === id);
        return q && (q.verified !== true && q.verified !== 'true');
    });

    if (targetIds.length === 0) {
        showToast('Please select at least one failed or unverified question to resend.', 'warning');
        return;
    }

    const countEl = document.getElementById('resend-modal-count');
    if (countEl) countEl.textContent = targetIds.length;
    const promptInput = document.getElementById('resend-fix-prompt');
    if (promptInput) promptInput.value = '';

    const modal = document.getElementById('resend-modal');
    if (modal) modal.style.display = 'flex';
}

function closeResendModal() {
    const modal = document.getElementById('resend-modal');
    if (modal) modal.style.display = 'none';
}

async function handleResendSelectedSubmit() {
    const targetIds = Array.from(selectedReviewQuestionIds).filter(id => {
        const q = currentExtractedQuestions.find(item => (item.staged_id || item.id) === id);
        return q && (q.verified !== true && q.verified !== 'true');
    });

    if (targetIds.length === 0) {
        showToast('Please select at least one question to resend.', 'warning');
        closeResendModal();
        return;
    }

    const fixPrompt = document.getElementById('resend-fix-prompt')?.value?.trim() || '';
    const btn = document.getElementById('confirm-resend-btn');
    const origHtml = btn ? btn.innerHTML : '';
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Resending...';
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/human-correct', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question_ids: targetIds,
                fix_prompt: fixPrompt || null
            })
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            const processed = data.processed || 0;
            const skipped = data.skipped?.length || 0;
            const failures = data.failures?.length || 0;

            showToast(`Resend summary: ${processed} resent, ${skipped} skipped (at review cap), ${failures} failed.`, processed > 0 ? 'success' : 'warning');
            
            // Remove processed IDs from selection
            targetIds.forEach(id => selectedReviewQuestionIds.delete(id));
            closeResendModal();
            await loadAllStagedQuestions('all');
        } else {
            showToast('Resend failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Human resend error:', err);
        showToast('Error resending questions: ' + err.message, 'danger');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = origHtml;
        }
    }
}

async function handlePromoteSelectedSubmit() {
    const verifiedIds = Array.from(selectedReviewQuestionIds).filter(id => {
        const q = currentExtractedQuestions.find(item => (item.staged_id || item.id) === id);
        return q && (q.verified === true || q.verified === 'true');
    });

    if (verifiedIds.length === 0) {
        showToast('Please select at least one verified question to promote.', 'warning');
        return;
    }

    const btn = document.getElementById('promote-selected-btn');
    const origHtml = btn ? btn.innerHTML : '';
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Promoting (${verifiedIds.length})...`;
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/promote-to-production', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question_ids: verifiedIds
            })
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            showPromotionResult(data);

            verifiedIds.forEach(id => selectedReviewQuestionIds.delete(id));
            await loadAllStagedQuestions('all');
            if (typeof loadDbQuestions === 'function') loadDbQuestions();
        } else {
            showToast('Promotion failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Promotion error:', err);
        showToast('Error promoting questions: ' + err.message, 'danger');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = origHtml;
        }
    }
}

// Reports what the server actually did: a 200 response can still carry per-question failures.
function showPromotionResult(data) {
    const count = data.promoted_count || 0;
    const failures = Array.isArray(data.failures) ? data.failures : [];
    if (!failures.length) {
        showToast(`Promoted ${count} verified question(s) to production.`, count ? 'success' : 'info');
        return;
    }
    const first = String(failures[0].error || '').replace(/\s+/g, ' ').slice(0, 160);
    showToast(`Promoted ${count}; ${failures.length} failed and stayed in staging. First error: ${first}`, count ? 'warning' : 'danger');
    console.warn('[Promotion] failures', failures);
}

// Independent solve without the key: the publication gate for MCQ / true-false answer keys.
async function handleBlindCheckSubmit() {
    const ids = Array.from(document.querySelectorAll('.q-select-checkbox:checked'))
        .map(cb => cb.getAttribute('data-id'))
        .filter(id => id && id.length > 5);
    if (ids.length === 0) {
        showToast('Please select at least one question to check.', 'warning');
        return;
    }
    const btn = document.getElementById('blind-check-btn');
    const origHtml = btn ? btn.innerHTML : '';
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Solving...';
    }
    try {
        const res = await fetch(API_BASE_URL + '/api/generation/blind-check', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question_ids: ids })
        });
        const data = await res.json();
        if (!res.ok) {
            showToast('Blind check failed: ' + (data.detail || 'Unknown error'), 'danger');
            return;
        }
        const held = (data.disagree || 0) + (data.abstained || 0);
        showToast(`Blind check (${data.model}): ${data.agree} agree with the key, ${held} held for review`
            + (data.failed_groups ? `, ${data.failed_groups} request(s) failed` : '') + '.', held || data.failed_groups ? 'warning' : 'success');
        await loadAllStagedQuestions('all');
    } catch (err) {
        console.error('Blind check error:', err);
        showToast('Error running blind check: ' + err.message, 'danger');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = origHtml;
        }
    }
}

async function handlePromoteAllVerifiedSubmit() {
    if (!confirm('Are you sure you want to promote ALL eligible verified questions to the production database?')) {
        return;
    }

    const btn = document.getElementById('promote-all-btn');
    const origHtml = btn ? btn.innerHTML : '';
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Promoting All...';
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/promote-to-production', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            showPromotionResult(data);
            selectedReviewQuestionIds.clear();
            await loadAllStagedQuestions('all');
            if (typeof loadDbQuestions === 'function') loadDbQuestions();
        } else {
            showToast('Promotion failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Promote all error:', err);
        showToast('Error promoting questions: ' + err.message, 'danger');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = origHtml;
        }
    }
}

async function handleBulkAutoFixSubmit() {
    const checkedBoxes = Array.from(document.querySelectorAll('.q-select-checkbox:checked'));
    const questionIds = checkedBoxes
        .map(cb => cb.getAttribute('data-id'))
        .filter(id => id && id.length > 5);

    if (questionIds.length === 0) {
        showToast('Please select at least one question to auto-fix.', 'warning');
        return;
    }

    const btn = document.getElementById('bulk-auto-fix-btn');
    const origHtml = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Auto-Fixing (${questionIds.length})...`;

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/auto-fix-bulk', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question_ids: questionIds
            })
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            showToast(`Successfully auto-fixed ${data.fixed_count} question(s)!`, 'success');

            // Update in-memory questions
            if (data.questions && data.questions.length > 0) {
                const fixedMap = new Map(data.questions.map(item => [item.id, item]));
                currentExtractedQuestions.forEach(q => {
                    const targetId = q.staged_id || q.id;
                    if (fixedMap.has(targetId)) {
                        const fixedItem = fixedMap.get(targetId);
                        const qdata = fixedItem.question_data || {};
                        q.question_text = qdata.question_text || q.question_text;
                        q.question_type = qdata.question_type || q.question_type;
                        q.options = qdata.options || q.options;
                        q.answer_key = qdata.answer_key || qdata.correct_answer || q.answer_key;
                        q.explanation = qdata.explanation || q.explanation;
                        q.verified = null;
                        q.verification_batch_id = null;
                        q.verification_data = fixedItem.verification_data || {
                            needs_human_review: false,
                            remarks: null
                        };
                    }
                });
            }

            renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
            updateSelectedReviewCounts();
        } else {
            showToast('Bulk auto-fix failed: ' + (data.detail || 'Unknown error'), 'danger');
        }
    } catch (err) {
        console.error('Bulk auto-fix error:', err);
        showToast('Error: ' + err.message, 'danger');
    } finally {
        btn.disabled = false;
        btn.innerHTML = origHtml;
    }
}

async function loadManualReviewQueue(populateReviewView = false) {
    try {
        const res = await fetch(API_BASE_URL + '/api/generation/manual-review');
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            const rawQuestions = data.questions || [];
            const formattedQueue = rawQuestions.map(formatStagedRow);

            const needsReviewBadge = document.getElementById('needs-review-badge');
            if (needsReviewBadge) {
                needsReviewBadge.textContent = formattedQueue.length;
                needsReviewBadge.style.display = formattedQueue.length > 0 ? 'inline-block' : 'none';
            }

            if (populateReviewView) {
                currentExtractedQuestions = formattedQueue;
                renderReviewQuestions(currentExtractedQuestions, 'Manual Review Queue (Supabase)');
            }

            return formattedQueue.length;
        }
    } catch (err) {
        console.error('Failed to load manual review queue:', err);
    }
    return 0;
}

async function handleBatchVerificationSubmit() {
    const btn = document.getElementById('submit-batch-verify-btn');
    const origHtml = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Submitting Batch...';

    // Verify only the selected unverified questions when there is a selection; otherwise all pending.
    const selectedUnverified = Array.from(selectedReviewQuestionIds).filter(id => {
        const q = currentExtractedQuestions.find(item => (item.staged_id || item.id) === id);
        return q && (q.verified === null || q.verified === undefined) && !q.verification_batch_id;
    });
    if (selectedReviewQuestionIds.size > 0 && selectedUnverified.length === 0) {
        showToast('None of the selected questions are pending verification.', 'info');
        btn.disabled = false;
        btn.innerHTML = origHtml;
        return;
    }

    try {
        const res = await fetch(API_BASE_URL + '/api/generation/submit-batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(selectedUnverified.length ? { question_ids: selectedUnverified } : {})
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
            const count = data.submitted_count || 0;
            const localFails = data.lint_failed_count || 0;
            const parts = [];
            if (count) parts.push(`${count} question(s) sent to ${data.model_name || 'the verifier'} in ${data.request_count || 1} grouped request(s)`
                + (data.mode === 'direct_v1' ? ' — results arrive in a minute or two, use Check batches' : ''));
            if (localFails) parts.push(`${localFails} failed free local checks (no tokens spent) — use Auto-fix`);
            if (data.repaired_count) parts.push(`${data.repaired_count} auto-repaired`);
            showToast(parts.join(' · ') || (data.message || 'Nothing pending verification.'), count || localFails ? 'success' : 'info');
            loadManualReviewQueue();
            if (localFails) await loadAllStagedQuestions('all');
        } else {
            showToast('Batch submission: ' + (data.detail || 'No unverified questions found'), 'info');
        }
    } catch (err) {
        console.error('Batch submission error:', err);
        showToast('Error: ' + err.message, 'danger');
    } finally {
        btn.disabled = false;
        btn.innerHTML = origHtml;
    }
}

async function handleRelinkSubtopicsSubmit() {
    const ids = Array.from(selectedReviewQuestionIds);
    if (!ids.length) {
        showToast('Select questions to link first.', 'info');
        return;
    }
    const btn = document.getElementById('relink-subtopics-btn');
    const origHtml = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Linking...';
    try {
        const res = await fetch(API_BASE_URL + '/api/generation/relink-subtopics', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question_ids: ids,
                chapter_id: document.getElementById('gen-chapter-sel')?.value || null
            })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Relink failed');
        showToast(data.message, data.linked_count ? 'success' : 'warning');
        await loadAllStagedQuestions('all');
    } catch (err) {
        showToast('Link subtopics error: ' + err.message, 'danger');
    } finally {
        btn.innerHTML = origHtml;
        updateSelectedReviewCounts();
    }
}

// ================================================
// HEADER BATCH POLLER
// ================================================
function initHeaderBatchPoller() {
    const pollBtn = document.getElementById('check-batch-status-btn');
    if (!pollBtn) return;

    pollBtn.addEventListener('click', async () => {
        pollBtn.classList.add('polling');
        pollBtn.disabled = true;
        const statusText = document.getElementById('batch-status-text');
        if (statusText) statusText.textContent = 'Checking verification jobs...';

        try {
            const res = await fetch(API_BASE_URL + '/api/generation/poll-batches');
            const data = await res.json();
            if (res.ok && data.status === 'success') {
                const batchesCount = data.processed_batches_count || 0;
                let totalUpdated = 0;
                let totalTokens = 0;
                (data.batches || []).forEach(b => {
                    totalUpdated += (b.passed || 0) + (b.failed || 0);
                    totalTokens += (b.total_tokens || 0);
                });

                if (batchesCount > 0) {
                    showToast(`Checked ${batchesCount} batch(es). Applied ${totalUpdated} verdict(s)` + (totalTokens ? ` using ${totalTokens.toLocaleString()} tokens.` : '.'), 'success');
                } else {
                    showToast('Batch status checked: All active verification batches up to date.', 'info');
                }

                await loadManualReviewQueue();
                if (typeof loadDbQuestions === 'function') loadDbQuestions();
                if (currentExtractedQuestions && currentExtractedQuestions.length > 0) {
                    renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
                }
            } else {
                showToast('Poll failed: ' + (data.detail || 'Unknown error'), 'danger');
            }
        } catch (err) {
            console.error('Batch polling error:', err);
            showToast('Error checking batch status: ' + err.message, 'danger');
        } finally {
            pollBtn.classList.remove('polling');
            pollBtn.disabled = false;
            if (statusText) statusText.textContent = 'Check Batch Status';
        }
    });
}

// ================================================
// QUICK APPROVAL HELPER
// ================================================
async function quickApproveQuestion(idx) {
    const q = currentExtractedQuestions[idx];
    if (!q) return;

    const stagedId = q.staged_id || q.id;
    if (!stagedId) {
        q.verified = true;
        if (!q.verification_data) q.verification_data = {};
        q.verification_data.needs_human_review = false;
        q.verification_data.remarks = 'Approved locally by human reviewer.';
        showToast(`Question ${q.question_number || (idx+1)} approved!`, 'success');
        renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
        return;
    }

    try {
        const payload = {
            approve: true,
            question_text: q.question_text,
            options: q.options,
            answer_key: q.answer_key,
            explanation: q.explanation,
            question_type: q.question_type,
            review_notes: 'Approved via Quick Action'
        };

        const res = await fetch(API_BASE_URL + `/api/generation/staged-questions/${stagedId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (res.ok && data.status === 'success') {
            q.verified = true;
            if (data.question?.verification_data) {
                q.verification_data = data.question.verification_data;
            } else {
                if (!q.verification_data) q.verification_data = {};
                q.verification_data.needs_human_review = false;
                q.verification_data.remarks = 'Manually approved.';
            }
            showToast(`Question ${q.question_number || (idx+1)} approved & verified in Supabase!`, 'success');
            loadManualReviewQueue();
            renderReviewQuestions(currentExtractedQuestions, document.getElementById('paper-review-title')?.textContent);
        } else {
            alert('Approval failed: ' + (data.detail || 'Unknown error'));
        }
    } catch (err) {
        console.error('Approval error:', err);
        alert('Error approving question: ' + err.message);
    }
}

// ================================================
// YOUTUBE INGESTION & LAYER 1 TOPIC LOCALIZATION
// ================================================
let currentYouTubeTranscript = null;
let currentLocalizedTopics = null;
let currentChapterTopics = [];

function initYouTubeIngestion() {
    // Stage 0 Elements
    const urlInput = document.getElementById('yt-url-input');
    const fetchBtn = document.getElementById('yt-fetch-btn');
    const clearBtn = document.getElementById('yt-clear-input-btn');
    const pasteBtn = document.getElementById('yt-paste-clipboard-btn');
    const sampleBtns = document.querySelectorAll('.yt-sample-btn');
    const loadingBanner = document.getElementById('yt-loading-banner');
    const loadingText = document.getElementById('yt-loading-text');
    const loadingSubtext = document.getElementById('yt-loading-subtext');
    const errorBanner = document.getElementById('yt-error-banner');
    const errorMessage = document.getElementById('yt-error-message');
    const resultsCard = document.getElementById('yt-results-card');
    const searchFilter = document.getElementById('yt-search-filter');
    const copyTextBtn = document.getElementById('yt-copy-text-btn');
    const exportJsonBtn = document.getElementById('yt-export-json-btn');

    // Taxonomy Elements
    const boardSel = document.getElementById('yt-board-sel');
    const classSel = document.getElementById('yt-class-sel');
    const subjectSel = document.getElementById('yt-subject-sel');
    const chapterSel = document.getElementById('yt-chapter-sel');
    const topicsBadge = document.getElementById('yt-topics-loaded-badge');
    const taxonomyHint = document.getElementById('yt-taxonomy-status-hint');

    // Layer 1 Controls
    const localizationPanel = document.getElementById('yt-localization-panel');
    const chunkSizeSel = document.getElementById('yt-chunk-size-sel');
    const highThresholdSlider = document.getElementById('yt-high-threshold');
    const highValDisplay = document.getElementById('yt-high-val');
    const lowThresholdSlider = document.getElementById('yt-low-threshold');
    const lowValDisplay = document.getElementById('yt-low-val');
    const boundaryModelSel = document.getElementById('yt-boundary-model');
    const localizeBtn = document.getElementById('yt-localize-btn');
    const localizeIcon = document.getElementById('yt-localize-icon');
    const localizeText = document.getElementById('yt-localize-text');

    // Layer 1 Results Elements
    const localizedResultsCard = document.getElementById('yt-localized-results-card');
    const statDetectedTopics = document.getElementById('yt-stat-detected-topics');
    const statTotalTopics = document.getElementById('yt-stat-total-topics');
    const noncontiguousBadge = document.getElementById('yt-noncontiguous-badge');
    const statNoncontiguous = document.getElementById('yt-stat-noncontiguous');
    const unmatchedBadge = document.getElementById('yt-unmatched-badge');
    const statUnmatched = document.getElementById('yt-stat-unmatched');
    const unmatchedContainer = document.getElementById('yt-unmatched-stretches-container');
    const unmatchedList = document.getElementById('yt-unmatched-stretches-list');
    const localizedTopicsList = document.getElementById('yt-localized-topics-list');
    const copyTopicsBtn = document.getElementById('yt-copy-topics-btn');
    const exportTopicsJsonBtn = document.getElementById('yt-export-topics-json-btn');

    // 1. Initialize Taxonomy Dropdowns (shared by the auto and agent pipelines, so before the guard below)
    initTaxonomyPickers();

    // The old transcript-localisation controls were replaced by the auto-ingest panel (video-auto.js).
    if (!urlInput || !fetchBtn) return;

    // 2. Initialize Slider Event Listeners
    if (highThresholdSlider && highValDisplay) {
        highThresholdSlider.addEventListener('input', (e) => {
            highValDisplay.textContent = parseFloat(e.target.value).toFixed(2);
        });
    }

    if (lowThresholdSlider && lowValDisplay) {
        lowThresholdSlider.addEventListener('input', (e) => {
            lowValDisplay.textContent = parseFloat(e.target.value).toFixed(2);
        });
    }

    // Toggle clear button on input
    urlInput.addEventListener('input', () => {
        if (clearBtn) clearBtn.style.display = urlInput.value ? 'block' : 'none';
    });

    clearBtn?.addEventListener('click', () => {
        urlInput.value = '';
        clearBtn.style.display = 'none';
        urlInput.focus();
    });

    // Enter key triggers fetch
    urlInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            handleFetchTranscript();
        }
    });

    // Paste from clipboard
    pasteBtn?.addEventListener('click', async () => {
        try {
            const text = await navigator.clipboard.readText();
            if (text) {
                urlInput.value = text.trim();
                if (clearBtn) clearBtn.style.display = 'block';
                handleFetchTranscript();
            }
        } catch (err) {
            console.warn('Could not read clipboard:', err);
        }
    });

    // Quick samples
    sampleBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const url = btn.getAttribute('data-url');
            if (url) {
                urlInput.value = url;
                if (clearBtn) clearBtn.style.display = 'block';
                handleFetchTranscript();
            }
        });
    });

    // Search / filter within transcript
    searchFilter?.addEventListener('input', () => {
        filterTranscriptRows(searchFilter.value);
    });

    // Copy Stage 0 full text
    copyTextBtn?.addEventListener('click', () => {
        if (!currentYouTubeTranscript || !currentYouTubeTranscript.snippets) return;
        const fullText = currentYouTubeTranscript.snippets
            .map(s => `[${s.formatted_start}]  ${s.text}`)
            .join('\n');
        navigator.clipboard.writeText(fullText).then(() => {
            const originalHtml = copyTextBtn.innerHTML;
            copyTextBtn.innerHTML = '<i class="fa-solid fa-check" style="color: #10B981;"></i> Copied!';
            setTimeout(() => { copyTextBtn.innerHTML = originalHtml; }, 2000);
        }).catch(err => {
            console.error('Clipboard write failed:', err);
        });
    });

    // Export Stage 0 raw JSON
    exportJsonBtn?.addEventListener('click', () => {
        if (!currentYouTubeTranscript) return;
        const blob = new Blob([JSON.stringify(currentYouTubeTranscript, null, 2)], { type: 'application/json' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = `transcript_${currentYouTubeTranscript.video_id || 'youtube'}.json`;
        a.click();
        URL.revokeObjectURL(a.href);
    });

    // Fetch button click
    fetchBtn.addEventListener('click', handleFetchTranscript);

    // Layer 1 Localize Topics button click
    localizeBtn?.addEventListener('click', handleLocalizeTopics);

    // Layer 2 Localize Subtopics button click
    const localizeSubtopicsBtn = document.getElementById('yt-localize-subtopics-btn');
    localizeSubtopicsBtn?.addEventListener('click', handleLocalizeSubtopics);

    // Copy Layer 1 Summary
    copyTopicsBtn?.addEventListener('click', () => {
        if (!currentLocalizedTopics) return;
        let summary = `YouTube Video ID: ${currentLocalizedTopics.video_id}\n`;
        summary += `Chapter ID: ${currentLocalizedTopics.chapter_id}\n`;
        summary += `Topics Localized: ${currentLocalizedTopics.detected_topics_count} / ${currentLocalizedTopics.total_known_topics}\n`;
        summary += `Non-Contiguous Topics: ${currentLocalizedTopics.non_contiguous_count}\n`;
        summary += `Unmatched Stretches (>=2m): ${currentLocalizedTopics.unmatched_stretches_count}\n\n`;
        summary += `========================================================\n`;
        summary += `LOCALIZED SYLLABUS TOPICS:\n`;
        summary += `========================================================\n`;

        currentLocalizedTopics.topics.forEach((top, i) => {
            summary += `\n${i + 1}. [${top.topic_name}] ${top.is_non_contiguous ? '(NON-CONTIGUOUS - ' + top.occurrences_count + ' windows)' : ''}\n`;
            if (top.description) summary += `   Desc: ${top.description}\n`;
            top.windows.forEach(w => {
                summary += `   • Window #${w.window_index}: ${w.formatted_start} - ${w.formatted_end} (${w.duration_formatted}) | Match: ${(w.max_similarity * 100).toFixed(1)}%\n`;
            });
        });

        if (currentLocalizedTopics.unmatched_stretches && currentLocalizedTopics.unmatched_stretches.length > 0) {
            summary += `\n========================================================\n`;
            summary += `UNMATCHED STRETCHES (Possible topics not in taxonomy):\n`;
            summary += `========================================================\n`;
            currentLocalizedTopics.unmatched_stretches.forEach((u, i) => {
                summary += `${i + 1}. ${u.formatted_start} - ${u.formatted_end} (${u.duration_formatted}) - ${u.reason}\n`;
                if (u.sample_text) summary += `   Sample: "${u.sample_text}"\n`;
            });
        }

        navigator.clipboard.writeText(summary).then(() => {
            const orig = copyTopicsBtn.innerHTML;
            copyTopicsBtn.innerHTML = '<i class="fa-solid fa-check" style="color: #10B981;"></i> Summary Copied!';
            setTimeout(() => { copyTopicsBtn.innerHTML = orig; }, 2000);
        });
    });

    // Export Layer 1 JSON
    exportTopicsJsonBtn?.addEventListener('click', () => {
        if (!currentLocalizedTopics) return;
        const blob = new Blob([JSON.stringify(currentLocalizedTopics, null, 2)], { type: 'application/json' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = `localized_topics_${currentLocalizedTopics.video_id || 'video'}.json`;
        a.click();
        URL.revokeObjectURL(a.href);
    });

    // Promote SQLite Cache to Supabase pgvector
    const promoteSupabaseBtn = document.getElementById('yt-promote-supabase-btn');
    promoteSupabaseBtn?.addEventListener('click', async () => {
        const origHtml = promoteSupabaseBtn.innerHTML;
        try {
            promoteSupabaseBtn.disabled = true;
            promoteSupabaseBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Promoting...';

            const res = await fetch(API_BASE_URL + '/api/youtube/promote-cache-to-supabase', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || 'Promotion failed');
            }

            if (data.status === 'success') {
                showToast(`Successfully promoted ${data.transcripts_promoted} transcripts and ${data.embeddings_promoted} chunk embeddings to Supabase!`, 'success');
            } else if (data.status === 'partial_success') {
                showToast(`Partial promotion: ${data.transcripts_promoted} transcripts, ${data.embeddings_promoted} embeddings. Check server logs.`, 'warning');
            } else {
                showToast(`Supabase promotion notice: ${data.message || 'No records promoted.'}`, 'info');
            }
        } catch (err) {
            console.error('Supabase promotion error:', err);
            showToast(`Failed to promote cache to Supabase: ${err.message}`, 'error');
        } finally {
            promoteSupabaseBtn.disabled = false;
            promoteSupabaseBtn.innerHTML = origHtml;
        }
    });

    // ================================================
    // TAXONOMY PICKER FUNCTIONS
    // ================================================
    async function initTaxonomyPickers() {
        if (boardSel) {
            await fetchSupabaseData('/api/supabase/boards', 'yt-board-sel', 'Select Board / Branch');
            boardSel.addEventListener('change', onBoardOrClassChange);
        }
        if (classSel) {
            await fetchSupabaseData('/api/supabase/classes', 'yt-class-sel', 'Select Class');
            classSel.addEventListener('change', onBoardOrClassChange);
        }
        if (subjectSel) {
            subjectSel.addEventListener('change', onSubjectChange);
        }
        if (chapterSel) {
            chapterSel.addEventListener('change', onChapterChange);
        }
    }

    async function onBoardOrClassChange() {
        const b = boardSel?.value;
        const c = classSel?.value;
        if (!b || !c) {
            if (subjectSel) {
                subjectSel.innerHTML = '<option value="">Select Board & Class first</option>';
                subjectSel.disabled = true;
            }
            if (chapterSel) {
                chapterSel.innerHTML = '<option value="">Select Subject first</option>';
                chapterSel.disabled = true;
            }
            resetTopicBadge();
            return;
        }
        await fetchSupabaseData(`/api/supabase/subjects?board_id=${b}&class_id=${c}`, 'yt-subject-sel', 'Select Subject');
        if (chapterSel) {
            chapterSel.innerHTML = '<option value="">Select Subject first</option>';
            chapterSel.disabled = true;
        }
        resetTopicBadge();
    }

    async function onSubjectChange() {
        const s = subjectSel?.value;
        if (!s) {
            if (chapterSel) {
                chapterSel.innerHTML = '<option value="">Select Subject first</option>';
                chapterSel.disabled = true;
            }
            resetTopicBadge();
            return;
        }
        await fetchSupabaseData(`/api/supabase/chapters?subject_id=${s}`, 'yt-chapter-sel', 'Select Chapter');
        resetTopicBadge();
    }

    async function onChapterChange() {
        const chId = chapterSel?.value;
        if (!chId) {
            resetTopicBadge();
            return;
        }
        if (topicsBadge) {
            topicsBadge.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Loading topics...';
            topicsBadge.style.color = '#818CF8';
        }
        try {
            const res = await fetch(`${API_BASE_URL}/api/supabase/topics?chapter_id=${chId}`);
            const json = await res.json();
            if (json.status === 'success' && Array.isArray(json.data)) {
                currentChapterTopics = json.data;
                const count = json.data.length;
                if (topicsBadge) {
                    topicsBadge.innerHTML = `<i class="fa-solid fa-circle-check" style="color: #10B981;"></i> ${count} syllabus topic${count === 1 ? '' : 's'} loaded`;
                    topicsBadge.style.color = '#10B981';
                    topicsBadge.style.borderColor = 'rgba(16, 185, 129, 0.3)';
                    topicsBadge.style.background = 'rgba(16, 185, 129, 0.15)';
                }
                if (taxonomyHint) {
                    taxonomyHint.innerHTML = `<strong style="color: #10B981;">Chapter ready</strong> (${count} known topics). Ready to localize.`;
                }
                updateLocalizeBtnState();
            } else {
                throw new Error('Could not fetch topics');
            }
        } catch (err) {
            console.error('Error fetching chapter topics:', err);
            if (topicsBadge) {
                topicsBadge.textContent = 'Failed to load chapter topics';
                topicsBadge.style.color = '#EF4444';
            }
            if (taxonomyHint) {
                taxonomyHint.textContent = 'Error loading syllabus topics for this chapter.';
            }
            updateLocalizeBtnState();
        }
    }

    function resetTopicBadge() {
        currentChapterTopics = [];
        if (topicsBadge) {
            topicsBadge.textContent = 'Select Chapter to load syllabus topics';
            topicsBadge.style.color = 'var(--text-muted)';
            topicsBadge.style.borderColor = 'var(--border-color)';
            topicsBadge.style.background = 'rgba(148, 163, 184, 0.1)';
        }
        if (taxonomyHint) {
            taxonomyHint.textContent = 'Please select a chapter above to enable topic localization.';
        }
        updateLocalizeBtnState();
    }

    function updateLocalizeBtnState() {
        const hasTranscript = !!(currentYouTubeTranscript && currentYouTubeTranscript.snippets && currentYouTubeTranscript.snippets.length > 0);
        const hasChapter = !!(chapterSel && chapterSel.value && currentChapterTopics.length > 0);
        if (localizeBtn) {
            localizeBtn.disabled = !(hasTranscript && hasChapter);
        }
    }

    // ================================================
    // STAGE 0: FETCH TRANSCRIPT
    // ================================================
    async function handleFetchTranscript() {
        const query = urlInput.value.trim();
        if (!query) {
            urlInput.focus();
            return;
        }

        // Reset UI states
        if (loadingBanner) {
            loadingText.textContent = 'Fetching timestamped captions from YouTube...';
            loadingSubtext.textContent = 'This usually takes 1–3 seconds';
            loadingBanner.style.display = 'block';
        }
        if (errorBanner) errorBanner.style.display = 'none';
        if (resultsCard) resultsCard.style.display = 'none';
        if (localizedResultsCard) localizedResultsCard.style.display = 'none';

        fetchBtn.disabled = true;
        const fetchIcon = document.getElementById('yt-fetch-icon');
        const fetchText = document.getElementById('yt-fetch-text');
        if (fetchIcon) fetchIcon.className = 'fa-solid fa-spinner fa-spin';
        if (fetchText) fetchText.textContent = 'Fetching...';

        try {
            const response = await fetch(API_BASE_URL + '/api/youtube/transcript', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url_or_id: query })
            });

            const data = await response.json();

            if (!response.ok) {
                const errDetail = data.detail || 'Failed to fetch transcript from YouTube.';
                throw new Error(errDetail);
            }

            currentYouTubeTranscript = data;
            renderTranscriptResults(data);

            // Show Layer 1 localization panel
            if (localizationPanel) localizationPanel.style.display = 'block';
            updateLocalizeBtnState();

        } catch (err) {
            console.error('YouTube transcript error:', err);
            if (errorMessage) errorMessage.textContent = err.message || 'An unexpected error occurred.';
            if (errorBanner) errorBanner.style.display = 'block';
        } finally {
            if (loadingBanner) loadingBanner.style.display = 'none';
            fetchBtn.disabled = false;
            if (fetchIcon) fetchIcon.className = 'fa-solid fa-cloud-arrow-down';
            if (fetchText) fetchText.textContent = 'Fetch Transcript';
        }
    }

    function renderTranscriptResults(data) {
        const segEl = document.getElementById('yt-stat-segments');
        const durEl = document.getElementById('yt-stat-duration');
        const vidEl = document.getElementById('yt-stat-video-id');
        const videoLink = document.getElementById('yt-video-link');

        if (segEl) segEl.textContent = data.total_segments.toLocaleString();
        if (durEl) durEl.textContent = data.total_duration_formatted;
        if (vidEl) vidEl.textContent = data.video_id;
        if (videoLink) videoLink.href = data.video_url;

        // Reset search filter
        if (searchFilter) searchFilter.value = '';
        const filterCountEl = document.getElementById('yt-filter-count');
        if (filterCountEl) filterCountEl.textContent = `Showing all ${data.total_segments} segments`;

        const listContainer = document.getElementById('yt-transcript-list');
        if (!listContainer) return;
        listContainer.innerHTML = '';

        if (!data.snippets || data.snippets.length === 0) {
            listContainer.innerHTML = '<div class="transcript-empty-state">No transcript lines found.</div>';
        } else {
            const fragment = document.createDocumentFragment();
            data.snippets.forEach((snippet, idx) => {
                const row = document.createElement('div');
                row.className = 'transcript-row';
                row.id = `yt-snippet-${idx}`;
                row.setAttribute('data-idx', idx);
                row.setAttribute('data-start', snippet.start);
                row.setAttribute('data-text', (snippet.text || '').toLowerCase());
                
                const tsSpan = document.createElement('span');
                tsSpan.className = 'transcript-ts';
                tsSpan.textContent = `[${snippet.formatted_start}]`;
                tsSpan.title = `Start: ${snippet.start}s, Duration: ${snippet.duration}s`;

                const textSpan = document.createElement('span');
                textSpan.className = 'transcript-text';
                textSpan.textContent = snippet.text;

                row.appendChild(tsSpan);
                row.appendChild(textSpan);
                fragment.appendChild(row);
            });
            listContainer.appendChild(fragment);
        }

        if (resultsCard) resultsCard.style.display = 'block';
    }

    function filterTranscriptRows(searchTerm) {
        const term = searchTerm.trim().toLowerCase();
        const rows = document.querySelectorAll('#yt-transcript-list .transcript-row');
        let visibleCount = 0;

        rows.forEach(row => {
            const text = row.getAttribute('data-text') || '';
            const textSpan = row.querySelector('.transcript-text');
            const idx = parseInt(row.getAttribute('data-idx'));
            const originalText = (currentYouTubeTranscript && currentYouTubeTranscript.snippets[idx]) ? currentYouTubeTranscript.snippets[idx].text : '';

            if (!term || text.includes(term)) {
                row.style.display = 'flex';
                visibleCount++;
                if (term) {
                    const regex = new RegExp(`(${escapeRegExp(term)})`, 'gi');
                    textSpan.innerHTML = escapeHtml(originalText).replace(regex, '<mark class="transcript-highlight">$1</mark>');
                } else {
                    textSpan.textContent = originalText;
                }
            } else {
                row.style.display = 'none';
            }
        });

        const filterCount = document.getElementById('yt-filter-count');
        if (filterCount) {
            if (term) {
                filterCount.textContent = `Showing ${visibleCount} of ${rows.length} segments`;
            } else {
                filterCount.textContent = `Showing all ${rows.length} segments`;
            }
        }
    }

    // ================================================
    // LAYER 1: LOCALIZATION & HYSTERESIS
    // ================================================
    async function handleLocalizeTopics() {
        if (!currentYouTubeTranscript || !currentYouTubeTranscript.snippets) {
            alert('Please fetch a valid transcript first.');
            return;
        }
        const chapterId = chapterSel?.value;
        if (!chapterId) {
            alert('Please select a target chapter with syllabus topics.');
            return;
        }

        const chunkDuration = parseInt(chunkSizeSel?.value || '360', 10);
        const highThresh = parseFloat(highThresholdSlider?.value || '0.55');
        const lowThresh = parseFloat(lowThresholdSlider?.value || '0.45');
        const boundaryModel = boundaryModelSel?.value || 'muse-spark-1.3-contributor';

        // Set Loading UI
        if (loadingBanner) {
            loadingText.textContent = 'Running Layer 1 Topic Localization (text-embedding-3-small)...';
            loadingSubtext.textContent = 'Embedding chunks, computing similarity matrix, running hysteresis & recursive boundary refinement...';
            loadingBanner.style.display = 'block';
        }
        if (errorBanner) errorBanner.style.display = 'none';
        if (localizedResultsCard) localizedResultsCard.style.display = 'none';

        if (localizeBtn) {
            localizeBtn.disabled = true;
            if (localizeIcon) localizeIcon.className = 'fa-solid fa-spinner fa-spin';
            if (localizeText) localizeText.textContent = 'Localizing Topics...';
        }

        try {
            const payload = {
                video_id: currentYouTubeTranscript.video_id,
                chapter_id: chapterId,
                transcript_snippets: currentYouTubeTranscript.snippets,
                chunk_duration_sec: chunkDuration,
                high_threshold: highThresh,
                low_threshold: lowThresh,
                boundary_model_name: boundaryModel
            };

            const response = await fetch(API_BASE_URL + '/api/youtube/localize-topics', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                const errDetail = data.detail || 'Failed to localize topics.';
                throw new Error(errDetail);
            }

            currentLocalizedTopics = data;
            renderLocalizedResults(data);
            window.dispatchEvent(new CustomEvent('yt-localization-complete'));

        } catch (err) {
            console.error('Topic localization error:', err);
            if (errorMessage) errorMessage.textContent = err.message || 'An unexpected error occurred during topic localization.';
            if (errorBanner) errorBanner.style.display = 'block';
        } finally {
            if (loadingBanner) loadingBanner.style.display = 'none';
            if (localizeBtn) {
                localizeBtn.disabled = false;
                if (localizeIcon) localizeIcon.className = 'fa-solid fa-play';
                if (localizeText) localizeText.textContent = 'Localize Topics (Layer 1)';
            }
        }
    }

    async function handleLocalizeSubtopics() {
        if (!currentLocalizedTopics || !currentLocalizedTopics.topics || currentLocalizedTopics.topics.length === 0) {
            alert('Please run Layer 1 topic localization first.');
            return;
        }
        const localizeSubtopicsBtn = document.getElementById('yt-localize-subtopics-btn');
        const icon = document.getElementById('yt-localize-subtopics-icon');
        const text = document.getElementById('yt-localize-subtopics-text');

        if (loadingBanner) {
            loadingText.textContent = 'Running Layer 2 Subtopic Localization...';
            loadingSubtext.textContent = 'Scoping into each detected topic window and localizing subtopics...';
            loadingBanner.style.display = 'block';
        }
        if (errorBanner) errorBanner.style.display = 'none';
        if (localizeSubtopicsBtn) {
            localizeSubtopicsBtn.disabled = true;
            if (icon) icon.className = 'fa-solid fa-spinner fa-spin';
            if (text) text.textContent = 'Localizing Subtopics...';
        }

        try {
            const payload = {
                video_id: currentLocalizedTopics.video_id,
                chapter_id: currentLocalizedTopics.chapter_id,
                transcript_snippets: currentYouTubeTranscript.snippets,
                topics_layer1_result: currentLocalizedTopics.topics,
                boundary_model_name: boundaryModelSel?.value || 'muse-spark-1.3-contributor'
            };

            const response = await fetch(API_BASE_URL + '/api/youtube/localize-subtopics', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const data = await response.json();
            if (!response.ok) throw new Error(data.detail || 'Failed to localize subtopics.');

            const detected = data.total_subtopics_detected || 0;
            const unmatched = data.total_unmatched_subtopic_stretches || 0;
            showToast(`Layer 2 complete: ${detected} subtopics localized, ${unmatched} unmatched stretch(es) proposed. Check the Review Queue below.`, 'success');
            window.dispatchEvent(new CustomEvent('yt-localization-complete'));

        } catch (err) {
            console.error('Subtopic localization error:', err);
            if (errorMessage) errorMessage.textContent = err.message || 'An unexpected error occurred during subtopic localization.';
            if (errorBanner) errorBanner.style.display = 'block';
        } finally {
            if (loadingBanner) loadingBanner.style.display = 'none';
            if (localizeSubtopicsBtn) {
                localizeSubtopicsBtn.disabled = false;
                if (icon) icon.className = 'fa-solid fa-magnifying-glass-chart';
                if (text) text.textContent = 'Localize Subtopics (Layer 2)';
            }
        }
    }

    function renderLocalizedResults(data) {
        if (!localizedResultsCard) return;

        // 1. Stats
        if (statDetectedTopics) statDetectedTopics.textContent = data.detected_topics_count;
        if (statTotalTopics) statTotalTopics.textContent = data.total_known_topics;

        // Non-contiguous badge
        if (noncontiguousBadge && statNoncontiguous) {
            if (data.non_contiguous_count > 0) {
                statNoncontiguous.textContent = data.non_contiguous_count;
                noncontiguousBadge.style.display = 'inline-flex';
            } else {
                noncontiguousBadge.style.display = 'none';
            }
        }

        // Unmatched badge
        if (unmatchedBadge && statUnmatched) {
            if (data.unmatched_stretches_count > 0) {
                statUnmatched.textContent = data.unmatched_stretches_count;
                unmatchedBadge.style.display = 'inline-flex';
            } else {
                unmatchedBadge.style.display = 'none';
            }
        }

        // 2. Unmatched stretches alert container
        if (unmatchedContainer && unmatchedList) {
            if (data.unmatched_stretches && data.unmatched_stretches.length > 0) {
                unmatchedList.innerHTML = '';
                data.unmatched_stretches.forEach((stretch) => {
                    const uCard = document.createElement('div');
                    uCard.className = 'unmatched-stretch-card';
                    uCard.innerHTML = `
                        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 4px;">
                            <div style="display: flex; align-items: center; gap: 8px;">
                                <span class="unmatched-ts-pill" onclick="window.jumpToTranscriptTimestamp(${stretch.start_seconds})" title="Click to jump to transcript" style="cursor: pointer;">
                                    <i class="fa-regular fa-clock"></i> [${stretch.formatted_start} &rarr; ${stretch.formatted_end}]
                                </span>
                                <span class="pill" style="background: rgba(239, 68, 68, 0.2); color: #FCA5A5; font-size: 11px; font-weight: 600;">
                                    ${stretch.duration_formatted} duration
                                </span>
                            </div>
                            <span style="font-size: 11px; color: #F87171; font-weight: 500;">
                                <i class="fa-solid fa-triangle-exclamation"></i> ${escapeHtml(stretch.reason)}
                            </span>
                        </div>
                        ${stretch.sample_text ? `
                            <div style="font-size: 12px; color: var(--text-muted); font-style: italic; border-left: 2px solid rgba(239, 68, 68, 0.4); padding-left: 10px; margin-top: 4px;">
                                "${escapeHtml(stretch.sample_text)}"
                            </div>
                        ` : ''}
                    `;
                    unmatchedList.appendChild(uCard);
                });
                unmatchedContainer.style.display = 'block';
            } else {
                unmatchedContainer.style.display = 'none';
            }
        }

        // 3. Localized topics list
        if (localizedTopicsList) {
            localizedTopicsList.innerHTML = '';

            if (!data.topics || data.topics.length === 0) {
                localizedTopicsList.innerHTML = `
                    <div style="text-align: center; padding: 30px; color: var(--text-muted);">
                        <i class="fa-solid fa-circle-question" style="font-size: 28px; margin-bottom: 8px; color: #94A3B8;"></i>
                        <p style="margin: 0; font-size: 14px;">No topics reached the similarity threshold (${(parseFloat(highThresholdSlider?.value || 0.55) * 100).toFixed(0)}%).</p>
                        <p style="font-size: 12px; margin-top: 4px;">Try lowering the High/Low thresholds or verifying that the video matches the selected chapter.</p>
                    </div>
                `;
            } else {
                data.topics.forEach((topic, tIdx) => {
                    const card = document.createElement('div');
                    card.className = `localized-topic-card ${topic.is_non_contiguous ? 'is-non-contiguous' : ''}`;

                    // Header
                    let headerHtml = `
                        <div class="topic-card-header">
                            <div style="flex: 1;">
                                <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 4px;">
                                    <span class="topic-index-badge">#${tIdx + 1}</span>
                                    <h4 style="margin: 0; font-size: 15px; font-weight: 600; color: var(--text-main);">${escapeHtml(topic.topic_name)}</h4>
                                    ${topic.is_non_contiguous ? `
                                        <span class="pill non-contiguous-pill" title="This topic occurs across multiple non-adjacent segments of the lecture">
                                            <i class="fa-solid fa-repeat"></i> Non-Contiguous (${topic.occurrences_count} occurrences)
                                        </span>
                                    ` : `
                                        <span class="pill" style="background: rgba(148, 163, 184, 0.12); color: var(--text-muted); font-size: 11px;">
                                            1 occurrence
                                        </span>
                                    `}
                                </div>
                                ${topic.description ? `<p style="margin: 0; font-size: 12px; color: var(--text-muted); line-height: 1.4;">${escapeHtml(topic.description)}</p>` : ''}
                            </div>
                        </div>
                    `;

                    // Windows List
                    let windowsHtml = `<div class="topic-windows-container">`;
                    topic.windows.forEach((win) => {
                        const scorePercent = (win.max_similarity * 100).toFixed(1);
                        windowsHtml += `
                            <div class="topic-window-row">
                                <div class="topic-window-time" onclick="window.jumpToTranscriptTimestamp(${win.start_seconds})" title="Click to jump to transcript at ${win.formatted_start}">
                                    <i class="fa-regular fa-clock" style="color: var(--secondary);"></i>
                                    <span class="topic-window-ts">[${win.formatted_start} &rarr; ${win.formatted_end}]</span>
                                    <span class="topic-window-dur">(${win.duration_formatted})</span>
                                </div>

                                <div class="topic-window-meta">
                                    <span class="score-badge ${win.is_seed_confident ? 'score-seed' : 'score-extended'}" title="Similarity: ${scorePercent}%">
                                        <i class="fa-solid fa-bolt"></i> ${scorePercent}% Match
                                        <span style="opacity: 0.75; font-size: 10px;">${win.is_seed_confident ? '(Core)' : '(Extended)'}</span>
                                    </span>
                                    <button class="btn btn-outline btn-xs jump-btn" onclick="window.jumpToTranscriptTimestamp(${win.start_seconds})" title="Jump to this part in transcript">
                                        <i class="fa-solid fa-arrow-down"></i> Jump
                                    </button>
                                </div>
                            </div>
                        `;
                    });
                    windowsHtml += `</div>`;

                    card.innerHTML = headerHtml + windowsHtml;
                    localizedTopicsList.appendChild(card);
                });
            }
        }

        localizedResultsCard.style.display = 'block';
        localizedResultsCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function escapeRegExp(string) {
        return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    }

    // ================================================
    // AGENT INGESTION PIPELINE (NEW FLOW)
    // ================================================
    const modeClassicBtn = document.getElementById('yt-mode-classic-btn');
    const modeAgentBtn = document.getElementById('yt-mode-agent-btn');
    const classicPanel = document.getElementById('yt-classic-panel');
    const agentPanel = document.getElementById('yti-panel');

    // Step 1 Prompt Elements
    const ytiPromptBox = document.getElementById('yti-prompt-box');
    const ytiCopyPromptBtn = document.getElementById('yti-copy-prompt-btn');

    // Step 2 Metadata Elements
    const ytiUrlInput = document.getElementById('yti-url-input');
    const ytiFetchMetaBtn = document.getElementById('yti-fetch-meta-btn');
    const ytiMetaCard = document.getElementById('yti-meta-card');
    const ytiMetaTitle = document.getElementById('yti-meta-title');
    const ytiMetaAuthor = document.getElementById('yti-meta-author');
    const ytiMetaDuration = document.getElementById('yti-meta-duration');
    const ytiMetaTeacher = document.getElementById('yti-meta-teacher');
    const ytiCreatorConfirmBox = document.getElementById('yti-creator-confirm-box');
    const ytiCreatorConfirmText = document.getElementById('yti-creator-confirm-text');
    const ytiConfirmCreatorBtn = document.getElementById('yti-confirm-creator-btn');
    const ytiDismissCreatorBtn = document.getElementById('yti-dismiss-creator-btn');

    // Step 3 Normalization Elements
    const ytiStep3Card = document.getElementById('yti-step3-card');
    const ytiRawOutput = document.getElementById('yti-raw-output');
    const ytiNormalizeBtn = document.getElementById('yti-normalize-btn');

    // Existing-Data Check Elements (runs right after Step 2 metadata fetch)
    const ytiStepsSkippedBanner = document.getElementById('yti-steps-skipped-banner');
    const ytiStepsSkippedText = document.getElementById('yti-steps-skipped-text');
    const videoExistsModal = document.getElementById('video-exists-modal');
    const videoExistsSummary = document.getElementById('video-exists-summary');
    const videoExistsMergedNote = document.getElementById('video-exists-merged-note');
    const videoExistsQuestion = document.getElementById('video-exists-question');
    const closeVideoExistsModalBtn = document.getElementById('close-video-exists-modal-btn');
    const rerunFromScratchBtn = document.getElementById('rerun-from-scratch-btn');
    const useExistingDataBtn = document.getElementById('use-existing-data-btn');
    const goToPendingReviewBtn = document.getElementById('go-to-pending-review-btn');

    // Step 4 & 5 Validation Elements
    const ytiValidationCard = document.getElementById('yti-validation-card');
    const ytiValidationBadge = document.getElementById('yti-validation-status-badge');
    const ytiValidBanner = document.getElementById('yti-valid-banner');
    const ytiInvalidBanner = document.getElementById('yti-invalid-banner');
    const ytiGapsList = document.getElementById('yti-gaps-list');
    const ytiGapFillInput = document.getElementById('yti-gap-fill-input');
    const ytiMergeGapsBtn = document.getElementById('yti-merge-gaps-btn');
    const ytiNormalizedJsonPre = document.getElementById('yti-normalized-json-pre');
    const ytiNormalizedTopicsCount = document.getElementById('yti-normalized-topics-count');

    // Step 6 & 7 Staging Elements
    const ytiStagingCard = document.getElementById('yti-staging-card');
    const ytiStageBtn = document.getElementById('yti-stage-btn');
    const ytiStagingResults = document.getElementById('yti-staging-results');

    // Agent Ingest State
    let currentAgentPromptText = '';
    let currentIngestMetadata = null;
    let currentIngestCreatorId = null;
    let currentNormalizedBreakdown = null;

    // Mode switching
    modeClassicBtn?.addEventListener('click', () => {
        modeClassicBtn.classList.add('active');
        modeAgentBtn.classList.remove('active');
        if (classicPanel) classicPanel.style.display = 'flex';
        if (agentPanel) agentPanel.style.display = 'none';
    });

    modeAgentBtn?.addEventListener('click', () => {
        modeAgentBtn.classList.add('active');
        modeClassicBtn.classList.remove('active');
        if (classicPanel) classicPanel.style.display = 'none';
        if (agentPanel) agentPanel.style.display = 'flex';
        if (!currentAgentPromptText) {
            loadAgentPrompt();
        }
    });

    // Step 1: Prompt loading & copying
    async function loadAgentPrompt() {
        if (!ytiPromptBox) return;
        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/agent-ingest/prompt`);
            const data = await res.json();
            if (res.ok && data.prompt_text) {
                currentAgentPromptText = data.prompt_text;
                ytiPromptBox.textContent = currentAgentPromptText;
            } else {
                ytiPromptBox.textContent = 'Could not load prompt from backend.';
            }
        } catch (err) {
            console.error('Failed to load agent prompt:', err);
            ytiPromptBox.textContent = 'Error loading agent prompt: ' + err.message;
        }
    }

    ytiCopyPromptBtn?.addEventListener('click', () => {
        if (!currentAgentPromptText) return;
        navigator.clipboard.writeText(currentAgentPromptText).then(() => {
            const origHtml = ytiCopyPromptBtn.innerHTML;
            ytiCopyPromptBtn.innerHTML = '<i class="fa-solid fa-check" style="color: #10B981;"></i> Copied!';
            setTimeout(() => { ytiCopyPromptBtn.innerHTML = origHtml; }, 2000);
        }).catch(err => {
            console.error('Copy prompt failed:', err);
            showToast('Failed to copy prompt to clipboard.', 'warning');
        });
    });

    // Step 2: Fetch metadata
    ytiFetchMetaBtn?.addEventListener('click', async () => {
        const url = ytiUrlInput?.value?.trim();
        if (!url) {
            showToast('Please enter a YouTube video URL first.', 'warning');
            ytiUrlInput?.focus();
            return;
        }

        const origHtml = ytiFetchMetaBtn.innerHTML;
        ytiFetchMetaBtn.disabled = true;
        ytiFetchMetaBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Fetching...';

        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/agent-ingest/metadata`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ youtube_url: url })
            });
            const json = await res.json();
            if (!res.ok) throw new Error(json.detail || 'Failed to fetch video metadata.');

            currentIngestMetadata = json.data;
            if (ytiMetaCard) ytiMetaCard.style.display = 'block';
            if (ytiMetaTitle) ytiMetaTitle.textContent = currentIngestMetadata.title || '(No title available)';
            if (ytiMetaAuthor) ytiMetaAuthor.textContent = currentIngestMetadata.author_name || '(Unknown author)';
            if (ytiMetaDuration) {
                if (currentIngestMetadata.duration) {
                    ytiMetaDuration.textContent = `${currentIngestMetadata.duration} (via Data API)`;
                } else {
                    ytiMetaDuration.textContent = 'Self-reported in breakdown';
                }
            }
            if (ytiMetaTeacher) ytiMetaTeacher.textContent = currentIngestMetadata.teacher_name || 'None detected';

            // Check content creator match
            const creatorMatch = currentIngestMetadata.creator_match || {};
            if (creatorMatch.exact_match) {
                currentIngestCreatorId = creatorMatch.exact_match.id;
                if (ytiCreatorConfirmBox) ytiCreatorConfirmBox.style.display = 'none';
            } else if (creatorMatch.fuzzy_candidates && creatorMatch.fuzzy_candidates.length > 0) {
                const candidate = creatorMatch.fuzzy_candidates[0];
                currentIngestCreatorId = null;
                if (ytiCreatorConfirmText) {
                    ytiCreatorConfirmText.innerHTML = `Plausible creator match found: <b>${escapeHtml(candidate.channel_name)}</b>. Link video to this creator?`;
                }
                if (ytiCreatorConfirmBox) ytiCreatorConfirmBox.style.display = 'flex';
                ytiConfirmCreatorBtn.onclick = () => {
                    currentIngestCreatorId = candidate.id;
                    ytiCreatorConfirmBox.style.display = 'none';
                    showToast(`Linked to content creator: ${candidate.channel_name}`, 'success');
                };
                ytiDismissCreatorBtn.onclick = () => {
                    currentIngestCreatorId = null;
                    ytiCreatorConfirmBox.style.display = 'none';
                };
            } else {
                currentIngestCreatorId = null;
                if (ytiCreatorConfirmBox) ytiCreatorConfirmBox.style.display = 'none';
            }

            showToast('Video metadata fetched successfully.', 'success');

            await checkExistingVideoData(url);
        } catch (err) {
            console.error('Metadata fetch error:', err);
            showToast(err.message, 'error');
        } finally {
            ytiFetchMetaBtn.disabled = false;
            ytiFetchMetaBtn.innerHTML = origHtml;
        }
    });

    // Existing-Data Check: right after Step 2 metadata succeeds, before Step 3 is touched.
    // Lets the user skip re-running the external video-watching agent if this video/chapter
    // combination already has staged review-queue data.
    async function checkExistingVideoData(youtubeUrl) {
        const chapterId = chapterSel?.value;
        if (!chapterId) return; // Can't scope the check without a chapter selected yet.

        try {
            const params = new URLSearchParams({ youtube_url: youtubeUrl, chapter_id: chapterId });
            const res = await fetch(`${API_BASE_URL}/api/youtube/agent-ingest/check-existing?${params.toString()}`);
            const data = await res.json();
            if (!res.ok || !data.exists) return;

            openVideoExistsModal(data.counts || {});
        } catch (err) {
            // Non-fatal: if the check itself fails, just let the user proceed with Step 3 as normal.
            console.error('Existing-data check failed:', err);
        }
    }

    function openVideoExistsModal(counts) {
        const approved = counts.approved || 0;
        const merged = counts.merged || 0;
        const pending = counts.pending || 0;
        const rejected = counts.rejected || 0;

        if (videoExistsSummary) {
            videoExistsSummary.textContent = `${approved} approved, ${pending} pending, ${rejected} rejected topic(s) found.`;
        }
        if (videoExistsMergedNote) {
            if (merged > 0) {
                videoExistsMergedNote.textContent = `(+${merged} merged into existing topics — see the Merged tab)`;
                videoExistsMergedNote.style.display = 'block';
            } else {
                videoExistsMergedNote.style.display = 'none';
            }
        }

        const hasApproved = approved > 0;
        if (videoExistsQuestion) {
            videoExistsQuestion.textContent = hasApproved
                ? 'Use the existing approved data and skip straight to question generation, or re-run the full pipeline from scratch?'
                : 'Nothing approved yet to reuse. Review the pending topics first, or re-run the full pipeline from scratch?';
        }
        if (useExistingDataBtn) useExistingDataBtn.style.display = hasApproved ? 'inline-flex' : 'none';
        if (goToPendingReviewBtn) goToPendingReviewBtn.style.display = hasApproved ? 'none' : 'inline-flex';

        if (videoExistsModal) videoExistsModal.style.display = 'flex';
    }

    function closeVideoExistsModal() {
        if (videoExistsModal) videoExistsModal.style.display = 'none';
    }

    function skipToReviewQueue(status) {
        closeVideoExistsModal();

        if (ytiStep3Card) ytiStep3Card.style.display = 'none';
        if (ytiValidationCard) ytiValidationCard.style.display = 'none';
        if (ytiStagingCard) ytiStagingCard.style.display = 'none';
        if (ytiStepsSkippedText) {
            ytiStepsSkippedText.textContent = status === 'approved'
                ? 'Using existing approved data for this video — Steps 3–7 skipped.'
                : 'Reviewing existing pending data for this video — Steps 3–7 skipped.';
        }
        if (ytiStepsSkippedBanner) ytiStepsSkippedBanner.style.display = 'block';

        setReviewQueueStatusFilter(status);

        if (reviewQueueCard) {
            reviewQueueCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    }

    closeVideoExistsModalBtn?.addEventListener('click', closeVideoExistsModal);
    rerunFromScratchBtn?.addEventListener('click', closeVideoExistsModal);
    useExistingDataBtn?.addEventListener('click', () => skipToReviewQueue('approved'));
    goToPendingReviewBtn?.addEventListener('click', () => skipToReviewQueue('pending'));

    // Step 3: Normalize
    ytiNormalizeBtn?.addEventListener('click', async () => {
        const rawText = ytiRawOutput?.value?.trim();
        if (!rawText) {
            showToast('Please paste the video agent raw breakdown first.', 'warning');
            ytiRawOutput?.focus();
            return;
        }

        const origHtml = ytiNormalizeBtn.innerHTML;
        ytiNormalizeBtn.disabled = true;
        ytiNormalizeBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Normalizing &amp; Validating...';

        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/agent-ingest/normalize`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ raw_agent_output: rawText })
            });
            const json = await res.json();
            if (!res.ok) throw new Error(json.detail || 'Normalization failed.');

            currentNormalizedBreakdown = json.data;
            showToast('Breakdown normalized successfully.', 'success');
            await runCoverageValidation(currentNormalizedBreakdown);
        } catch (err) {
            console.error('Normalization error:', err);
            showToast(err.message, 'error');
        } finally {
            ytiNormalizeBtn.disabled = false;
            ytiNormalizeBtn.innerHTML = origHtml;
        }
    });

    // Step 4: Coverage validation
    async function runCoverageValidation(normalizedData) {
        if (!normalizedData) return;
        if (ytiValidationCard) ytiValidationCard.style.display = 'block';

        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/agent-ingest/validate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ normalized_json: normalizedData })
            });
            const json = await res.json();
            if (!res.ok) throw new Error(json.detail || 'Validation failed.');

            const valData = json.data;
            renderValidationState(valData, normalizedData);
        } catch (err) {
            console.error('Validation check error:', err);
            showToast(err.message, 'error');
        }
    }

    function renderValidationState(valData, normalizedData) {
        if (ytiNormalizedJsonPre) {
            ytiNormalizedJsonPre.textContent = JSON.stringify(normalizedData, null, 2);
        }
        if (ytiNormalizedTopicsCount) {
            ytiNormalizedTopicsCount.textContent = (normalizedData.topics || []).length;
        }

        if (valData.valid) {
            if (ytiValidBanner) ytiValidBanner.style.display = 'block';
            if (ytiInvalidBanner) ytiInvalidBanner.style.display = 'none';
            if (ytiValidationBadge) {
                ytiValidationBadge.className = 'pill';
                ytiValidationBadge.style.background = 'rgba(16, 185, 129, 0.15)';
                ytiValidationBadge.style.color = '#10B981';
                ytiValidationBadge.style.border = '1px solid rgba(16, 185, 129, 0.3)';
                ytiValidationBadge.textContent = '✓ 100% Valid Coverage';
            }
            if (ytiStagingCard) {
                ytiStagingCard.style.display = 'block';
                ytiStagingCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }
        } else {
            if (ytiValidBanner) ytiValidBanner.style.display = 'none';
            if (ytiInvalidBanner) ytiInvalidBanner.style.display = 'block';
            if (ytiValidationBadge) {
                ytiValidationBadge.className = 'pill';
                ytiValidationBadge.style.background = 'rgba(239, 68, 68, 0.15)';
                ytiValidationBadge.style.color = '#F87171';
                ytiValidationBadge.style.border = '1px solid rgba(239, 68, 68, 0.3)';
                ytiValidationBadge.textContent = `⚠ ${valData.gaps.length} Gap(s) Found`;
            }
            if (ytiStagingCard) ytiStagingCard.style.display = 'none';

            // Render gaps list
            if (ytiGapsList) {
                ytiGapsList.innerHTML = '';
                (valData.gap_prompts || []).forEach((gp, idx) => {
                    const card = document.createElement('div');
                    card.className = 'yti-gap-card';
                    card.innerHTML = `
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                            <span style="font-size: 12px; font-weight: 700; color: #F87171;">
                                Gap #${idx + 1}: [${escapeHtml(gp.missing_start)} &rarr; ${escapeHtml(gp.missing_end)}]
                            </span>
                            <button class="btn btn-outline btn-xs copy-gap-prompt-btn" style="font-size: 11px;">
                                <i class="fa-regular fa-copy"></i> Copy Prompt
                            </button>
                        </div>
                        <div style="font-size: 12px; color: var(--text-muted);">${escapeHtml(gp.context)}</div>
                        <pre class="yti-gap-prompt-pre">${escapeHtml(gp.prompt_text)}</pre>
                    `;
                    card.querySelector('.copy-gap-prompt-btn')?.addEventListener('click', (e) => {
                        const btn = e.currentTarget;
                        navigator.clipboard.writeText(gp.prompt_text).then(() => {
                            btn.innerHTML = '<i class="fa-solid fa-check" style="color: #10B981;"></i> Copied!';
                            setTimeout(() => { btn.innerHTML = '<i class="fa-regular fa-copy"></i> Copy Prompt'; }, 2000);
                        });
                    });
                    ytiGapsList.appendChild(card);
                });
            }
        }
    }

    // Step 5: Merge gaps
    ytiMergeGapsBtn?.addEventListener('click', async () => {
        const gapText = ytiGapFillInput?.value?.trim();
        if (!gapText) {
            showToast('Please paste the agent response for the missing gap window.', 'warning');
            ytiGapFillInput?.focus();
            return;
        }

        const origHtml = ytiMergeGapsBtn.innerHTML;
        ytiMergeGapsBtn.disabled = true;
        ytiMergeGapsBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Merging...';

        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/agent-ingest/merge-gaps`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    normalized_json: currentNormalizedBreakdown,
                    gap_responses: [gapText]
                })
            });
            const json = await res.json();
            if (!res.ok) throw new Error(json.detail || 'Failed to merge gaps.');

            currentNormalizedBreakdown = json.data.normalized_json;
            renderValidationState(json.data, currentNormalizedBreakdown);

            if (json.data.valid) {
                showToast('Gaps resolved! All windows covered seamlessly.', 'success');
                if (ytiGapFillInput) ytiGapFillInput.value = '';
            } else {
                showToast(`Merged fill. ${json.data.gaps.length} remaining gap(s) to resolve.`, 'info');
            }
        } catch (err) {
            console.error('Gap merge error:', err);
            showToast(err.message, 'error');
        } finally {
            ytiMergeGapsBtn.disabled = false;
            ytiMergeGapsBtn.innerHTML = origHtml;
        }
    });

    // Step 6 & 7: Match topics & Stage
    ytiStageBtn?.addEventListener('click', async () => {
        const chapterId = chapterSel?.value;
        if (!chapterId) {
            showToast('Please select a Chapter in the taxonomy selector above.', 'warning');
            chapterSel?.focus();
            return;
        }

        const ytUrl = ytiUrlInput?.value?.trim() || (currentIngestMetadata ? currentIngestMetadata.youtube_url : '');
        if (!ytUrl) {
            showToast('Please enter the YouTube video URL.', 'warning');
            ytiUrlInput?.focus();
            return;
        }

        if (!currentNormalizedBreakdown) {
            showToast('Please normalize and validate the breakdown first.', 'warning');
            return;
        }

        const origHtml = ytiStageBtn.innerHTML;
        ytiStageBtn.disabled = true;
        ytiStageBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Matching Topics &amp; Staging...';

        try {
            const modelName = document.getElementById('yti-model-select')?.value || 'muse-spark-1.3-contributor';
            const res = await fetch(`${API_BASE_URL}/api/youtube/agent-ingest/match-and-stage`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    validated_json: currentNormalizedBreakdown,
                    chapter_id: chapterId,
                    youtube_url: ytUrl,
                    title: currentIngestMetadata?.title || '',
                    creator_id: currentIngestCreatorId,
                    model_name: modelName,
                })
            });
            const json = await res.json();
            if (!res.ok) {
                const errorMsg = json.detail || json.message || 'Topic matching and staging failed.';
                if (res.status === 409) {
                    showToast(errorMsg, 'warning', 7000);
                    if (ytiStagingResults) {
                        ytiStagingResults.style.display = 'block';
                        ytiStagingResults.innerHTML = `
                            <div style="padding: 14px 18px; background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.35); border-radius: var(--radius-sm); margin-bottom: 12px;">
                                <h4 style="margin: 0 0 6px 0; color: #F59E0B; display: flex; align-items: center; gap: 8px;">
                                    <i class="fa-solid fa-triangle-exclamation"></i> Staging Prevented (Pending Items Exist)
                                </h4>
                                <p style="margin: 0; font-size: 13px; color: var(--text-main);">${escapeHtml(errorMsg)}</p>
                            </div>
                        `;
                    }
                    loadReviewQueue();
                    if (reviewQueueCard) {
                        reviewQueueCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
                    }
                    return;
                }
                throw new Error(errorMsg);
            }

            const stageData = json.data;
            showToast(`Successfully staged ${stageData.staged_count} topic candidates for review!`, 'success');

            // Render staging result summary
            if (ytiStagingResults) {
                ytiStagingResults.style.display = 'block';
                let matchesHtml = (stageData.topic_matches || []).map(m => {
                    const confPct = ((m.confidence || 0) * 100).toFixed(0);
                    return `
                        <div style="padding: 10px 14px; background: rgba(0,0,0,0.18); border-radius: var(--radius-sm); border: 1px solid var(--border-color); margin-bottom: 8px;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                                <b>${escapeHtml(m.topic_label)}</b>
                                <span class="pill" style="font-size: 11px; background: rgba(99,102,241,0.15); color: #818CF8;">${confPct}% match</span>
                            </div>
                            <div style="font-size: 12px; color: var(--text-muted);">${escapeHtml(m.key_concepts_summary || m.concept_summary || '')}</div>
                        </div>
                    `;
                }).join('');

                ytiStagingResults.innerHTML = `
                    <div style="padding: 14px; background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3); border-radius: var(--radius-sm); margin-bottom: 12px;">
                        <h4 style="margin: 0 0 6px 0; color: #10B981;"><i class="fa-solid fa-circle-check"></i> Staged ${stageData.staged_count} Topics</h4>
                        <p style="margin: 0; font-size: 12px; color: var(--text-muted);">The topics have been placed in the Review Queue. Scroll down to review and approve them individually or in bulk.</p>
                    </div>
                    ${matchesHtml}
                `;
            }

            // Load Review Queue and scroll to it
            loadReviewQueue();
            if (reviewQueueCard) {
                reviewQueueCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        } catch (err) {
            console.error('Staging error:', err);
            showToast(err.message, 'error');
        } finally {
            ytiStageBtn.disabled = false;
            ytiStageBtn.innerHTML = origHtml;
        }
    });

    // ================================================
    // REVIEW QUEUE: persisted Layer 1 / Layer 2 proposals + confident windows + agent ingest candidates
    // ================================================
    const reviewQueueCard = document.getElementById('yt-review-queue-card');
    const reviewQueueCount = document.getElementById('yt-review-queue-count');
    const reviewQueueList = document.getElementById('yt-review-queue-list');
    const reviewQueueEmpty = document.getElementById('yt-review-queue-empty');
    const reviewQueueRefreshBtn = document.getElementById('yt-review-queue-refresh-btn');
    const reviewFilterBtns = document.querySelectorAll('[data-yt-review-status]');

    // Bulk action elements
    const rqSelectAllCb = document.getElementById('yt-rq-select-all-cb');
    const rqConfFilterSel = document.getElementById('yt-rq-conf-filter');
    const rqBulkApproveBtn = document.getElementById('yt-rq-bulk-approve-btn');
    const rqBulkRejectBtn = document.getElementById('yt-rq-bulk-reject-btn');
    const rqSelectedCountSpan = document.getElementById('yt-rq-selected-count');

    // Batch Generation elements
    const rqBatchGenBar = document.getElementById('yt-rq-batch-gen-bar');
    const rqBatchTextbookUrlInput = document.getElementById('yt-rq-batch-textbook-url');
    const rqBatchTotalQuestionsInput = document.getElementById('yt-rq-batch-total-questions');
    const rqBatchGenerateBtn = document.getElementById('yt-rq-batch-generate-btn');
    const rqGenSelectedCountSpan = document.getElementById('yt-rq-gen-selected-count');

    let currentReviewQueueStatus = 'pending';
    let currentReviewQueueItems = [];
    const selectedReviewQueueIds = new Set();

    function formatSecs(s) {
        s = Math.max(0, Math.round(s || 0));
        const h = Math.floor(s / 3600);
        const m = Math.floor((s % 3600) / 60);
        const sec = s % 60;
        const mm = String(m).padStart(2, '0');
        const ss = String(sec).padStart(2, '0');
        return h > 0 ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
    }

    function setReviewQueueStatusFilter(status) {
        reviewFilterBtns.forEach(b => {
            b.classList.toggle('active', b.getAttribute('data-yt-review-status') === status);
        });
        currentReviewQueueStatus = status;
        selectedReviewQueueIds.clear();
        updateBulkButtonsState();
        loadReviewQueue();
    }

    reviewFilterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            setReviewQueueStatusFilter(btn.getAttribute('data-yt-review-status'));
        });
    });

    reviewQueueRefreshBtn?.addEventListener('click', () => {
        selectedReviewQueueIds.clear();
        updateBulkButtonsState();
        loadReviewQueue();
    });

    // Confidence filter change
    rqConfFilterSel?.addEventListener('change', () => {
        applyConfidenceFilter();
    });

    function applyConfidenceFilter() {
        const threshold = rqConfFilterSel?.value || 'all';
        const cards = document.querySelectorAll('#yt-review-queue-list .rq-item-card');
        cards.forEach(card => {
            const conf = parseFloat(card.getAttribute('data-confidence') || '0');
            let show = true;
            if (threshold === '0.9') show = conf >= 0.90;
            else if (threshold === '0.8') show = conf >= 0.80;
            else if (threshold === '0.7') show = conf >= 0.70;
            else if (threshold === 'low') show = conf < 0.70;
            card.style.display = show ? 'block' : 'none';
        });
        updateSelectAllState();
    }

    // Select all checkbox
    rqSelectAllCb?.addEventListener('change', (e) => {
        const isChecked = e.target.checked;
        const visibleCheckboxes = document.querySelectorAll('#yt-review-queue-list .rq-item-card:not([style*="display: none"]) .yt-rq-card-cb');
        visibleCheckboxes.forEach(cb => {
            cb.checked = isChecked;
            const itemId = cb.getAttribute('data-item-id');
            if (isChecked) selectedReviewQueueIds.add(itemId);
            else selectedReviewQueueIds.delete(itemId);
        });
        updateBulkButtonsState();
    });

    function updateSelectAllState() {
        const visibleCheckboxes = document.querySelectorAll('#yt-review-queue-list .rq-item-card:not([style*="display: none"]) .yt-rq-card-cb');
        if (!visibleCheckboxes.length) {
            if (rqSelectAllCb) rqSelectAllCb.checked = false;
            return;
        }
        let allChecked = true;
        visibleCheckboxes.forEach(cb => {
            if (!cb.checked) allChecked = false;
        });
        if (rqSelectAllCb) rqSelectAllCb.checked = allChecked;
    }

    function updateBulkButtonsState() {
        const count = selectedReviewQueueIds.size;
        if (rqSelectedCountSpan) rqSelectedCountSpan.textContent = count;
        if (rqGenSelectedCountSpan) rqGenSelectedCountSpan.textContent = count;

        const isPending = currentReviewQueueStatus === 'pending';
        const isApproved = currentReviewQueueStatus === 'approved';

        if (rqBulkApproveBtn) rqBulkApproveBtn.disabled = (!isPending || count === 0);
        if (rqBulkRejectBtn) rqBulkRejectBtn.disabled = (!isPending || count === 0);
        if (rqBatchGenerateBtn) rqBatchGenerateBtn.disabled = (!isApproved || count === 0);

        if (rqBatchGenBar) {
            rqBatchGenBar.style.display = isApproved ? 'flex' : 'none';
        }

        updateSelectAllState();
    }

    // Bulk Approve
    rqBulkApproveBtn?.addEventListener('click', async () => {
        const ids = Array.from(selectedReviewQueueIds);
        if (!ids.length) return;

        const origHtml = rqBulkApproveBtn.innerHTML;
        rqBulkApproveBtn.disabled = true;
        rqBulkApproveBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Approving...';

        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/review-queue/bulk-decide`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ item_ids: ids, decision: 'approve' })
            });
            const json = await res.json();
            if (!res.ok) throw new Error(json.detail || 'Bulk approve failed.');

            const summary = json.data;
            showToast(`Approved ${summary.success_count} item(s). ${summary.error_count ? `(${summary.error_count} errors)` : ''}`, 'success');
            selectedReviewQueueIds.clear();
            updateBulkButtonsState();
            loadReviewQueue();
        } catch (err) {
            console.error('Bulk approve error:', err);
            showToast(err.message, 'error');
        } finally {
            rqBulkApproveBtn.disabled = false;
            rqBulkApproveBtn.innerHTML = origHtml;
        }
    });

    // Bulk Reject
    rqBulkRejectBtn?.addEventListener('click', async () => {
        const ids = Array.from(selectedReviewQueueIds);
        if (!ids.length) return;

        const origHtml = rqBulkRejectBtn.innerHTML;
        rqBulkRejectBtn.disabled = true;
        rqBulkRejectBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Rejecting...';

        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/review-queue/bulk-decide`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ item_ids: ids, decision: 'reject' })
            });
            const json = await res.json();
            if (!res.ok) throw new Error(json.detail || 'Bulk reject failed.');

            const summary = json.data;
            showToast(`Rejected ${summary.success_count} item(s).`, 'info');
            selectedReviewQueueIds.clear();
            updateBulkButtonsState();
            loadReviewQueue();
        } catch (err) {
            console.error('Bulk reject error:', err);
            showToast(err.message, 'error');
        } finally {
            rqBulkRejectBtn.disabled = false;
            rqBulkRejectBtn.innerHTML = origHtml;
        }
    });

    // Batch Generate Questions (Approved topics)
    rqBatchGenerateBtn?.addEventListener('click', async () => {
        const ids = Array.from(selectedReviewQueueIds);
        if (!ids.length) {
            showToast('Please select at least one approved topic for batch generation.', 'warning');
            return;
        }

        const textbookUrl = rqBatchTextbookUrlInput ? rqBatchTextbookUrlInput.value.trim() : '';
        const totalQuestions = parseInt(rqBatchTotalQuestionsInput ? rqBatchTotalQuestionsInput.value : '100', 10) || 100;
        const modelSelect = document.getElementById('yti-model-select');
        const modelName = modelSelect ? modelSelect.value : 'muse-spark-1.3-contributor';

        const origHtml = rqBatchGenerateBtn.innerHTML;
        rqBatchGenerateBtn.disabled = true;
        rqBatchGenerateBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating Questions...';

        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/review-queue/batch-generate-questions`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    item_ids: ids,
                    textbook_url: textbookUrl || null,
                    total_questions: totalQuestions,
                    model_name: modelName
                })
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Batch question generation failed.');

            showToast(`Batch Complete: Generated & staged ${data.total_generated || 0} questions across ${data.topics_processed || 0} topics! Check Generation tab.`, 'success', 9000);
            selectedReviewQueueIds.clear();
            updateBulkButtonsState();
            loadReviewQueue();
        } catch (err) {
            console.error('Batch question generation error:', err);
            showToast(`Batch generation failed: ${err.message}`, 'error');
        } finally {
            rqBatchGenerateBtn.disabled = false;
            rqBatchGenerateBtn.innerHTML = origHtml;
        }
    });

    async function loadReviewQueue() {
        const videoId = currentYouTubeTranscript?.video_id || currentIngestMetadata?.video_id;
        const chapterId = chapterSel?.value;
        if (!chapterId) {
            if (reviewQueueCard) reviewQueueCard.style.display = 'none';
            return;
        }

        if (reviewQueueCard) reviewQueueCard.style.display = 'block';
        if (reviewQueueList) reviewQueueList.innerHTML = '<div style="text-align:center; padding: 20px; color: var(--text-muted);"><i class="fa-solid fa-spinner fa-spin"></i> Loading review queue...</div>';
        if (reviewQueueEmpty) reviewQueueEmpty.style.display = 'none';

        try {
            const params = new URLSearchParams({ chapter_id: chapterId, status: currentReviewQueueStatus });
            if (videoId) params.append('video_id', videoId);

            const res = await fetch(`${API_BASE_URL}/api/youtube/review-queue?${params.toString()}`);
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Failed to load review queue.');
            currentReviewQueueItems = data.items || [];
            renderReviewQueue(currentReviewQueueItems);
        } catch (err) {
            console.error('Review queue load error:', err);
            if (reviewQueueList) reviewQueueList.innerHTML = `<div style="text-align:center; padding: 20px; color: #EF4444;">Failed to load review queue: ${escapeHtml(err.message)}</div>`;
        }
    }

    function renderReviewQueue(items) {
        if (reviewQueueCount) reviewQueueCount.textContent = `${items.length} item${items.length === 1 ? '' : 's'}`;
        if (!reviewQueueList) return;
        reviewQueueList.innerHTML = '';

        if (!items.length) {
            if (reviewQueueEmpty) reviewQueueEmpty.style.display = 'block';
            updateBulkButtonsState();
            return;
        }
        if (reviewQueueEmpty) reviewQueueEmpty.style.display = 'none';

        items.forEach(item => {
            reviewQueueList.appendChild(buildReviewQueueCard(item));
        });

        applyConfidenceFilter();
        updateBulkButtonsState();
    }

    function buildReviewQueueCard(item) {
        const card = document.createElement('div');
        const isPending = item.status === 'pending';
        const isAgentIngest = item.kind === 'agent_ingest' || Boolean(item.agent_ingest_payload);
        const isProposal = item.kind === 'proposal' && !isAgentIngest;
        const isNewTopicCandidate = isAgentIngest && item.proposed_action === 'new_topic_candidate';
        const confidenceVal = item.confidence != null ? item.confidence : 0;

        card.className = 'card glass-card rq-item-card' + (isAgentIngest ? ' agent-ingest-card' : '');
        card.setAttribute('data-confidence', confidenceVal);
        card.setAttribute('data-item-id', item.id);

        let borderLeftColor = '#10B981';
        if (item.low_confidence) borderLeftColor = '#F59E0B';
        else if (isAgentIngest) borderLeftColor = '#C084FC';
        else if (isProposal) borderLeftColor = '#818CF8';

        card.style.cssText = `padding: 14px 16px; border-left: 3px solid ${borderLeftColor}; margin-bottom: 0;`;

        const entityLabel = item.entity_type === 'topic' ? 'Topic' : 'Subtopic';

        // Badges
        let levelBadge = '';
        if (isAgentIngest) {
            levelBadge = `<span class="pill" style="background: rgba(168, 85, 247, 0.18); color: #C084FC; border: 1px solid rgba(168, 85, 247, 0.45); font-size: 10px; font-weight: 700; letter-spacing: 0.4px; padding: 3px 9px;"><i class="fa-solid fa-robot"></i> AGENT INGEST TOPIC</span>`;
        } else if (item.entity_type === 'topic') {
            levelBadge = `<span class="pill" style="background: rgba(56, 189, 248, 0.18); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.45); font-size: 10px; font-weight: 700; letter-spacing: 0.4px; padding: 3px 9px;"><i class="fa-solid fa-bookmark"></i> TOPIC</span>`;
        } else {
            levelBadge = `<span class="pill" style="background: rgba(217, 70, 239, 0.18); color: #E879F9; border: 1px solid rgba(217, 70, 239, 0.45); font-size: 10px; font-weight: 700; letter-spacing: 0.4px; padding: 3px 9px;"><i class="fa-solid fa-layer-group"></i> SUBTOPIC</span>`;
        }

        let kindBadge = '';
        if (isNewTopicCandidate) {
            kindBadge = `<span class="pill" style="background: rgba(192, 132, 252, 0.18); color: #C084FC; border: 1px solid rgba(192,132,252,0.4); font-size: 10px; padding: 2px 7px;"><i class="fa-solid fa-lightbulb"></i> New Topic Candidate</span>`;
        } else if (isAgentIngest) {
            kindBadge = `<span class="pill" style="background: rgba(99, 102, 241, 0.15); color: #818CF8; font-size: 10px; padding: 2px 7px;"><i class="fa-solid fa-bullseye"></i> Topic Match</span>`;
        } else if (isProposal) {
            kindBadge = `<span class="pill" style="background: rgba(99, 102, 241, 0.15); color: #818CF8; font-size: 10px; padding: 2px 7px;"><i class="fa-solid fa-circle-question"></i> Proposal (${item.proposed_action === 'merge_existing' ? 'Likely Match' : 'New'})</span>`;
        } else {
            kindBadge = `<span class="pill" style="background: rgba(16, 185, 129, 0.15); color: #10B981; font-size: 10px; padding: 2px 7px;"><i class="fa-solid fa-bullseye"></i> Confident Match</span>`;
        }

        const lowConfBadge = item.low_confidence
            ? `<span class="pill" style="background: rgba(245, 158, 11, 0.15); color: #F59E0B; font-size: 10px; padding: 2px 7px;"><i class="fa-solid fa-triangle-exclamation"></i> Low Confidence — review carefully</span>`
            : '';

        const parentTopicLine = item.parent_topic?.name
            ? `<div style="font-size: 12px; color: #E879F9; margin: 4px 0 2px; display: flex; align-items: center; gap: 5px;"><i class="fa-solid fa-diagram-project" style="opacity: 0.8;"></i> Subtopic of: <strong>${escapeHtml(item.parent_topic.name)}</strong></div>`
            : '';

        let bodyHtml = '';
        if (isNewTopicCandidate) {
            const payload = item.agent_ingest_payload || {};
            const suggestion = payload.new_topic_suggestion || {};
            const segments = payload.segments || [];

            let segmentsTableHtml = '';
            if (segments.length > 0) {
                segmentsTableHtml = `
                    <details style="margin-top: 8px;">
                        <summary style="font-size: 11px; color: #818CF8; cursor: pointer; user-select: none;">
                            <i class="fa-solid fa-list-check"></i> View ${segments.length} Video Segments
                        </summary>
                        <div style="margin-top: 6px; display: flex; flex-direction: column; gap: 4px; max-height: 160px; overflow-y: auto; padding-right: 4px;">
                            ${segments.map(s => `
                                <div style="font-size: 11px; padding: 4px 8px; background: rgba(0,0,0,0.25); border-radius: 4px; display: flex; justify-content: space-between; align-items: center; gap: 8px;">
                                    <div>
                                        <span class="pill" style="font-size: 9px; padding: 1px 5px; ${s.type === 'practice_questions' ? 'background: rgba(245,158,11,0.15); color: #F59E0B;' : 'background: rgba(6,182,212,0.15); color: #06B6D4;'}">${s.type === 'practice_questions' ? 'Practice' : 'Concept'}</span>
                                        <span style="font-weight: 500; margin-left: 4px;">${escapeHtml(s.label || '')}</span>
                                    </div>
                                    <span style="font-family: var(--font-mono); color: var(--text-muted); font-size: 10px;">[${escapeHtml(s.start_timestamp)} &rarr; ${escapeHtml(s.end_timestamp)}]</span>
                                </div>
                            `).join('')}
                        </div>
                    </details>
                `;
            }

            const positionText = suggestion.position_anchor_topic_name
                ? `Chronologically falls <strong>${escapeHtml(suggestion.position_relation || 'near')}</strong> "<strong>${escapeHtml(suggestion.position_anchor_topic_name)}</strong>" (advisory only — placement isn't stored; this system doesn't track topic order yet)`
                : `No matched neighboring topic to position against (advisory only)`;

            bodyHtml = `
                <div style="font-size: 13px; color: var(--text-main); margin: 6px 0;">
                    Video Topic: <strong>${escapeHtml(item.new_subtopic_label || 'Untitled')}</strong>
                    <span class="pill" style="background: rgba(192,132,252,0.15); color: #C084FC; font-size: 10px; margin-left: 6px;">${(suggestion.duration_minutes ?? ((item.end_seconds - item.start_seconds) / 60)).toFixed(1)} min, no curriculum match</span>
                </div>
                <div style="font-size: 12px; color: var(--text-main); background: rgba(192,132,252,0.08); border-left: 2px solid #C084FC; padding: 8px 12px; border-radius: 4px; margin: 6px 0; line-height: 1.4;">
                    <div style="margin-bottom: 6px;"><i class="fa-solid fa-wand-magic-sparkles" style="opacity:0.8;"></i> Why this might be a new topic (context only — not the trigger): ${escapeHtml(suggestion.rationale || item.sample_text || '')}</div>
                    <div style="font-size: 11px; color: var(--text-muted);">${positionText}</div>
                </div>
                ${segmentsTableHtml}
            `;
        } else if (isAgentIngest) {
            const matchedName = item.matched_topic?.name || 'No Direct Match';
            const matchedSubtopicName = item.matched_subtopic?.name;
            // Only show a confidence percentage when there's an actual matched topic to attach it
            // to -- a null match paired with a confidence number (from a model output the backend
            // guard didn't catch, or from data staged before that guard existed) is meaningless and
            // misleading to a reviewer ("No Direct Match (89%)" reads as a confident non-match).
            const confPct = (item.matched_topic?.name && item.confidence != null) ? `${(item.confidence * 100).toFixed(0)}%` : null;
            const payload = item.agent_ingest_payload || {};
            const keySummary = payload.key_concepts_summary || item.sample_text || '';
            const segments = payload.segments || [];
            const absorbedCount = payload.absorbed_segments_count || 0;
            const candidateMatches = payload.candidate_matches || [];

            let segmentsTableHtml = '';
            if (segments.length > 0) {
                segmentsTableHtml = `
                    <details style="margin-top: 8px;">
                        <summary style="font-size: 11px; color: #818CF8; cursor: pointer; user-select: none;">
                            <i class="fa-solid fa-list-check"></i> View ${segments.length} Video Segments${absorbedCount > 0 ? ` (${absorbedCount} absorbed)` : ''}
                        </summary>
                        <div style="margin-top: 6px; display: flex; flex-direction: column; gap: 4px; max-height: 160px; overflow-y: auto; padding-right: 4px;">
                            ${segments.map(s => `
                                <div style="font-size: 11px; padding: 4px 8px; background: rgba(0,0,0,0.25); border-radius: 4px; display: flex; justify-content: space-between; align-items: center; gap: 8px;" ${s.absorbed_note ? `title="${escapeHtml(s.absorbed_note)}"` : ''}>
                                    <div>
                                        <span class="pill" style="font-size: 9px; padding: 1px 5px; ${s.type === 'practice_questions' ? 'background: rgba(245,158,11,0.15); color: #F59E0B;' : 'background: rgba(6,182,212,0.15); color: #06B6D4;'}">${s.type === 'practice_questions' ? 'Practice' : 'Concept'}</span>
                                        <span style="font-weight: 500; margin-left: 4px;">${escapeHtml(s.label || '')}</span>
                                        ${s.absorbed_note ? `<span class="pill" style="font-size: 9px; padding: 1px 5px; background: rgba(192,132,252,0.15); color: #C084FC; margin-left: 4px;"><i class="fa-solid fa-layer-group"></i> absorbed</span>` : ''}
                                    </div>
                                    <span style="font-family: var(--font-mono); color: var(--text-muted); font-size: 10px;">[${escapeHtml(s.start_timestamp)} &rarr; ${escapeHtml(s.end_timestamp)}]</span>
                                </div>
                            `).join('')}
                        </div>
                    </details>
                `;
            }

            let candidatesHtml = '';
            if (candidateMatches.length > 0) {
                candidatesHtml = `
                    <details style="margin-top: 6px;">
                        <summary style="font-size: 11px; color: var(--text-muted); cursor: pointer; user-select: none;">
                            <i class="fa-solid fa-diagram-project"></i> View Semantic Candidates (${candidateMatches.length})
                        </summary>
                        <div style="margin-top: 6px; display: flex; flex-direction: column; gap: 6px; font-size: 11px; padding: 6px 10px; background: rgba(0,0,0,0.2); border-radius: 4px;">
                            ${candidateMatches.map(c => `
                                <div>
                                    <div style="display: flex; align-items: center; gap: 6px;">
                                        <strong style="color: #818CF8;">${escapeHtml(c.name || '')}</strong>
                                        <span class="pill" style="font-size: 9px; padding: 1px 5px; background: rgba(99,102,241,0.15); color: #818CF8;">${((c.similarity || 0) * 100).toFixed(0)}% match</span>
                                    </div>
                                    ${(c.subtopics && c.subtopics.length > 0) ? `
                                        <div style="padding-left: 12px; margin-top: 3px; display: flex; flex-direction: column; gap: 2px;">
                                            ${c.subtopics.map(sub => `
                                                <div style="color: var(--text-muted); font-size: 10px; display: flex; align-items: center; gap: 4px;">
                                                    <span>&bull;</span>
                                                    <span>${escapeHtml(sub.name || '')}</span>
                                                    <span style="opacity: 0.7;">(${((sub.similarity || 0) * 100).toFixed(0)}%)</span>
                                                </div>
                                            `).join('')}
                                        </div>
                                    ` : ''}
                                </div>
                            `).join('')}
                        </div>
                    </details>
                `;
            }

            const subtopicBadge = matchedSubtopicName
                ? `<span class="pill" style="background: rgba(217, 70, 239, 0.15); color: #E879F9; font-size: 10px; margin-left: 6px;"><i class="fa-solid fa-layer-group"></i> Subtopic: <b>${escapeHtml(matchedSubtopicName)}</b></span>`
                : '';

            bodyHtml = `
                <div style="font-size: 13px; color: var(--text-main); margin: 6px 0; display: flex; align-items: center; flex-wrap: wrap; gap: 4px;">
                    <span>Video Topic: <strong>${escapeHtml(item.new_subtopic_label || 'Untitled')}</strong></span>
                    <span class="pill" style="background: rgba(99,102,241,0.15); color: #818CF8; font-size: 10px; margin-left: 6px;">Matched Topic: <b>${escapeHtml(matchedName)}</b>${confPct ? ` (${confPct})` : ''}</span>
                    ${subtopicBadge}
                </div>
                ${keySummary ? `<div style="font-size: 12px; color: var(--text-main); background: rgba(0,0,0,0.18); border-left: 2px solid #C084FC; padding: 8px 12px; border-radius: 4px; margin: 6px 0; line-height: 1.4;">${escapeHtml(keySummary)}</div>` : ''}
                ${segmentsTableHtml}
                ${candidatesHtml}
            `;
        } else if (!isProposal) {
            const matchedName = item.matched_topic?.name || item.matched_subtopic?.name || item.new_subtopic_label || 'Unknown';
            const confPct = item.confidence != null ? `${(item.confidence * 100).toFixed(1)}%` : 'n/a';
            bodyHtml = `
                <div style="font-size: 13px; color: var(--text-main); margin: 6px 0;">
                    Matched <strong>${entityLabel}</strong>: <strong>${escapeHtml(matchedName)}</strong>
                    <span class="pill" style="background: rgba(148,163,184,0.12); color: var(--text-muted); font-size: 10px; margin-left: 6px;">${confPct} match</span>
                </div>
            `;
        } else {
            bodyHtml = `
                <div style="font-size: 13px; color: var(--text-main); margin: 6px 0;">
                    Proposed name: <strong>${escapeHtml(item.new_subtopic_label || 'Untitled')}</strong>
                </div>
                ${item.matched_concept ? `<div style="font-size: 12px; color: var(--text-muted); margin-bottom: 4px;">${escapeHtml(item.matched_concept)}</div>` : ''}
                ${item.sample_text ? `<div style="font-size: 12px; color: var(--text-muted); font-style: italic; border-left: 2px solid rgba(129,140,248,0.4); padding-left: 10px;">"${escapeHtml(item.sample_text)}"</div>` : ''}
                ${(item.textbook_matches && item.textbook_matches.length > 0) ? `
                    <div style="margin-top: 6px; font-size: 11px; color: var(--text-muted);">
                        <strong>Textbook backing:</strong>
                        ${item.textbook_matches.slice(0, 2).map(tm => `<div style="margin-top:2px;">📖 ${escapeHtml(tm.section_title || '')} (p.${tm.page_number || '?'}, ${((tm.similarity || 0) * 100).toFixed(0)}%)</div>`).join('')}
                    </div>
                ` : ''}
            `;
        }

        let actionsHtml = '';
        if (isPending) {
            const isUnmatched = isAgentIngest && !item.matched_topic_id;
            const isUnmatchedOrLowConf = isAgentIngest && (isUnmatched || item.low_confidence || isNewTopicCandidate);
            const rematchBtnHtml = isUnmatchedOrLowConf
                ? `<button type="button" class="btn btn-sm rq-rematch-embedding-btn" style="background: rgba(192,132,252,0.15); color: #C084FC; border: 1px solid rgba(192,132,252,0.3); font-size: 11px;"><i class="fa-solid fa-wand-magic-sparkles"></i> Re-match via Summary Embedding</button>`
                : '';
            const rematchResultsContainer = isUnmatchedOrLowConf
                ? `<div class="rq-rematch-results" style="display: none; margin-top: 8px; flex-direction: column; gap: 6px; padding: 8px 10px; background: rgba(0,0,0,0.25); border-radius: 6px; border: 1px solid rgba(192,132,252,0.2);"></div>`
                : '';

            if (isNewTopicCandidate || (isAgentIngest && isUnmatched)) {
                const suggestion = (item.agent_ingest_payload || {}).new_topic_suggestion || {};
                actionsHtml = `
                    <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 10px;">
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                            <label style="font-size: 11px; color: var(--text-muted);">Start (s): <input type="number" class="rq-start-input" value="${item.start_seconds}" style="width: 70px; padding: 3px 6px; font-size: 12px;"></label>
                            <label style="font-size: 11px; color: var(--text-muted);">End (s): <input type="number" class="rq-end-input" value="${item.end_seconds}" style="width: 70px; padding: 3px 6px; font-size: 12px;"></label>
                        </div>
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                            <input type="text" class="rq-new-topic-name-input" value="${escapeHtml(suggestion.suggested_topic_name || item.new_subtopic_label || '')}" placeholder="New topic name" style="flex: 1; min-width: 160px; padding: 5px 8px; font-size: 12px;">
                            <input type="text" class="rq-new-subtopic-name-input" value="${escapeHtml(suggestion.suggested_subtopic_name || '')}" placeholder="New subtopic name" style="flex: 1; min-width: 160px; padding: 5px 8px; font-size: 12px;">
                        </div>
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                            <button class="btn btn-sm rq-approve-new-topic-btn" style="background: rgba(16,185,129,0.15); color: #10B981; border: 1px solid rgba(16,185,129,0.3);"><i class="fa-solid fa-plus"></i> Create New Topic + Subtopic</button>
                            <button class="btn btn-outline btn-sm rq-reject-btn" style="color: #EF4444; border-color: rgba(239,68,68,0.3);"><i class="fa-solid fa-xmark"></i> Reject</button>
                            ${rematchBtnHtml}
                        </div>
                        ${rematchResultsContainer}
                    </div>
                `;
            } else if (isAgentIngest && item.low_confidence) {
                actionsHtml = `
                    <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 10px;">
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                            <label style="font-size: 11px; color: var(--text-muted);">Start (s): <input type="number" class="rq-start-input" value="${item.start_seconds}" style="width: 70px; padding: 3px 6px; font-size: 12px;"></label>
                            <label style="font-size: 11px; color: var(--text-muted);">End (s): <input type="number" class="rq-end-input" value="${item.end_seconds}" style="width: 70px; padding: 3px 6px; font-size: 12px;"></label>
                            <button class="btn btn-sm rq-approve-btn" style="background: rgba(16,185,129,0.15); color: #10B981; border: 1px solid rgba(16,185,129,0.3);"><i class="fa-solid fa-check"></i> Approve Match</button>
                            <button class="btn btn-outline btn-sm rq-reject-btn" style="color: #EF4444; border-color: rgba(239,68,68,0.3);"><i class="fa-solid fa-xmark"></i> Reject</button>
                            ${rematchBtnHtml}
                        </div>
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-top: 2px;">
                            <input type="text" class="rq-new-topic-name-input" value="${escapeHtml(item.new_subtopic_label || '')}" placeholder="Or override with new topic name" style="flex: 1; min-width: 140px; padding: 4px 8px; font-size: 11px;">
                            <input type="text" class="rq-new-subtopic-name-input" placeholder="New subtopic name" style="flex: 1; min-width: 140px; padding: 4px 8px; font-size: 11px;">
                            <button class="btn btn-sm rq-approve-new-topic-btn" style="background: rgba(192,132,252,0.15); color: #C084FC; border: 1px solid rgba(192,132,252,0.3); font-size: 11px;"><i class="fa-solid fa-plus"></i> Create as New</button>
                        </div>
                        ${rematchResultsContainer}
                    </div>
                `;
            } else if (!isProposal) {
                actionsHtml = `
                    <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 10px;">
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                            <label style="font-size: 11px; color: var(--text-muted);">Start (s): <input type="number" class="rq-start-input" value="${item.start_seconds}" style="width: 70px; padding: 3px 6px; font-size: 12px;"></label>
                            <label style="font-size: 11px; color: var(--text-muted);">End (s): <input type="number" class="rq-end-input" value="${item.end_seconds}" style="width: 70px; padding: 3px 6px; font-size: 12px;"></label>
                            <button class="btn btn-sm rq-approve-btn" style="background: rgba(16,185,129,0.15); color: #10B981; border: 1px solid rgba(16,185,129,0.3);"><i class="fa-solid fa-check"></i> Approve</button>
                            <button class="btn btn-outline btn-sm rq-reject-btn" style="color: #EF4444; border-color: rgba(239,68,68,0.3);"><i class="fa-solid fa-xmark"></i> Reject</button>
                            ${rematchBtnHtml}
                        </div>
                        ${rematchResultsContainer}
                    </div>
                `;
            } else {
                actionsHtml = `
                    <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 10px;">
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                            <input type="text" class="rq-name-input" value="${escapeHtml(item.new_subtopic_label || '')}" placeholder="New ${entityLabel.toLowerCase()} name" style="flex: 1; min-width: 160px; padding: 5px 8px; font-size: 12px;">
                            <button class="btn btn-sm rq-approve-new-btn" style="background: rgba(16,185,129,0.15); color: #10B981; border: 1px solid rgba(16,185,129,0.3);"><i class="fa-solid fa-plus"></i> Approve as New</button>
                        </div>
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                            <select class="rq-merge-select" style="flex: 1; min-width: 160px; padding: 5px 8px; font-size: 12px;">
                                <option value="">Loading existing ${entityLabel.toLowerCase()}s...</option>
                            </select>
                            <button class="btn btn-sm rq-merge-btn" style="background: rgba(99,102,241,0.15); color: #818CF8; border: 1px solid rgba(99,102,241,0.3);"><i class="fa-solid fa-code-merge"></i> Merge Into Existing</button>
                        </div>
                        <div>
                            <button class="btn btn-outline btn-sm rq-reject-btn" style="color: #EF4444; border-color: rgba(239,68,68,0.3);"><i class="fa-solid fa-xmark"></i> Reject</button>
                        </div>
                    </div>
                `;
            }
        } else {
            actionsHtml = `<div style="margin-top: 8px; font-size: 11px; color: var(--text-muted);">Reviewed ${item.reviewed_at ? new Date(item.reviewed_at).toLocaleString() : ''} (${item.status})</div>`;
        }

        const canSelect = isPending || item.status === 'approved';
        const checkboxHtml = canSelect
            ? `<input type="checkbox" class="rq-checkbox yt-rq-card-cb" data-item-id="${item.id}" ${selectedReviewQueueIds.has(item.id) ? 'checked' : ''} style="margin-right: 8px;">`
            : '';

        card.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; flex-wrap: wrap;">
                <div style="display: flex; align-items: flex-start; gap: 8px;">
                    ${checkboxHtml}
                    <div>
                        <div style="margin-bottom: 5px;">${levelBadge}</div>
                        ${parentTopicLine}
                        <span class="unmatched-ts-pill" onclick="window.jumpToTranscriptTimestamp(${item.start_seconds})" style="cursor: pointer;">
                            <i class="fa-regular fa-clock"></i> [${formatSecs(item.start_seconds)} &rarr; ${formatSecs(item.end_seconds)}]
                        </span>
                    </div>
                </div>
                <div style="display: flex; gap: 6px; flex-wrap: wrap;">${kindBadge}${lowConfBadge}</div>
            </div>
            ${bodyHtml}
            ${actionsHtml}
        `;

        if (canSelect) {
            // Checkbox event
            card.querySelector('.yt-rq-card-cb')?.addEventListener('change', (e) => {
                if (e.target.checked) selectedReviewQueueIds.add(item.id);
                else selectedReviewQueueIds.delete(item.id);
                updateBulkButtonsState();
            });
        }

        if (isPending) {
            card.querySelector('.rq-reject-btn')?.addEventListener('click', () => submitReviewDecision(item.id, { decision: 'reject' }, card));

            // Rematch via Summary Embedding handler
            const rematchBtn = card.querySelector('.rq-rematch-embedding-btn');
            const rematchResultsEl = card.querySelector('.rq-rematch-results');
            if (rematchBtn && rematchResultsEl) {
                rematchBtn.addEventListener('click', async () => {
                    const originalHtml = rematchBtn.innerHTML;
                    rematchBtn.disabled = true;
                    rematchBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Finding Candidates...`;
                    try {
                        const res = await fetch(`${API_BASE_URL}/api/youtube/agent-ingest/review-queue/${item.id}/rematch`, {
                            method: 'POST'
                        });
                        const data = await res.json();
                        if (!res.ok) throw new Error(data.detail || 'Rematch failed');

                        const candidates = data.candidates || [];
                        const candidatesListHtml = candidates.length === 0
                            ? `<div style="font-size: 11px; color: var(--text-muted);"><i class="fa-solid fa-circle-info"></i> No existing candidates found for this chapter.</div>`
                            : `
                                <div style="display: flex; flex-direction: column; gap: 6px;">
                                    ${candidates.map(c => `
                                        <div style="background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07); border-radius: 4px; padding: 6px 8px;">
                                            <div style="display: flex; justify-content: space-between; align-items: center; gap: 8px;">
                                                <div>
                                                    <strong style="color: #818CF8; font-size: 11px;">${escapeHtml(c.name || '')}</strong>
                                                    <span class="pill" style="font-size: 9px; padding: 1px 5px; background: rgba(99,102,241,0.15); color: #818CF8; margin-left: 4px;">${((c.similarity || 0) * 100).toFixed(0)}%</span>
                                                </div>
                                                <button type="button" class="btn btn-xs rq-use-match-btn" data-topic-id="${c.topic_id}" data-topic-name="${escapeHtml(c.name || '')}" data-subtopic-id="" data-subtopic-name="" style="background: rgba(99,102,241,0.15); color: #818CF8; border: 1px solid rgba(99,102,241,0.3); font-size: 10px; padding: 2px 7px;">
                                                    <i class="fa-solid fa-check"></i> Match Topic
                                                </button>
                                            </div>
                                            ${(c.subtopics && c.subtopics.length > 0) ? `
                                                <div style="margin-top: 4px; padding-left: 10px; border-left: 1px solid rgba(255,255,255,0.1); display: flex; flex-direction: column; gap: 3px;">
                                                    ${c.subtopics.map(sub => `
                                                        <div style="display: flex; justify-content: space-between; align-items: center; gap: 8px;">
                                                            <div style="font-size: 10px; color: var(--text-muted);">
                                                                <span>&bull; ${escapeHtml(sub.name || '')}</span>
                                                                <span style="opacity: 0.8; margin-left: 2px;">(${((sub.similarity || 0) * 100).toFixed(0)}%)</span>
                                                            </div>
                                                            <button type="button" class="btn btn-xs rq-use-match-btn" data-topic-id="${c.topic_id}" data-topic-name="${escapeHtml(c.name || '')}" data-subtopic-id="${sub.subtopic_id}" data-subtopic-name="${escapeHtml(sub.name || '')}" style="background: rgba(217,70,239,0.15); color: #E879F9; border: 1px solid rgba(217,70,239,0.3); font-size: 9px; padding: 1px 6px;">
                                                                <i class="fa-solid fa-check"></i> Match Subtopic
                                                            </button>
                                                        </div>
                                                    `).join('')}
                                                </div>
                                            ` : ''}
                                        </div>
                                    `).join('')}
                                </div>
                            `;

                        rematchResultsEl.style.display = 'flex';
                        rematchResultsEl.innerHTML = `
                            <div style="font-size: 11px; font-weight: 600; color: #C084FC; margin-bottom: 2px;">
                                <i class="fa-solid fa-wand-magic-sparkles"></i> Semantic Candidates from Summary Embedding:
                            </div>
                            ${candidatesListHtml}
                            <div class="rq-rematch-create-section" style="margin-top: 8px; padding-top: 8px; border-top: 1px dashed rgba(192,132,252,0.3); display: flex; flex-direction: column; gap: 6px;">
                                <div style="font-size: 11px; font-weight: 600; color: #C084FC;">
                                    <i class="fa-solid fa-circle-plus"></i> None of these fit? Create New:
                                </div>
                                
                                <!-- Option A: New subtopic under selected existing topic -->
                                <div class="rq-drawer-subtopic-under-topic-box" style="display: ${card.dataset.selectedTargetTopicId ? 'flex' : 'none'}; background: rgba(217,70,239,0.08); border: 1px solid rgba(217,70,239,0.25); border-radius: 4px; padding: 6px 8px; flex-direction: column; gap: 4px;">
                                    <div style="font-size: 10px; color: #E879F9;">Create new subtopic under <strong class="rq-drawer-selected-topic-name">${escapeHtml(card.dataset.selectedTargetTopicName || '')}</strong>:</div>
                                    <div style="display: flex; gap: 6px; align-items: center;">
                                        <input type="text" class="rq-drawer-subtopic-only-input" placeholder="New subtopic name" style="flex: 1; padding: 4px 6px; font-size: 11px;">
                                        <button type="button" class="btn btn-xs rq-drawer-create-subtopic-btn" style="background: rgba(217,70,239,0.2); color: #E879F9; border: 1px solid rgba(217,70,239,0.4); font-size: 10px; padding: 3px 8px; white-space: nowrap;">
                                            <i class="fa-solid fa-plus"></i> Add Subtopic
                                        </button>
                                    </div>
                                </div>

                                <!-- Option B: Full new topic + subtopic -->
                                <div style="background: rgba(168,85,247,0.08); border: 1px solid rgba(168,85,247,0.25); border-radius: 4px; padding: 6px 8px; display: flex; flex-direction: column; gap: 4px;">
                                    <div style="font-size: 10px; color: #C084FC;">Create new Topic + Subtopic:</div>
                                    <div style="display: flex; gap: 6px; align-items: center; flex-wrap: wrap;">
                                        <input type="text" class="rq-drawer-new-topic-input" value="${escapeHtml(item.new_subtopic_label || '')}" placeholder="New topic name" style="flex: 1; min-width: 120px; padding: 4px 6px; font-size: 11px;">
                                        <input type="text" class="rq-drawer-new-subtopic-input" placeholder="New subtopic name" style="flex: 1; min-width: 120px; padding: 4px 6px; font-size: 11px;">
                                        <button type="button" class="btn btn-xs rq-drawer-create-both-btn" style="background: rgba(16,185,129,0.2); color: #10B981; border: 1px solid rgba(16,185,129,0.4); font-size: 10px; padding: 3px 8px; white-space: nowrap;">
                                            <i class="fa-solid fa-plus"></i> Create Topic + Subtopic
                                        </button>
                                    </div>
                                </div>
                            </div>
                        `;

                        // Attach click handlers to "Use this match" buttons
                        rematchResultsEl.querySelectorAll('.rq-use-match-btn').forEach(btn => {
                            btn.addEventListener('click', (ev) => {
                                ev.preventDefault();
                                const tId = btn.dataset.topicId;
                                const tName = btn.dataset.topicName;
                                const sId = btn.dataset.subtopicId;
                                const sName = btn.dataset.subtopicName;

                                card.dataset.selectedTargetTopicId = tId;
                                card.dataset.selectedTargetTopicName = tName;
                                card.dataset.selectedTargetSubtopicId = sId || '';

                                // Update visual feedback on card
                                let selectionBadge = card.querySelector('.rq-selected-match-pill');
                                if (!selectionBadge) {
                                    selectionBadge = document.createElement('span');
                                    selectionBadge.className = 'pill rq-selected-match-pill';
                                    selectionBadge.style.cssText = 'background: rgba(16,185,129,0.2); color: #10B981; border: 1px solid #10B981; font-size: 10px; padding: 2px 8px; margin-left: 6px;';
                                    card.querySelector('.unmatched-ts-pill')?.insertAdjacentElement('afterend', selectionBadge);
                                }
                                selectionBadge.innerHTML = `<i class="fa-solid fa-circle-check"></i> Selected: <b>${escapeHtml(tName)}</b>${sName ? ` &rarr; <b>${escapeHtml(sName)}</b>` : ''}`;

                                // Update drawer subtopic box visibility
                                const subtopicBox = rematchResultsEl.querySelector('.rq-drawer-subtopic-under-topic-box');
                                const topicLabel = rematchResultsEl.querySelector('.rq-drawer-selected-topic-name');
                                if (subtopicBox && topicLabel) {
                                    subtopicBox.style.display = 'flex';
                                    topicLabel.textContent = tName;
                                }

                                // Highlight active button
                                rematchResultsEl.querySelectorAll('.rq-use-match-btn').forEach(b => b.style.outline = 'none');
                                btn.style.outline = '2px solid #10B981';

                                showToast(`Selected match: "${tName}${sName ? ' > ' + sName : ''}". Click Approve or Create to commit.`, 'success');
                            });
                        });

                        // Attach handler for drawer option A: new subtopic under selected topic
                        rematchResultsEl.querySelector('.rq-drawer-create-subtopic-btn')?.addEventListener('click', () => {
                            const targetTopicId = card.dataset.selectedTargetTopicId || item.matched_topic_id;
                            const subName = rematchResultsEl.querySelector('.rq-drawer-subtopic-only-input')?.value.trim();
                            if (!targetTopicId) {
                                showToast('Please click "Match Topic" on an existing topic candidate first.', 'warning');
                                return;
                            }
                            if (!subName) {
                                showToast('Please enter a subtopic name.', 'warning');
                                return;
                            }
                            const startVal = parseInt(card.querySelector('.rq-start-input')?.value, 10);
                            const endVal = parseInt(card.querySelector('.rq-end-input')?.value, 10);
                            const payload = {
                                decision: 'approve',
                                target_topic_id: targetTopicId,
                                proposed_subtopic_name: subName,
                                start_seconds: isNaN(startVal) ? undefined : startVal,
                                end_seconds: isNaN(endVal) ? undefined : endVal
                            };
                            submitReviewDecision(item.id, payload, card);
                        });

                        // Attach handler for drawer option B: create full new topic + subtopic
                        rematchResultsEl.querySelector('.rq-drawer-create-both-btn')?.addEventListener('click', () => {
                            const topicName = rematchResultsEl.querySelector('.rq-drawer-new-topic-input')?.value.trim();
                            const subtopicName = rematchResultsEl.querySelector('.rq-drawer-new-subtopic-input')?.value.trim();
                            if (!topicName) {
                                showToast('Please enter a topic name.', 'warning');
                                return;
                            }
                            const startVal = parseInt(card.querySelector('.rq-start-input')?.value, 10);
                            const endVal = parseInt(card.querySelector('.rq-end-input')?.value, 10);
                            const payload = {
                                decision: 'approve',
                                proposed_name: topicName,
                                proposed_subtopic_name: subtopicName || topicName,
                                start_seconds: isNaN(startVal) ? undefined : startVal,
                                end_seconds: isNaN(endVal) ? undefined : endVal
                            };
                            submitReviewDecision(item.id, payload, card);
                        });
                    } catch (err) {
                        console.error('Rematch error:', err);
                        showToast(`Re-match failed: ${err.message}`, 'error');
                    } finally {
                        rematchBtn.disabled = false;
                        rematchBtn.innerHTML = originalHtml;
                    }
                });
            }

            // Card button handlers
            card.querySelectorAll('.rq-approve-new-topic-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    const topicName = card.querySelector('.rq-new-topic-name-input')?.value.trim();
                    const subtopicName = card.querySelector('.rq-new-subtopic-name-input')?.value.trim();
                    const startVal = parseInt(card.querySelector('.rq-start-input')?.value, 10);
                    const endVal = parseInt(card.querySelector('.rq-end-input')?.value, 10);
                    const payload = {
                        decision: 'approve',
                        start_seconds: isNaN(startVal) ? undefined : startVal,
                        end_seconds: isNaN(endVal) ? undefined : endVal
                    };
                    if (card.dataset.selectedTargetTopicId) {
                        payload.target_topic_id = card.dataset.selectedTargetTopicId;
                        if (card.dataset.selectedTargetSubtopicId) {
                            payload.target_subtopic_id = card.dataset.selectedTargetSubtopicId;
                        }
                    } else {
                        if (!topicName) { showToast('Please enter a topic name before approving.', 'warning'); return; }
                        payload.proposed_name = topicName;
                        payload.proposed_subtopic_name = subtopicName || topicName;
                    }
                    submitReviewDecision(item.id, payload, card);
                });
            });

            card.querySelector('.rq-approve-btn')?.addEventListener('click', () => {
                const startVal = parseInt(card.querySelector('.rq-start-input')?.value, 10);
                const endVal = parseInt(card.querySelector('.rq-end-input')?.value, 10);
                const payload = {
                    decision: 'approve',
                    start_seconds: isNaN(startVal) ? undefined : startVal,
                    end_seconds: isNaN(endVal) ? undefined : endVal
                };
                if (card.dataset.selectedTargetTopicId) {
                    payload.target_topic_id = card.dataset.selectedTargetTopicId;
                }
                if (card.dataset.selectedTargetSubtopicId) {
                    payload.target_subtopic_id = card.dataset.selectedTargetSubtopicId;
                }
                submitReviewDecision(item.id, payload, card);
            });

            card.querySelector('.rq-approve-new-btn')?.addEventListener('click', () => {
                const name = card.querySelector('.rq-name-input')?.value.trim();
                if (!name) { showToast('Please enter a name before approving as new.', 'warning'); return; }
                submitReviewDecision(item.id, { decision: 'approve', proposed_name: name }, card);
            });

            card.querySelector('.rq-merge-btn')?.addEventListener('click', () => {
                const selectEl = card.querySelector('.rq-merge-select');
                const targetId = selectEl?.value;
                if (!targetId) { showToast('Please select an existing item to merge into.', 'warning'); return; }
                const payload = { decision: 'approve' };
                if (item.entity_type === 'topic') payload.target_topic_id = targetId;
                else payload.target_subtopic_id = targetId;
                submitReviewDecision(item.id, payload, card);
            });
            populateMergeDropdown(card, item);
        }

        return card;
    }

    async function populateMergeDropdown(card, item) {
        const selectEl = card.querySelector('.rq-merge-select');
        if (!selectEl) return;
        try {
            let options = [];
            if (item.entity_type === 'topic') {
                options = currentChapterTopics || [];
            } else if (item.parent_topic_id) {
                const res = await fetch(`${API_BASE_URL}/api/supabase/subtopics?topic_id=${item.parent_topic_id}`);
                const json = await res.json();
                options = (json.status === 'success' && Array.isArray(json.data)) ? json.data : [];
            }
            const preselect = item.matched_topic_id || item.matched_subtopic_id || '';
            selectEl.innerHTML = `<option value="">Select existing ${item.entity_type}...</option>` +
                options.map(o => `<option value="${o.id}" ${o.id === preselect ? 'selected' : ''}>${escapeHtml(o.name)}</option>`).join('');
        } catch (err) {
            console.error('Failed to load merge dropdown options:', err);
            selectEl.innerHTML = '<option value="">Failed to load options</option>';
        }
    }

    async function submitReviewDecision(itemId, payload, cardEl) {
        try {
            const res = await fetch(`${API_BASE_URL}/api/youtube/review-queue/${itemId}/decision`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Failed to apply decision.');

            showToast(payload.decision === 'reject' ? 'Item rejected.' : 'Approved and committed successfully.', 'success');
            cardEl.style.opacity = '0.4';
            cardEl.style.pointerEvents = 'none';
            selectedReviewQueueIds.delete(itemId);
            updateBulkButtonsState();
            setTimeout(() => loadReviewQueue(), 400);
        } catch (err) {
            console.error('Review decision error:', err);
            showToast(`Failed to apply decision: ${err.message}`, 'error');
        }
    }

    // Load the review queue whenever Layer 1 or Layer 2 localization completes for the current chapter/video
    window.addEventListener('yt-localization-complete', loadReviewQueue);
}


// Global helper to scroll and highlight snippet in transcript list
window.jumpToTranscriptTimestamp = function(seconds) {
    const resultsCard = document.getElementById('yt-results-card');
    if (resultsCard) resultsCard.style.display = 'block';

    const rows = document.querySelectorAll('#yt-transcript-list .transcript-row');
    if (!rows || rows.length === 0) return;

    let targetRow = null;
    let minDiff = Infinity;

    rows.forEach(row => {
        row.classList.remove('active');
        const start = parseFloat(row.getAttribute('data-start') || '0');
        const diff = Math.abs(start - seconds);
        if (diff < minDiff) {
            minDiff = diff;
            targetRow = row;
        }
    });

    if (targetRow) {
        targetRow.classList.add('active');
        targetRow.scrollIntoView({ behavior: 'smooth', block: 'center' });
        // Flash animation
        targetRow.style.transition = 'background-color 0.3s ease';
        targetRow.style.backgroundColor = 'rgba(99, 102, 241, 0.35)';
        setTimeout(() => {
            targetRow.style.backgroundColor = '';
        }, 2000);
    }
};

// ================================================
// EMBEDDING STUDIO (pgvector Textbook Embeddings)
// ================================================
let embeddingStudioInitialized = false;

function initEmbeddingStudio() {
    if (embeddingStudioInitialized) return;
    embeddingStudioInitialized = true;
    initTerraPanel();

    const boardSel = document.getElementById('emb-board-sel');
    const classSel = document.getElementById('emb-class-sel');
    const subjectSel = document.getElementById('emb-subject-sel');
    const chapterSel = document.getElementById('emb-chapter-sel');
    const textbookUrlInput = document.getElementById('emb-textbook-url');
    const openaiKeyInput = document.getElementById('emb-openai-key-input');
    const refreshBtn = document.getElementById('emb-refresh-btn');
    const reembedBtn = document.getElementById('emb-reembed-btn');
    const startBtn = document.getElementById('emb-start-btn');
    const startBtnText = document.getElementById('emb-start-btn-text');
    const deleteChunksBtn = document.getElementById('emb-delete-chunks-btn');

    const metaCard = document.getElementById('emb-chapter-meta-card');
    const statusDot = document.getElementById('emb-chapter-status-dot');
    const statusTitle = document.getElementById('emb-chapter-status-title');
    const statusDesc = document.getElementById('emb-chapter-status-desc');
    const chunkBadge = document.getElementById('emb-chunk-count-badge');

    const progressCard = document.getElementById('emb-progress-card');
    const spinnerIcon = document.getElementById('emb-spinner-icon');
    const progressSubtitle = document.getElementById('emb-progress-subtitle');
    const stageBadge = document.getElementById('emb-stage-badge');
    const progressLabel = document.getElementById('emb-progress-label');
    const progressPercent = document.getElementById('emb-progress-percent');
    const progressBarFill = document.getElementById('emb-progress-bar-fill');
    const logConsole = document.getElementById('emb-log-console');
    const clearLogsBtn = document.getElementById('emb-clear-logs-btn');

    let currentChapterMeta = null;
    let activePollInterval = null;
    let activeJobId = null;

    // Load cached OpenAI API Key
    const cachedOpenAiKey = localStorage.getItem('openai_api_key');
    if (cachedOpenAiKey && openaiKeyInput) {
        openaiKeyInput.value = cachedOpenAiKey;
    }
    openaiKeyInput?.addEventListener('input', () => {
        const val = openaiKeyInput.value.trim();
        if (val) localStorage.setItem('openai_api_key', val);
        else localStorage.removeItem('openai_api_key');
    });

    // Clear logs button
    clearLogsBtn?.addEventListener('click', () => {
        if (logConsole) {
            logConsole.innerHTML = '<div style="color: var(--text-muted); font-style: italic;">Logs cleared.</div>';
        }
    });

    // Load initial boards
    loadEmbBoards();

    async function loadEmbBoards() {
        if (!boardSel) return;
        boardSel.innerHTML = '<option value="">Loading boards...</option>';
        await fetchSupabaseData('/api/supabase/boards', 'emb-board-sel', 'Select Board / Branch');
    }

    boardSel?.addEventListener('change', async () => {
        const boardId = boardSel.value;
        resetChapterSelection();
        if (!boardId) {
            classSel.innerHTML = '<option value="">Select Board first</option>';
            classSel.disabled = true;
            subjectSel.innerHTML = '<option value="">Select Class first</option>';
            subjectSel.disabled = true;
            chapterSel.innerHTML = '<option value="">Select Subject first</option>';
            chapterSel.disabled = true;
            return;
        }
        classSel.disabled = false;
        await fetchSupabaseData('/api/supabase/classes', 'emb-class-sel', 'Select Class');
    });

    classSel?.addEventListener('change', async () => {
        const boardId = boardSel?.value;
        const classId = classSel?.value;
        resetChapterSelection();
        if (!boardId || !classId) {
            subjectSel.innerHTML = '<option value="">Select Board & Class first</option>';
            subjectSel.disabled = true;
            chapterSel.innerHTML = '<option value="">Select Subject first</option>';
            chapterSel.disabled = true;
            return;
        }
        subjectSel.disabled = false;
        await fetchSupabaseData(`/api/supabase/subjects?board_id=${boardId}&class_id=${classId}`, 'emb-subject-sel', 'Select Subject');
    });

    subjectSel?.addEventListener('change', async () => {
        const subjectId = subjectSel?.value;
        resetChapterSelection();
        if (!subjectId) {
            chapterSel.innerHTML = '<option value="">Select Subject first</option>';
            chapterSel.disabled = true;
            return;
        }
        chapterSel.disabled = false;
        await fetchSupabaseData(`/api/supabase/chapters?subject_id=${subjectId}`, 'emb-chapter-sel', 'Select Chapter');
    });

    chapterSel?.addEventListener('change', async () => {
        const chapterId = chapterSel?.value;
        if (!chapterId) {
            resetChapterSelection();
            return;
        }
        await inspectChapter(chapterId);
    });

    refreshBtn?.addEventListener('click', async () => {
        const chapterId = chapterSel?.value;
        if (chapterId) {
            await inspectChapter(chapterId);
        }
    });

    function resetChapterSelection() {
        currentChapterMeta = null;
        if (metaCard) metaCard.style.display = 'none';
        if (textbookUrlInput) textbookUrlInput.value = '';
        if (startBtn) {
            startBtn.disabled = true;
            if (startBtnText) startBtnText.textContent = 'Embed Textbook';
        }
        if (reembedBtn) reembedBtn.style.display = 'none';
        if (deleteChunksBtn) deleteChunksBtn.style.display = 'none';
        if (refreshBtn) refreshBtn.disabled = true;
    }

    async function inspectChapter(chapterId) {
        if (!chapterId) return;
        if (metaCard) metaCard.style.display = 'block';
        if (statusDot) statusDot.style.background = '#94A3B8';
        if (statusTitle) statusTitle.textContent = 'Checking pgvector status...';
        if (statusDesc) statusDesc.textContent = 'Querying Supabase public.textbook_chunks...';
        if (chunkBadge) chunkBadge.textContent = '...';
        if (startBtn) startBtn.disabled = true;
        if (refreshBtn) refreshBtn.disabled = true;

        try {
            const res = await fetch(`${API_BASE_URL}/api/embedding/textbook/chapter/${chapterId}`);
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Failed to fetch chapter embedding status');

            currentChapterMeta = data;
            const chunksCount = data.chunks_count || 0;
            const hasUrl = Boolean(data.textbook_url);

            if (textbookUrlInput && data.textbook_url) {
                textbookUrlInput.value = data.textbook_url;
            }

            if (chunksCount > 0) {
                if (statusDot) statusDot.style.background = '#10B981';
                if (statusTitle) statusTitle.textContent = `Embedded (${chunksCount} chunks in pgvector)`;
                if (statusDesc) {
                    statusDesc.textContent = `Model: ${data.embedding_model || 'text-embedding-3-small'} • Dim: ${data.embedding_dimensions || 1536} • Chapter: ${data.chapter_name || chapterId}`;
                }
                if (chunkBadge) {
                    chunkBadge.textContent = `${chunksCount} Chunks`;
                    chunkBadge.style.color = '#10B981';
                    chunkBadge.style.background = 'rgba(16, 185, 129, 0.15)';
                    chunkBadge.style.borderColor = 'rgba(16, 185, 129, 0.3)';
                }
                if (reembedBtn) reembedBtn.style.display = 'inline-flex';
                if (deleteChunksBtn) deleteChunksBtn.style.display = 'inline-flex';
                if (startBtnText) startBtnText.textContent = 'Embed Textbook (Append)';
            } else {
                if (statusDot) statusDot.style.background = '#F59E0B';
                if (statusTitle) statusTitle.textContent = 'Not Embedded Yet';
                if (statusDesc) {
                    statusDesc.textContent = hasUrl 
                        ? `Textbook URL configured. Ready for chunking and embedding.` 
                        : `No textbook URL configured on chapter. Enter URL below to embed.`;
                }
                if (chunkBadge) {
                    chunkBadge.textContent = '0 Chunks';
                    chunkBadge.style.color = '#F59E0B';
                    chunkBadge.style.background = 'rgba(245, 158, 11, 0.15)';
                    chunkBadge.style.borderColor = 'rgba(245, 158, 11, 0.3)';
                }
                if (reembedBtn) reembedBtn.style.display = 'none';
                if (deleteChunksBtn) deleteChunksBtn.style.display = 'none';
                if (startBtnText) startBtnText.textContent = 'Embed Textbook';
            }

            if (startBtn) startBtn.disabled = false;
            if (refreshBtn) refreshBtn.disabled = false;
        } catch (err) {
            console.error('Error fetching chapter status:', err);
            if (statusDot) statusDot.style.background = '#EF4444';
            if (statusTitle) statusTitle.textContent = 'Status Check Failed';
            if (statusDesc) statusDesc.textContent = err.message;
            if (startBtn) startBtn.disabled = false;
            if (refreshBtn) refreshBtn.disabled = false;
            showToast(`Chapter status check failed: ${err.message}`, 'danger');
        }
    }

    // Delete chunks handler
    deleteChunksBtn?.addEventListener('click', async () => {
        const chapterId = chapterSel?.value;
        if (!chapterId) return;

        const count = currentChapterMeta?.chunks_count || 0;
        const confirmed = confirm(`Are you sure you want to delete all ${count} pgvector chunks for this chapter? This action cannot be undone.`);
        if (!confirmed) return;

        deleteChunksBtn.disabled = true;
        try {
            const res = await fetch(`${API_BASE_URL}/api/embedding/textbook/chapter/${chapterId}`, {
                method: 'DELETE'
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Failed to delete chunks');

            showToast(`Deleted ${data.deleted_count || 0} chunks from Supabase pgvector.`, 'success');
            await inspectChapter(chapterId);
        } catch (err) {
            console.error('Delete chunks error:', err);
            showToast(`Failed to delete chunks: ${err.message}`, 'danger');
        } finally {
            deleteChunksBtn.disabled = false;
        }
    });

    // Start Embedding & Force Re-embed button listeners
    startBtn?.addEventListener('click', () => triggerEmbedding(false));
    reembedBtn?.addEventListener('click', () => triggerEmbedding(true));

    async function triggerEmbedding(isForce) {
        const chapterId = chapterSel?.value;
        if (!chapterId) {
            showToast('Please select a target chapter first.', 'warning');
            return;
        }

        const textbookUrl = textbookUrlInput?.value.trim();
        if (!textbookUrl) {
            showToast('Please enter a valid Textbook PDF URL / Drive link.', 'warning');
            textbookUrlInput?.focus();
            return;
        }

        const chunksCount = currentChapterMeta?.chunks_count || 0;
        if (chunksCount > 0 && !isForce) {
            const proceed = confirm(`This chapter already has ${chunksCount} chunks in Supabase.\n\nClick OK to Force Re-embed (generate new embeddings and safely replace old chunks), or Cancel.`);
            if (!proceed) return;
            isForce = true;
        }

        const openAiKey = openaiKeyInput?.value.trim() || undefined;

        // UI updates for starting
        if (startBtn) startBtn.disabled = true;
        if (reembedBtn) reembedBtn.disabled = true;
        if (deleteChunksBtn) deleteChunksBtn.disabled = true;
        if (refreshBtn) refreshBtn.disabled = true;

        if (progressCard) progressCard.style.display = 'block';
        if (spinnerIcon) spinnerIcon.className = 'fa-solid fa-circle-notch fa-spin';
        if (spinnerIcon) spinnerIcon.style.color = '#10B981';
        if (stageBadge) {
            stageBadge.textContent = 'STARTING';
            stageBadge.style.background = 'rgba(99, 102, 241, 0.15)';
            stageBadge.style.color = '#818CF8';
            stageBadge.style.borderColor = 'rgba(99, 102, 241, 0.3)';
        }
        if (progressLabel) progressLabel.textContent = 'Submitting job to server...';
        if (progressPercent) progressPercent.textContent = '0%';
        if (progressBarFill) progressBarFill.style.width = '2%';
        if (progressSubtitle) progressSubtitle.textContent = `Target Chapter: ${currentChapterMeta?.chapter_name || chapterId}`;

        if (logConsole) {
            logConsole.innerHTML = `<div>[${new Date().toLocaleTimeString()}] Submitting embedding job (force_reembed=${isForce})...</div>`;
        }

        try {
            const payload = {
                chapter_id: chapterId,
                textbook_url: textbookUrl,
                force_reembed: isForce,
                api_key: openAiKey || null
            };

            const res = await fetch(`${API_BASE_URL}/api/embedding/textbook/start`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || 'Failed to start embedding job');
            }

            if (data.status === 'already_embedded') {
                showToast(`Chapter already embedded (${data.chunks_count} chunks). Use Force Re-embed to overwrite.`, 'info');
                if (progressCard) progressCard.style.display = 'none';
                if (startBtn) startBtn.disabled = false;
                if (reembedBtn) reembedBtn.disabled = false;
                if (deleteChunksBtn) deleteChunksBtn.disabled = false;
                if (refreshBtn) refreshBtn.disabled = false;
                return;
            }

            activeJobId = data.job_id;
            showToast(`Embedding job started in background (Job ID: ${activeJobId.slice(0, 8)}...)`, 'info');

            // Begin polling status
            startPollingStatus(activeJobId, chapterId);

        } catch (err) {
            console.error('Trigger embedding error:', err);
            showToast(`Failed to start embedding job: ${err.message}`, 'danger');
            if (stageBadge) {
                stageBadge.textContent = 'FAILED';
                stageBadge.style.background = 'rgba(239, 68, 68, 0.15)';
                stageBadge.style.color = '#EF4444';
                stageBadge.style.borderColor = 'rgba(239, 68, 68, 0.3)';
            }
            if (spinnerIcon) spinnerIcon.className = 'fa-solid fa-circle-xmark';
            if (spinnerIcon) spinnerIcon.style.color = '#EF4444';
            if (progressLabel) progressLabel.textContent = `Error: ${err.message}`;

            if (startBtn) startBtn.disabled = false;
            if (reembedBtn) reembedBtn.disabled = false;
            if (deleteChunksBtn) deleteChunksBtn.disabled = false;
            if (refreshBtn) refreshBtn.disabled = false;
        }
    }

    function startPollingStatus(jobId, chapterId) {
        if (activePollInterval) {
            clearInterval(activePollInterval);
        }

        activePollInterval = setInterval(async () => {
            try {
                const res = await fetch(`${API_BASE_URL}/api/embedding/textbook/status/${jobId}`);
                const data = await res.json();

                if (!res.ok) {
                    console.error('Status check error:', data);
                    return;
                }

                // Update Progress UI
                const pct = data.progress_pct || 0;
                if (progressBarFill) progressBarFill.style.width = `${Math.min(100, Math.max(0, pct))}%`;
                if (progressPercent) progressPercent.textContent = `${pct}%`;
                if (progressLabel) progressLabel.textContent = data.status_message || data.stage;

                const stageUpper = (data.stage || '').toUpperCase();
                if (stageBadge) {
                    stageBadge.textContent = stageUpper;
                    if (stageUpper === 'COMPLETED') {
                        stageBadge.style.background = 'rgba(16, 185, 129, 0.15)';
                        stageBadge.style.color = '#10B981';
                        stageBadge.style.borderColor = 'rgba(16, 185, 129, 0.3)';
                    } else if (stageUpper === 'FAILED') {
                        stageBadge.style.background = 'rgba(239, 68, 68, 0.15)';
                        stageBadge.style.color = '#EF4444';
                        stageBadge.style.borderColor = 'rgba(239, 68, 68, 0.3)';
                    } else {
                        stageBadge.style.background = 'rgba(99, 102, 241, 0.15)';
                        stageBadge.style.color = '#818CF8';
                        stageBadge.style.borderColor = 'rgba(99, 102, 241, 0.3)';
                    }
                }

                // Render Logs
                if (logConsole && Array.isArray(data.logs) && data.logs.length > 0) {
                    logConsole.innerHTML = data.logs.map(line => `<div>${escapeHtml(line)}</div>`).join('');
                    logConsole.scrollTop = logConsole.scrollHeight;
                }

                // Handle Terminal States
                if (data.stage === 'completed') {
                    clearInterval(activePollInterval);
                    activePollInterval = null;
                    if (spinnerIcon) {
                        spinnerIcon.className = 'fa-solid fa-circle-check';
                        spinnerIcon.style.color = '#10B981';
                    }
                    if (progressBarFill) progressBarFill.style.width = '100%';
                    if (progressPercent) progressPercent.textContent = '100%';

                    const storedCount = data.chunks_stored || data.chunks_count || 0;
                    showToast(`Textbook embedding completed! Stored ${storedCount} chunks in Supabase pgvector.`, 'success', 8000);

                    // Re-enable controls and refresh chapter metadata
                    if (startBtn) startBtn.disabled = false;
                    if (reembedBtn) reembedBtn.disabled = false;
                    if (deleteChunksBtn) deleteChunksBtn.disabled = false;
                    if (refreshBtn) refreshBtn.disabled = false;

                    await inspectChapter(chapterId);

                } else if (data.stage === 'failed') {
                    clearInterval(activePollInterval);
                    activePollInterval = null;
                    if (spinnerIcon) {
                        spinnerIcon.className = 'fa-solid fa-circle-xmark';
                        spinnerIcon.style.color = '#EF4444';
                    }
                    showToast(`Textbook embedding failed: ${data.error_message || 'Unknown error'}`, 'danger', 10000);

                    if (startBtn) startBtn.disabled = false;
                    if (reembedBtn) reembedBtn.disabled = false;
                    if (deleteChunksBtn) deleteChunksBtn.disabled = false;
                    if (refreshBtn) refreshBtn.disabled = false;

                    await inspectChapter(chapterId);
                }

            } catch (err) {
                console.error('Polling status network error:', err);
            }
        }, 1500);
    }

    // ----------------------------------------------------
    // Questions Table Embedding Backfill Logic (Phase 2)
    // ----------------------------------------------------
    const qStatTotal = document.getElementById('qemb-stat-total');
    const qStatEmbedded = document.getElementById('qemb-stat-embedded');
    const qStatNull = document.getElementById('qemb-stat-null');
    const qStatCoverage = document.getElementById('qemb-stat-coverage');
    const qRefreshStatsBtn = document.getElementById('qemb-refresh-stats-btn');
    const qStartBtn = document.getElementById('qemb-start-btn');
    const qStartBtnText = document.getElementById('qemb-start-btn-text');
    const qStartBtnIcon = document.getElementById('qemb-start-btn-icon');

    const qProgressCard = document.getElementById('qemb-progress-card');
    const qSpinnerIcon = document.getElementById('qemb-spinner-icon');
    const qStageBadge = document.getElementById('qemb-stage-badge');
    const qProgressSubtitle = document.getElementById('qemb-progress-subtitle');
    const qProgressLabel = document.getElementById('qemb-progress-label');
    const qProgressPercent = document.getElementById('qemb-progress-percent');
    const qProgressBarFill = document.getElementById('qemb-progress-bar-fill');
    const qLogConsole = document.getElementById('qemb-log-console');
    const qClearLogsBtn = document.getElementById('qemb-clear-logs-btn');

    let activeQuestionsJobId = null;
    let activeQuestionsPollInterval = null;
    let cachedQuestionsStats = null;

    qClearLogsBtn?.addEventListener('click', () => {
        if (qLogConsole) {
            qLogConsole.innerHTML = '<div style="color: var(--text-muted); font-style: italic;">Logs cleared.</div>';
        }
    });

    qRefreshStatsBtn?.addEventListener('click', () => loadQuestionsStats());
    loadQuestionsStats();

    async function loadQuestionsStats() {
        try {
            const res = await fetch(`${API_BASE_URL}/api/embedding/questions/stats`);
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Failed to fetch question embedding stats');

            cachedQuestionsStats = data;
            const total = data.total_questions || 0;
            const embedded = data.embedded_count || 0;
            const nullCount = data.null_embedding_count || 0;
            const pct = total > 0 ? ((embedded / total) * 100).toFixed(1) : '0.0';

            if (qStatTotal) qStatTotal.textContent = total.toLocaleString();
            if (qStatEmbedded) qStatEmbedded.textContent = embedded.toLocaleString();
            if (qStatNull) qStatNull.textContent = nullCount.toLocaleString();
            if (qStatCoverage) qStatCoverage.textContent = `${pct}%`;

            if (data.is_backfill_running) {
                if (qStartBtn) qStartBtn.disabled = true;
                if (qStartBtnText) qStartBtnText.textContent = 'Backfill Running...';
                if (qProgressCard) qProgressCard.style.display = 'block';
            } else if (nullCount === 0 && total > 0) {
                if (qStartBtn) qStartBtn.disabled = true;
                if (qStartBtnText) qStartBtnText.textContent = 'All Questions Embedded';
            } else {
                if (qStartBtn) qStartBtn.disabled = false;
                if (qStartBtnText) qStartBtnText.textContent = `Start Questions Backfill (${nullCount})`;
            }
        } catch (err) {
            console.error('Error loading questions stats:', err);
            if (qStatTotal) qStatTotal.textContent = 'Error';
            if (qStatEmbedded) qStatEmbedded.textContent = 'Error';
            if (qStatNull) qStatNull.textContent = 'Error';
            if (qStatCoverage) qStatCoverage.textContent = 'Error';
        }
    }

    qStartBtn?.addEventListener('click', async () => {
        const nullCount = cachedQuestionsStats?.null_embedding_count || 0;
        if (nullCount === 0) {
            showToast('All questions in database are already embedded in pgvector!', 'info');
            return;
        }

        const openAiKey = openaiKeyInput?.value.trim() || undefined;
        const confirmMsg = `Start embedding backfill for ${nullCount} questions in Supabase public.questions?\n\nThis will compute 1536d embeddings via OpenAI text-embedding-3-small and update the table in batches of 50.`;
        if (!confirm(confirmMsg)) return;

        if (qStartBtn) qStartBtn.disabled = true;
        if (qStartBtnText) qStartBtnText.textContent = 'Starting Backfill...';
        if (qProgressCard) qProgressCard.style.display = 'block';
        if (qSpinnerIcon) qSpinnerIcon.className = 'fa-solid fa-circle-notch fa-spin';
        if (qSpinnerIcon) qSpinnerIcon.style.color = '#06B6D4';
        if (qStageBadge) {
            qStageBadge.textContent = 'STARTING';
            qStageBadge.style.background = 'rgba(6, 182, 212, 0.15)';
            qStageBadge.style.color = '#06B6D4';
        }
        if (qProgressLabel) qProgressLabel.textContent = 'Submitting backfill request...';
        if (qProgressPercent) qProgressPercent.textContent = '0%';
        if (qProgressBarFill) qProgressBarFill.style.width = '2%';
        if (qLogConsole) {
            qLogConsole.innerHTML = `<div>[${new Date().toLocaleTimeString()}] Submitting backfill job for ${nullCount} questions...</div>`;
        }

        try {
            const payload = {
                batch_size: 50,
                api_key: openAiKey || null
            };

            const res = await fetch(`${API_BASE_URL}/api/embedding/questions/backfill/start`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();

            if (!res.ok) {
                if (res.status === 409) {
                    showToast('Question embedding backfill is already running.', 'warning');
                } else {
                    throw new Error(data.detail || 'Failed to start question backfill');
                }
                return;
            }

            if (data.status === 'already_completed') {
                showToast('All questions in Supabase already have embeddings!', 'info');
                if (qProgressCard) qProgressCard.style.display = 'none';
                await loadQuestionsStats();
                return;
            }

            activeQuestionsJobId = data.job_id;
            showToast(`Question backfill job started in background (${data.total_to_process} questions)`, 'info');

            // Begin polling status
            startPollingQuestionsBackfill(activeQuestionsJobId);

        } catch (err) {
            console.error('Start questions backfill error:', err);
            showToast(`Failed to start backfill: ${err.message}`, 'danger');
            if (qStageBadge) {
                qStageBadge.textContent = 'FAILED';
                qStageBadge.style.background = 'rgba(239, 68, 68, 0.15)';
                qStageBadge.style.color = '#EF4444';
            }
            if (qSpinnerIcon) {
                qSpinnerIcon.className = 'fa-solid fa-circle-xmark';
                qSpinnerIcon.style.color = '#EF4444';
            }
            if (qProgressLabel) qProgressLabel.textContent = `Error: ${err.message}`;
            if (qStartBtn) qStartBtn.disabled = false;
            if (qStartBtnText) qStartBtnText.textContent = 'Start Questions Backfill';
        }
    });

    function startPollingQuestionsBackfill(jobId) {
        if (activeQuestionsPollInterval) {
            clearInterval(activeQuestionsPollInterval);
        }

        activeQuestionsPollInterval = setInterval(async () => {
            try {
                const res = await fetch(`${API_BASE_URL}/api/embedding/questions/backfill/status/${jobId}`);
                const data = await res.json();

                if (!res.ok) {
                    console.error('Questions backfill status check error:', data);
                    return;
                }

                // Update Progress UI
                const pct = data.progress_pct || 0;
                if (qProgressBarFill) qProgressBarFill.style.width = `${Math.min(100, Math.max(0, pct))}%`;
                if (qProgressPercent) qProgressPercent.textContent = `${pct}%`;
                if (qProgressLabel) qProgressLabel.textContent = data.status_message || data.stage;

                const stageUpper = (data.stage || '').toUpperCase();
                if (qStageBadge) {
                    qStageBadge.textContent = stageUpper;
                    if (stageUpper === 'COMPLETED') {
                        qStageBadge.style.background = 'rgba(16, 185, 129, 0.15)';
                        qStageBadge.style.color = '#10B981';
                        qStageBadge.style.borderColor = 'rgba(16, 185, 129, 0.3)';
                    } else if (stageUpper === 'FAILED') {
                        qStageBadge.style.background = 'rgba(239, 68, 68, 0.15)';
                        qStageBadge.style.color = '#EF4444';
                        qStageBadge.style.borderColor = 'rgba(239, 68, 68, 0.3)';
                    } else {
                        qStageBadge.style.background = 'rgba(6, 182, 212, 0.15)';
                        qStageBadge.style.color = '#06B6D4';
                        qStageBadge.style.borderColor = 'rgba(6, 182, 212, 0.3)';
                    }
                }

                // Render Logs
                if (qLogConsole && Array.isArray(data.logs) && data.logs.length > 0) {
                    qLogConsole.innerHTML = data.logs.map(line => `<div>${escapeHtml(line)}</div>`).join('');
                    qLogConsole.scrollTop = qLogConsole.scrollHeight;
                }

                // Handle Terminal States
                if (data.stage === 'completed') {
                    clearInterval(activeQuestionsPollInterval);
                    activeQuestionsPollInterval = null;
                    if (qSpinnerIcon) {
                        qSpinnerIcon.className = 'fa-solid fa-circle-check';
                        qSpinnerIcon.style.color = '#10B981';
                    }
                    if (qProgressBarFill) qProgressBarFill.style.width = '100%';
                    if (qProgressPercent) qProgressPercent.textContent = '100%';

                    const processed = data.total_processed || data.processed_count || 0;
                    const failed = data.failed_count || 0;
                    showToast(`Question backfill complete! Embedded ${processed} questions in Supabase pgvector.` + (failed > 0 ? ` (${failed} failed)` : ''), 'success', 9000);

                    await loadQuestionsStats();

                } else if (data.stage === 'failed') {
                    clearInterval(activeQuestionsPollInterval);
                    activeQuestionsPollInterval = null;
                    if (qSpinnerIcon) {
                        qSpinnerIcon.className = 'fa-solid fa-circle-xmark';
                        qSpinnerIcon.style.color = '#EF4444';
                    }
                    showToast(`Question backfill failed: ${data.error_message || 'Unknown error'}`, 'danger', 10000);

                    if (qStartBtn) qStartBtn.disabled = false;
                    if (qStartBtnText) qStartBtnText.textContent = 'Start Questions Backfill';

                    await loadQuestionsStats();
                }

            } catch (err) {
                console.error('Polling questions backfill status error:', err);
            }
        }, 1500);
    }
}




// ================================================
// TERRA TEXTBOOK PATH (Embeddings tab): run a chapter, or create chapters from PDF links and run them.
// Backend: backend/services/terra_textbook.py, routes /api/embedding/textbook/terra/*
// ================================================
function initTerraPanel() {
    const $ = (id) => document.getElementById(id);
    const boardSel = $('emb-board-sel'), classSel = $('emb-class-sel'), subjectSel = $('emb-subject-sel'), chapterSel = $('emb-chapter-sel');
    if (!$('terra-card') || !chapterSel) return;
    const runBtn = $('terra-run-btn'), detectBtn = $('terra-detect-btn'), createBtn = $('terra-create-btn');
    const urlsBox = $('terra-urls'), tableBody = document.querySelector('#terra-detect-table tbody');
    const DAILY_FREE = 2500000;   // GPT Terra free tokens per day
    const fmt = (n) => Number(n || 0).toLocaleString('en-IN');
    let detected = [];
    let polling = null;

    // ---- mode switch
    document.querySelectorAll('.terra-mode').forEach((b) => b.addEventListener('click', () => {
        document.querySelectorAll('.terra-mode').forEach((x) => {
            const on = x === b;
            x.classList.toggle('active', on);
            x.setAttribute('aria-selected', String(on));
        });
        $('terra-existing-panel').hidden = b.dataset.mode !== 'existing';
        $('terra-new-panel').hidden = b.dataset.mode !== 'new';
    }));

    // ---- A. selected chapter
    async function refreshChapterStatus() {
        const id = chapterSel.value;
        ['run', 'chunks', 'noemb', 'review', 'figs'].forEach((k) => { $('terra-stat-' + k).textContent = '–'; });
        runBtn.disabled = !id || !!polling;
        if (!id) { $('terra-existing-hint').textContent = 'Select a chapter above.'; return; }
        $('terra-existing-hint').textContent = 'Checking this chapter...';
        try {
            const s = await (await fetch(`${API_BASE_URL}/api/embedding/textbook/terra/chapter/${id}`)).json();
            $('terra-stat-run').textContent = s.run_id ? s.run_id.replace('terra-', '') : 'never run';
            $('terra-stat-chunks').textContent = s.run_id ? fmt(s.chunk_count) : '–';
            $('terra-stat-noemb').textContent = s.run_id ? fmt(s.chunks_without_embedding) : '–';
            $('terra-stat-review').textContent = s.run_id ? fmt(s.pages_needing_review) : '–';
            $('terra-stat-figs').textContent = fmt(s.figures);
            $('terra-existing-hint').textContent = s.run_id
                ? 'Running again makes a new run and replaces this one.'
                : 'Not processed by Terra yet: the chapter still uses the old chunks.';
        } catch (e) {
            $('terra-existing-hint').textContent = 'Could not read the chapter status: ' + e.message;
        }
    }
    chapterSel.addEventListener('change', refreshChapterStatus);

    runBtn.addEventListener('click', async () => {
        const id = chapterSel.value;
        if (!id) return;
        const name = chapterSel.options[chapterSel.selectedIndex].textContent;
        // the link in the Textbook PDF URL box above (auto-filled from the chapter, or typed); saved on the chapter
        const url = ($('emb-textbook-url')?.value || '').trim();
        const ok = await terraConfirm(`Run the Terra path for "${name}"? Its chunks in textbook_chunks are replaced and the old chunks and embeddings are deleted.`);
        if (!ok) return;
        const res = await fetch(`${API_BASE_URL}/api/embedding/textbook/terra/start`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ chapter_id: id, textbook_url: url || null }),
        });
        const j = await res.json();
        if (!res.ok) return showTerraError(j.detail || 'Could not start the run.');
        startPolling(j.job_id, [{ chapter_id: id, name, status: 'queued' }]);
    });

    // ---- B. new chapters from links
    const updateDetectBtn = () => { detectBtn.disabled = !subjectSel.value || !urlsBox.value.trim() || !!polling; };
    urlsBox.addEventListener('input', updateDetectBtn);
    [boardSel, classSel, subjectSel].forEach((s) => s && s.addEventListener('change', () => {
        updateDetectBtn();
        $('terra-detect-wrap').hidden = true;
        detected = [];
    }));

    detectBtn.addEventListener('click', async () => {
        const urls = urlsBox.value.split(/\s+/).map((u) => u.trim()).filter(Boolean);
        if (!subjectSel.value || !urls.length) return;
        detectBtn.disabled = true;
        $('terra-new-hint').textContent = `Reading the first pages of ${urls.length} PDF${urls.length > 1 ? 's' : ''}...`;
        try {
            const res = await fetch(`${API_BASE_URL}/api/embedding/textbook/terra/detect`, {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ subject_id: subjectSel.value, urls }),
            });
            const j = await res.json();
            if (!res.ok) throw new Error(j.detail || 'Detection failed');
            detected = j.chapters;
            renderDetected();
            $('terra-new-hint').textContent = 'Check the names and numbers, choose what to do with each, then run.';
        } catch (e) {
            showTerraError(e.message);
            $('terra-new-hint').textContent = 'Detection failed.';
        } finally {
            updateDetectBtn();
        }
    });

    function renderDetected() {
        tableBody.innerHTML = detected.map((d, i) => {
            if (!d.ok) {
                return `<tr><td colspan="6"><span class="err">${escapeHtml(d.url)}: ${escapeHtml(d.error)}</span></td></tr>`;
            }
            const ex = d.existing;
            const choice = ex
                ? `<select data-i="${i}" data-f="action" aria-label="What to do">
                       <option value="">Choose…</option>
                       <option value="use_existing">Use existing “${escapeHtml(ex.name)}”</option>
                       <option value="skip">Skip this link</option>
                   </select>`
                : `<select data-i="${i}" data-f="action" aria-label="What to do">
                       <option value="create" selected>Create new chapter</option>
                       <option value="skip">Skip this link</option>
                   </select>`;
            const differentLink = ex && ex.textbook_url && ex.textbook_url !== d.url ? ': it has a different textbook link, which will be replaced' : '';
            const notes = (ex ? [`Already in this subject as “${ex.name}” (No. ${ex.sequence_order ?? '–'})${differentLink}`] : [])
                .concat(d.warnings || []);
            d.action = ex ? '' : 'create';
            const fromPage = d.start_page > 1 ? `<br><span style="font-size:11px;color:var(--text-muted)">from p${d.start_page}</span>` : '';
            return `<tr class="${ex ? 'needs-choice' : ''}">
                <td><input class="num" type="number" min="1" data-i="${i}" data-f="sequence_order" value="${d.sequence_order ?? ''}" aria-label="Chapter number"></td>
                <td><input type="text" data-i="${i}" data-f="name" value="${escapeHtml(d.name)}" aria-label="Chapter name">
                    <span style="font-size:11px;color:var(--text-muted);overflow-wrap:anywhere;">${escapeHtml(d.url)}</span></td>
                <td class="r">${d.pages}${fromPage}</td>
                <td class="r">${fmt(d.estimated_tokens)}</td>
                <td>${choice}</td>
                <td>${notes.map((n) => `<span class="warn">${escapeHtml(n)}</span>`).join('') || '<span style="color:var(--text-muted)">–</span>'}</td>
            </tr>`;
        }).join('');
        tableBody.querySelectorAll('[data-i]').forEach((el) => el.addEventListener('input', () => {
            const d = detected[+el.dataset.i];
            d[el.dataset.f] = el.dataset.f === 'sequence_order' ? (el.value ? parseInt(el.value, 10) : null) : el.value;
            updateTotal();
        }));
        $('terra-detect-wrap').hidden = false;
        updateTotal();
    }

    function updateTotal() {
        const todo = detected.filter((d) => d.ok && (d.action === 'create' || d.action === 'use_existing'));
        const undecided = detected.filter((d) => d.ok && !d.action).length;
        const missing = todo.filter((d) => d.action === 'create' && (!String(d.name || '').trim() || !d.sequence_order)).length;
        const tokens = todo.reduce((a, d) => a + d.estimated_tokens, 0);
        let html = `${todo.length} chapter${todo.length === 1 ? '' : 's'} to run · about <b>${fmt(tokens)}</b> Terra tokens`
            + ` (${Math.round(100 * tokens / DAILY_FREE)}% of the free 2.5M a day)`;
        if (undecided) html += ` · <span style="color:#F59E0B">${undecided} link${undecided > 1 ? 's need' : ' needs'} a choice</span>`;
        if (missing) html += ` · <span style="color:#EF4444">${missing} new chapter${missing > 1 ? 's need' : ' needs'} a name and number</span>`;
        $('terra-total').innerHTML = html;
        createBtn.disabled = !todo.length || !!undecided || !!missing || !!polling;
    }

    createBtn.addEventListener('click', async () => {
        const items = detected.filter((d) => d.ok).map((d) => ({
            url: d.url, name: String(d.name || '').trim(), sequence_order: d.sequence_order, action: d.action || 'skip',
            existing_id: d.existing ? d.existing.id : null,
        }));
        const n = items.filter((x) => x.action !== 'skip').length;
        const subjectName = subjectSel.options[subjectSel.selectedIndex].textContent;
        const ok = await terraConfirm(`Create or link ${n} chapter${n > 1 ? 's' : ''} in "${subjectName}" and run the Terra path for each, one after another?`);
        if (!ok) return;
        createBtn.disabled = true;
        const res = await fetch(`${API_BASE_URL}/api/embedding/textbook/terra/create-and-run`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ subject_id: subjectSel.value, items }),
        });
        const j = await res.json();
        if (!res.ok) { updateTotal(); return showTerraError(j.detail || 'Could not create the chapters.'); }
        if (j.status === 'nothing_to_run') { updateTotal(); return showTerraError('Every link was skipped: nothing to run.'); }
        $('terra-detect-wrap').hidden = true;
        urlsBox.value = '';
        startPolling(j.job_id, j.chapters);
    });

    // ---- progress of a running job (one or several chapters)
    function startPolling(jobId, chapters) {
        $('terra-progress').hidden = false;
        $('terra-log').textContent = '';
        renderChapters(chapters);
        runBtn.disabled = detectBtn.disabled = createBtn.disabled = true;
        const tick = async () => {
            try {
                const j = await (await fetch(`${API_BASE_URL}/api/embedding/textbook/status/${jobId}`)).json();
                const pct = j.progress ?? 0;
                $('terra-progress-fill').style.width = pct + '%';
                $('terra-progress-pct').textContent = pct + '%';
                $('terra-progress-label').textContent = j.message || j.status_message || j.status;
                $('terra-log').textContent = (j.logs || []).slice(-80).join('\n');
                $('terra-log').scrollTop = $('terra-log').scrollHeight;
                renderChapters(j.chapters || chapters.map((c) => ({ ...c, status: j.status === 'in_progress' ? 'running' : j.status })));
                if (j.status && j.status !== 'in_progress') {
                    clearInterval(polling);
                    polling = null;
                    refreshChapterStatus();
                    updateDetectBtn();
                    if (j.status === 'failed') showTerraError(j.error || j.message || 'The run failed.');
                }
            } catch (e) { /* keep polling: the server may be busy */ }
        };
        polling = setInterval(tick, 3000);
        tick();
    }

    function renderChapters(chs) {
        $('terra-chapter-list').innerHTML = (chs || []).map((c) => {
            const done = c.status === 'completed' && c.chunks != null
                ? `<span style="color:var(--text-muted)">${c.chunks} chunks · ${c.figures} figures${(c.subtopics_without_text || []).length ? ' · ' + c.subtopics_without_text.length + ' subtopics without text' : ''}</span>`
                : '';
            const err = c.error ? `<span style="color:#EF4444">${escapeHtml(c.error)}</span>` : '';
            return `<li class="terra-ch"><span class="st ${escapeHtml(c.status)}">${escapeHtml(c.status)}</span><span>${escapeHtml(c.name)}</span>${done}${err}</li>`;
        }).join('');
    }

    function showTerraError(msg) {
        const box = $('terra-log');
        $('terra-progress').hidden = false;
        box.textContent = (box.textContent ? box.textContent + '\n' : '') + 'ERROR: ' + msg;
    }

    // in-page confirmation bar (the app avoids window.confirm)
    function terraConfirm(text) {
        return new Promise((resolve) => {
            const bar = document.createElement('div');
            bar.style.cssText = 'margin-top:12px;padding:12px 14px;border:1px solid rgba(245,158,11,.45);background:rgba(245,158,11,.08);border-radius:var(--radius-sm);display:flex;gap:10px;align-items:center;flex-wrap:wrap;';
            bar.innerHTML = `<span style="flex:1 1 260px;font-size:13px;">${escapeHtml(text)}</span>
                <button type="button" class="btn btn-outline btn-xs" data-a="no">Cancel</button>
                <button type="button" class="btn btn-primary btn-xs" data-a="yes">Yes, run it</button>`;
            $('terra-card').appendChild(bar);
            bar.querySelector('[data-a="yes"]').focus();
            bar.addEventListener('click', (ev) => {
                const a = ev.target.closest('[data-a]');
                if (!a) return;
                bar.remove();
                resolve(a.dataset.a === 'yes');
            });
        });
    }
}
