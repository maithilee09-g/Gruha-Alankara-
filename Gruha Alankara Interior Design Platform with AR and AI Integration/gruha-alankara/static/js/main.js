/**
 * Gruha Alankara - Main JavaScript
 * Interior Design Platform with AR and AI Integration
 * Features: Camera access, Dark theme support, Animations
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize components
    initAlerts();
    initTooltips();
    initSmoothScroll();
    initCameraFeatures();
});

/**
 * Auto-dismiss alerts after 5 seconds
 */
function initAlerts() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

/**
 * Initialize tooltips
 */
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Smooth scroll for anchor links
 */
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href !== '#') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });
}

/**
 * Initialize camera features
 */
function initCameraFeatures() {
    const cameraButtons = document.querySelectorAll('[data-camera-toggle]');
    if (cameraButtons.length > 0) {
        cameraButtons.forEach(button => {
            button.addEventListener('click', () => {
                const targetId = button.getAttribute('data-camera-toggle');
                initCamera(targetId);
            });
        });
    }
}

/**
 * Initialize camera with MediaDevices API
 * @param {string} targetId - ID of the container to show camera preview
 */
async function initCamera(targetId) {
    const container = document.getElementById(targetId);
    if (!container) return;

    // Create video element
    let video = document.getElementById('cameraVideo');
    let canvas = document.getElementById('cameraCanvas');
    let captureBtn = document.getElementById('captureButton');
    let switchBtn = document.getElementById('switchCamera');
    let stopBtn = document.getElementById('stopCamera');
    let errorDiv = document.getElementById('cameraError');

    // Clear previous content
    container.innerHTML = '';

    // Create elements if they don't exist
    if (!video) {
        video = document.createElement('video');
        video.id = 'cameraVideo';
        video.autoplay = true;
        video.playsInline = true;
        video.style.width = '100%';
        video.style.borderRadius = '15px';
        video.style.display = 'none';
    }

    if (!canvas) {
        canvas = document.createElement('canvas');
        canvas.id = 'cameraCanvas';
        canvas.style.display = 'none';
    }

    // Create error display
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.id = 'cameraError';
        errorDiv.className = 'alert alert-danger mt-3';
        errorDiv.style.display = 'none';
    }

    // Create controls
    const controlsDiv = document.createElement('div');
    controlsDiv.className = 'text-center mt-3';

    if (!captureBtn) {
        captureBtn = document.createElement('button');
        captureBtn.id = 'captureButton';
        captureBtn.className = 'capture-btn btn btn-primary';
        captureBtn.innerHTML = '<i class="fas fa-camera fa-2x"></i>';
        captureBtn.style.width = '80px';
        captureBtn.style.height = '80px';
        captureBtn.style.borderRadius = '50%';
        captureBtn.style.border = '4px solid white';
    }

    if (!stopBtn) {
        stopBtn = document.createElement('button');
        stopBtn.id = 'stopCamera';
        stopBtn.className = 'btn btn-danger ms-2';
        stopBtn.innerHTML = '<i class="fas fa-stop"></i> Stop';
    }

    // Create file input for fallback
    const fileInput = document.createElement('input');
    fileInput.type = 'file';
    fileInput.id = 'cameraFileInput';
    fileInput.accept = 'image/*';
    fileInput.style.display = 'none';

    const uploadLink = document.createElement('a');
    uploadLink.href = '#';
    uploadLink.className = 'd-block mt-3 text-muted';
    uploadLink.innerHTML = '<i class="fas fa-upload me-2"></i>Or upload from device';

    // Build container
    const videoContainer = document.createElement('div');
    videoContainer.className = 'camera-container';
    videoContainer.appendChild(video);
    videoContainer.appendChild(canvas);

    container.appendChild(videoContainer);
    container.appendChild(errorDiv);
    controlsDiv.appendChild(captureBtn);
    controlsDiv.appendChild(stopBtn);
    container.appendChild(controlsDiv);
    container.appendChild(uploadLink);
    container.appendChild(fileInput);

    // Handle upload link click
    uploadLink.addEventListener('click', (e) => {
        e.preventDefault();
        fileInput.click();
    });

    // Handle file input change
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            handleImageFile(file);
        }
    });

    // Track current camera (front/back)
    let currentFacingMode = 'environment';

    // Stop button handler
    stopBtn.addEventListener('click', () => {
        stopCamera();
    });

    // Capture button handler
    captureBtn.addEventListener('click', () => {
        captureFrame(video, canvas);
    });

    // Try to start camera
    try {
        // Request camera access with preference for environment-facing camera on mobile
        const constraints = {
            audio: false,
            video: {
                facingMode: { ideal: currentFacingMode },
                width: { ideal: 1280 },
                height: { ideal: 720 }
            }
        };

        const stream = await navigator.mediaDevices.getUserMedia(constraints);
        video.srcObject = stream;
        video.style.display = 'block';
        errorDiv.style.display = 'none';

        // Store stream reference for cleanup
        video.dataset.streamId = stream.id;

    } catch (err) {
        console.error('Camera error:', err);
        handleCameraError(err, errorDiv, uploadLink, fileInput);
    }
}

/**
 * Handle camera errors gracefully
 * @param {Error} err - Error object
 * @param {HTMLElement} errorDiv - Error display element
 * @param {HTMLElement} uploadLink - Upload fallback link
 * @param {HTMLElement} fileInput - File input element
 */
function handleCameraError(err, errorDiv, uploadLink, fileInput) {
    errorDiv.style.display = 'block';
    
    if (err.name === 'NotAllowedError') {
        errorDiv.innerHTML = `
            <i class="fas fa-exclamation-triangle me-2"></i>
            <strong>Camera Access Denied</strong><br>
            Please allow camera access in your browser settings to use this feature.
            <div class="mt-2">
                <button class="btn btn-sm btn-outline-light" onclick="location.reload()">
                    <i class="fas fa-redo me-1"></i> Try Again
                </button>
            </div>
        `;
    } else if (err.name === 'NotFoundError') {
        errorDiv.innerHTML = `
            <i class="fas fa-camera me-2"></i>
            <strong>No Camera Found</strong><br>
            No camera device was found on this device.
        `;
    } else if (err.name === 'NotReadableError') {
        errorDiv.innerHTML = `
            <i class="fas fa-exclamation-circle me-2"></i>
            <strong>Camera In Use</strong><br>
            Another application is using the camera. Please close other apps and try again.
        `;
    } else {
        errorDiv.innerHTML = `
            <i class="fas fa-exclamation-triangle me-2"></i>
            <strong>Camera Error</strong><br>
            ${err.message || 'An unexpected error occurred'}
        `;
    }
    
    // Show upload option
    uploadLink.innerHTML = '<i class="fas fa-upload me-2"></i>Upload from device instead';
}

/**
 * Stop camera stream
 */
function stopCamera() {
    const video = document.getElementById('cameraVideo');
    if (video && video.srcObject) {
        const tracks = video.srcObject.getTracks();
        tracks.forEach(track => track.stop());
        video.srcObject = null;
    }
    
    const container = document.querySelector('.camera-container');
    if (container) {
        container.innerHTML = '';
    }
}

/**
 * Capture frame from video to canvas
 * @param {HTMLVideoElement} video - Video element
 * @param {HTMLCanvasElement} canvas - Canvas element
 */
function captureFrame(video, canvas) {
    if (!video || !canvas) return;
    
    // Set canvas dimensions to match video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    // Draw video frame to canvas
    const context = canvas.getContext('2d');
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    // Convert canvas to Blob
    canvas.toBlob((blob) => {
        if (blob) {
            // Create form data and send to server
            const formData = new FormData();
            formData.append('room_image', blob, 'camera_capture.jpg');
            
            // Show loading
            showLoading('Processing your image...');
            
            // Send to server
            uploadImage(formData);
        }
    }, 'image/jpeg', 0.9);
}

/**
 * Handle image file from upload
 * @param {File} file - Image file
 */
function handleImageFile(file) {
    const formData = new FormData();
    formData.append('room_image', file);
    
    showLoading('Uploading your image...');
    uploadImage(formData);
}

/**
 * Upload image to Flask backend using Fetch API
 * @param {FormData} formData - Form data with image
 */
async function uploadImage(formData) {
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            if (data.redirect) {
                window.location.href = data.redirect;
            } else if (data.filename) {
                window.location.href = `/result?filename=${data.filename}&room_type=${data.room_type}&recommendations=${encodeURIComponent(data.recommendations)}`;
            }
        } else {
            hideLoading();
            showNotification('Error uploading image. Please try again.', 'danger');
        }
    } catch (error) {
        hideLoading();
        console.error('Upload error:', error);
        showNotification('Error uploading image. Please try again.', 'danger');
    }
}

/**
 * Format file size for display
 * @param {number} bytes - File size in bytes
 * @returns {string} Formatted file size
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

/**
 * Validate image file
 * @param {File} file - File object to validate
 * @returns {Object} Validation result with isValid and message
 */
function validateImageFile(file) {
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
    const maxSize = 16 * 1024 * 1024; // 16MB
    
    if (!validTypes.includes(file.type)) {
        return {
            isValid: false,
            message: 'Invalid file type. Please select a JPG, PNG, GIF, or WEBP image.'
        };
    }
    
    if (file.size > maxSize) {
        return {
            isValid: false,
            message: 'File size exceeds 16MB limit.'
        };
    }
    
    return {
        isValid: true,
        message: 'File is valid.'
    };
}

/**
 * Show loading spinner
 * @param {string} message - Loading message to display
 */
function showLoading(message = 'Loading...') {
    // Remove existing loading
    hideLoading();
    
    const loadingDiv = document.createElement('div');
    loadingDiv.id = 'globalLoading';
    loadingDiv.className = 'position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center';
    loadingDiv.style.background = 'rgba(0, 0, 0, 0.8)';
    loadingDiv.style.zIndex = '9999';
    loadingDiv.innerHTML = `
        <div class="text-center text-white">
            <div class="spinner-border text-primary" role="status" style="width: 3rem; height: 3rem;">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-3">${message}</p>
        </div>
    `;
    document.body.appendChild(loadingDiv);
}

/**
 * Hide loading spinner
 */
function hideLoading() {
    const loadingDiv = document.getElementById('globalLoading');
    if (loadingDiv) {
        loadingDiv.remove();
    }
}

/**
 * Show notification toast
 * @param {string} message - Message to display
 * @param {string} type - Type of notification (success, error, warning, info)
 */
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} position-fixed top-0 end-0 m-3`;
    notification.style.zIndex = '9999';
    notification.innerHTML = message;
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

/**
 * Debounce function
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in milliseconds
 * @returns {Function} Debounced function
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Check if element is in viewport
 * @param {HTMLElement} element - Element to check
 * @returns {boolean} True if element is in viewport
 */
function isInViewport(element) {
    const rect = element.getBoundingClientRect();
    return (
        rect.top >= 0 &&
        rect.left >= 0 &&
        rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
        rect.right <= (window.innerWidth || document.documentElement.clientWidth)
    );
}

// Export functions for use in other scripts
window.GruhaAlankara = {
    formatFileSize,
    validateImageFile,
    showLoading,
    hideLoading,
    showNotification,
    debounce,
    isInViewport,
    initCamera,
    stopCamera,
    captureFrame,
    handleImageFile,
    uploadImage
};

