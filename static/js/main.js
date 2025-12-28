let dropArea = document.getElementById('drop-area');
let resultSection = document.getElementById('result-section');
let loader = document.getElementById('loader');

// Prevent default drag behaviors
['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    dropArea.addEventListener(eventName, preventDefaults, false);
    document.body.addEventListener(eventName, preventDefaults, false);
});

// Highlight drop area when item is dragged over it
['dragenter', 'dragover'].forEach(eventName => {
    dropArea.addEventListener(eventName, highlight, false);
});

['dragleave', 'drop'].forEach(eventName => {
    dropArea.addEventListener(eventName, unhighlight, false);
});

// Handle dropped files
dropArea.addEventListener('drop', handleDrop, false);

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function highlight(e) {
    dropArea.classList.add('highlight');
}

function unhighlight(e) {
    dropArea.classList.remove('highlight');
}

function handleDrop(e) {
    let dt = e.dataTransfer;
    let files = dt.files;
    handleFiles(files);
}

function handleFiles(files) {
    if (files.length > 0) {
        previewFile(files[0]);
        uploadFile(files[0]);
    }
}

function previewFile(file) {
    let reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onloadend = function () {
        let img = document.createElement('img');
        img.src = reader.result;
        img.classList.add('preview-image');
        let gallery = document.getElementById('gallery');
        gallery.innerHTML = '';
        gallery.appendChild(img);
    }
}

function uploadFile(file) {
    let url = '/predict';
    let formData = new FormData();

    formData.append('file', file);

    // Fade out form elements but keep container
    document.querySelector('.my-form').classList.add('hidden');
    loader.classList.remove('hidden');
    resultSection.classList.add('hidden');

    fetch(url, {
        method: 'POST',
        body: formData
    })
        .then(response => response.json())
        .then(data => {
            loader.classList.add('hidden');
            if (data.error) {
                alert(data.error);
                resetUI();
                return;
            }
            displayResult(data);
        })
        .catch(() => {
            alert("An error occurred during analysis.");
            resetUI();
        });
}

function displayResult(data) {
    resultSection.classList.remove('hidden');

    document.getElementById('mri-preview').src = data.image_url;
    document.getElementById('result-title').innerText = data.title;
    document.getElementById('result-desc').innerText = data.description;
    document.getElementById('result-details').innerText = data.details;
    document.getElementById('result-symptoms').innerText = data.symptoms;
    document.getElementById('result-imaging').innerText = data.imaging;
    document.getElementById('result-treatment').innerText = data.treatment;
    document.getElementById('conf-text').innerText = data.confidence + '%';
    document.getElementById('conf-bar').style.width = data.confidence + '%';

    let badge = document.getElementById('result-badge');
    if (data.class === 'notumor') {
        badge.innerText = 'System Normal';
        badge.className = 'status-badge safe';
    } else {
        badge.innerText = 'Absnormality Detected';
        badge.className = 'status-badge tumor';
    }

    // Scroll to results
    resultSection.scrollIntoView({ behavior: 'smooth' });
}

function resetUI() {
    document.querySelector('.my-form').classList.remove('hidden');
    document.getElementById('gallery').innerHTML = '';
    loader.classList.add('hidden');
    resultSection.classList.add('hidden');
    document.getElementById('fileElem').value = '';
}
