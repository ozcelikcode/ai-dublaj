class YouTubeDublaj {
    constructor() {
        this.currentTaskId = null;
        this.statusCheckInterval = null;
        console.log('YouTubeDublaj constructor called');
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        console.log('Initializing event listeners...');
        
        const form = document.getElementById('dubbingForm');
        console.log('Form element found:', form);
        
        if (form) {
            form.addEventListener('submit', (e) => {
                console.log('Form submit event triggered');
                this.handleSubmit(e);
            });
            console.log('Submit event listener added');
        } else {
            console.error('Form element not found!');
        }

        // Other event listeners
        const cancelBtn = document.getElementById('cancelBtn');
        const downloadBtn = document.getElementById('downloadBtn');
        const newVideoBtn = document.getElementById('newVideoBtn');
        const retryBtn = document.getElementById('retryBtn');

        if (cancelBtn) cancelBtn.addEventListener('click', () => this.cancelTask());
        if (downloadBtn) downloadBtn.addEventListener('click', (e) => this.handleDownload(e));
        if (newVideoBtn) newVideoBtn.addEventListener('click', () => this.resetForm());
        if (retryBtn) retryBtn.addEventListener('click', () => this.resetForm());
    }

    async handleSubmit(event) {
        console.log('handleSubmit called');
        event.preventDefault();
        
        const youtubeUrlElement = document.getElementById('youtubeUrl');
        const qualityElement = document.getElementById('quality');
        
        console.log('Elements found:', { youtubeUrlElement, qualityElement });
        
        if (!youtubeUrlElement) {
            console.error('youtubeUrl element not found!');
            return;
        }
        
        if (!qualityElement) {
            console.error('quality element not found!');
            return;
        }
        
        const youtubeUrl = youtubeUrlElement.value;
        const quality = qualityElement.value;
        
        console.log('Form data:', { youtubeUrl, quality });

        if (!this.validateYouTubeUrl(youtubeUrl)) {
            this.showError('Lütfen geçerli bir YouTube URL\'si girin.');
            return;
        }

        this.showProgress();
        await this.startDubbing(youtubeUrl, quality);
    }

    validateYouTubeUrl(url) {
        const youtubeRegex = /^(https?:\/\/)?(www\.)?(youtube\.com|youtu\.?be)\/.+$/;
        return youtubeRegex.test(url);
    }

    async startDubbing(youtubeUrl, quality) {
        try {
            console.log('Starting dubbing process...');
            
            const response = await fetch('/api/dub', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    youtube_url: youtubeUrl,
                    voice_type: 'default',
                    quality: quality
                })
            });

            const data = await response.json();
            console.log('API response:', data);

            if (!response.ok) {
                throw new Error(data.detail || 'Bir hata oluştu');
            }

            this.currentTaskId = data.task_id;
            document.getElementById('taskId').textContent = `Task ID: ${data.task_id}`;
            
            this.startStatusCheck();
            
        } catch (error) {
            console.error('Error starting dubbing:', error);
            this.showError(error.message);
            this.hideProgress();
        }
    }

    startStatusCheck() {
        this.statusCheckInterval = setInterval(async () => {
            try {
                const response = await fetch(`/api/status/${this.currentTaskId}`);
                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.detail || 'Durum kontrolü başarısız');
                }

                this.updateProgress(data);

                if (data.status === 'completed') {
                    this.showSuccess(data.output_file);
                    this.stopStatusCheck();
                } else if (data.status === 'failed') {
                    this.showError(data.error_message || 'İşlem başarısız oldu');
                    this.stopStatusCheck();
                }

            } catch (error) {
                console.error('Status check error:', error);
            }
        }, 2000);
    }

    stopStatusCheck() {
        if (this.statusCheckInterval) {
            clearInterval(this.statusCheckInterval);
            this.statusCheckInterval = null;
        }
    }

    updateProgress(data) {
        const progressBar = document.getElementById('progressBar');
        const progressText = document.getElementById('progressText');
        const statusText = document.getElementById('statusText');

        const progress = Math.round(data.progress * 100);
        progressBar.style.width = `${progress}%`;
        progressText.textContent = `${progress}%`;
        statusText.textContent = data.current_step;

        progressBar.className = 'progress-bar progress-bar-striped progress-bar-animated';
        if (data.status === 'processing') {
            progressBar.classList.add('bg-info');
        } else if (data.status === 'completed') {
            progressBar.classList.add('bg-success');
        } else if (data.status === 'failed') {
            progressBar.classList.add('bg-danger');
        }
    }

    showProgress() {
        document.getElementById('progressSection').style.display = 'block';
        document.getElementById('resultSection').style.display = 'none';
        document.getElementById('errorSection').style.display = 'none';
        document.getElementById('submitBtn').disabled = true;
        document.getElementById('submitBtn').innerHTML = '<i class="fas fa-spinner fa-spin"></i> İşleniyor...';
    }

    hideProgress() {
        document.getElementById('progressSection').style.display = 'none';
        document.getElementById('submitBtn').disabled = false;
        document.getElementById('submitBtn').innerHTML = '<i class="fas fa-play"></i> Dublajı Başlat';
    }

    showSuccess(outputFile) {
        this.hideProgress();
        document.getElementById('resultSection').style.display = 'block';
        document.getElementById('errorSection').style.display = 'none';
        
        const downloadBtn = document.getElementById('downloadBtn');
        downloadBtn.href = `/api/download/${this.currentTaskId}`;
    }

    showError(message) {
        this.hideProgress();
        document.getElementById('errorSection').style.display = 'block';
        document.getElementById('resultSection').style.display = 'none';
        
        const errorMessage = document.getElementById('errorMessage');
        errorMessage.innerHTML = `<i class="fas fa-exclamation-circle"></i> ${message}`;
    }

    async cancelTask() {
        if (this.currentTaskId) {
            try {
                await fetch(`/api/task/${this.currentTaskId}`, {
                    method: 'DELETE'
                });
            } catch (error) {
                console.error('Cancel task error:', error);
            }
        }
        
        this.stopStatusCheck();
        this.resetForm();
    }

    async handleDownload(event) {
        // Don't prevent default - let the browser handle the download
        // event.preventDefault();
        
        if (this.currentTaskId) {
            console.log('Download started for task:', this.currentTaskId);
            // The href is already set in showSuccess, browser will handle download
        }
    }

    resetForm() {
        document.getElementById('dubbingForm').reset();
        document.getElementById('progressSection').style.display = 'none';
        document.getElementById('resultSection').style.display = 'none';
        document.getElementById('errorSection').style.display = 'none';
        document.getElementById('submitBtn').disabled = false;
        document.getElementById('submitBtn').innerHTML = '<i class="fas fa-play"></i> Dublajı Başlat';
        
        this.stopStatusCheck();
        this.currentTaskId = null;
    }
}

// Initialize the application when the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM loaded, initializing YouTubeDublaj...');
    const app = new YouTubeDublaj();
    console.log('YouTubeDublaj initialized:', app);
});