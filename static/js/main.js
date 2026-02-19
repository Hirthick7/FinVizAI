document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const fileNameDisplay = document.getElementById('fileName');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const uploadForm = document.getElementById('uploadForm');

    if (dropZone) {
        // Click to upload
        dropZone.addEventListener('click', () => fileInput.click());

        // Drag & Drop events
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, highlight, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, unhighlight, false);
        });

        function highlight(e) {
            dropZone.classList.add('dragover');
        }

        function unhighlight(e) {
            dropZone.classList.remove('dragover');
        }

        dropZone.addEventListener('drop', handleDrop, false);

        function handleDrop(e) {
            const dt = e.dataTransfer;
            const files = dt.files;
            handleFiles(files);
        }

        fileInput.addEventListener('change', function () {
            handleFiles(this.files);
        });

        function handleFiles(files) {
            if (files.length > 0) {
                const file = files[0];
                if (file.type.startsWith('image/') || file.type === 'application/pdf') {
                    fileInput.files = files; // Update input files if dropped
                    fileNameDisplay.textContent = `Selected: ${file.name}`;
                    analyzeBtn.disabled = false;
                } else {
                    alert('Please upload a supported file (JPG, PNG, PDF).');
                }
            }
        }

        // Form Submit Hint - Show Processing Page (Optional Client-side redirect or purely handled by backend response)
        // Since the prompt asks for a "Processing Page", we probably want to show it.
        // However, standard form submission reloads the page. 
        // We can intercept regular submit, show spinner, or just simple submit. 
        // For now, let's keep simple form submit but maybe change text.

        uploadForm.addEventListener('submit', function (e) {
            if (fileInput.files.length === 0) {
                e.preventDefault();
                alert('Please select a file first.');
                return;
            }
            analyzeBtn.textContent = 'Processing...';
            analyzeBtn.disabled = true;

            // To show a dedicated processing page, we'd need AJAX.
            // Let's use fetch API to submit and redirect or handle response.
            e.preventDefault();

            // Show processing overlay or redirect to processing page
            // Ideally backend would have handled this, but for better UX:
            document.body.innerHTML = `
                <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100vh; background-color: var(--background-color); color: white;">
                    <div class="spinner" style="
                        width: 80px; 
                        height: 80px; 
                        border: 5px solid rgba(255, 255, 255, 0.1); 
                        border-top: 5px solid var(--accent-color); 
                        border-radius: 50%; 
                        animation: spin 1s linear infinite;
                        margin-bottom: 2rem;">
                    </div>
                    <h2>Analyzing Financial Document...</h2>
                    <p style="color: #a0a0a0;">Extracting data and generating insights.</p>
                    <style>@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }</style>
                </div>
            `;

            const formData = new FormData(uploadForm);

            fetch(uploadForm.action, {
                method: 'POST',
                body: formData
            })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // We need to render the result. 
                        // Since backend returns JSON, we either render on client or redirect.
                        // The backend route '/analyze' returned JSON.
                        // Let's store data in sessionStorage and redirect to a result page 
                        // OR simple document.write/render.
                        // BETTER: Redirect to /result/<id> if ID is returned.
                        if (data.report_id) {
                            window.location.href = `/result/${data.report_id}`;
                        } else {
                            // If no DB, we have to render it here or pass it.
                            // Let's just create a temporary result page viewer or pass data via encoded URL (limited size)
                            // Or use sessionStorage.
                            sessionStorage.setItem('analysisResult', JSON.stringify(data.data));
                            window.location.href = '/result/temp';
                        }
                    } else {
                        alert('Error: ' + data.error);
                        location.reload();
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('An error occurred during analysis.');
                    location.reload();
                });
        });
    }
});
