// Initialize OpenLayers map
const qgisServerUrl = 'http://127.0.0.1:9080/ows';

const wmsLayer = new ol.layer.Image({
    source: new ol.source.ImageWMS({
        url: qgisServerUrl,
        params: {
            'map': "S57v1",
            'LAYERS': 'enc',
            'VERSION': '1.3.0',
            'FORMAT': 'image/png',
            'TRANSPARENT': true
        },
        serverType: 'qgis',
        crossOrigin: 'anonymous'
    }),
    opacity: 0.8
});

const map = new ol.Map({
    target: 'map',
    layers: [
        new ol.layer.Tile({
            source: new ol.source.OSM()
        }),
        wmsLayer
    ],
    view: new ol.View({
        center: ol.proj.fromLonLat([0, 0]),
        zoom: 2
    })
});

// Handle map clicks
map.on('singleclick', function(evt) {
    const coordinate = ol.proj.toLonLat(evt.coordinate);
    const lon = coordinate[0].toFixed(6);
    const lat = coordinate[1].toFixed(6);
    document.getElementById('info').innerHTML = 
        `<strong>Clicked coordinates:</strong><br>${lon}, ${lat}`;
});

// Load charts on page load
function loadCharts() {
    fetch('/ecnm/api/charts')
        .then(response => response.json())
        .then(data => {
            const chartList = document.getElementById('chartList');
            chartList.innerHTML = '';
            
            for (const [name, details] of Object.entries(data)) {
                const chartItem = document.createElement('div');
                chartItem.className = 'chart-item';
                chartItem.innerHTML = `
                    <div class="chart-info">
                        <div class="chart-name">${name}</div>
                    </div>
                    <button class="delete-btn" data-chart-name="${name}">×</button>
                `;
                
                // Add click event to show chart info
                chartItem.addEventListener('click', function(e) {
                    if (!e.target.classList.contains('delete-btn')) {
                        showChartInfo(name, details);
                    }
                });
                
                chartList.appendChild(chartItem);
            }
            
            // Add event listeners to delete buttons
            document.querySelectorAll('.delete-btn').forEach(button => {
                button.addEventListener('click', function(e) {
                    e.stopPropagation(); // Prevent chart info from showing
                    const chartName = this.getAttribute('data-chart-name');
                    deleteChart(chartName);
                });
            });
        })
        .catch(error => console.error('Error loading charts:', error));
}

// Function to show chart information
function showChartInfo(name, details) {
    const chartInfoModal = document.getElementById('chartInfoModal');
    const chartInfoContent = document.getElementById('chartInfoContent');
    
    chartInfoContent.innerHTML = `
        <h4>${name}</h4>
        <div class="chart-details">
            <p><strong>ID:</strong> ${details.id}</p>
            <!-- Add more chart details here as needed -->
        </div>
    `;
    
    chartInfoModal.style.display = 'block';
}

// Function to delete a chart
function deleteChart(chartName) {
    if (confirm(`Are you sure you want to delete chart "${chartName}"?`)) {
        fetch('/encm/api/charts/remove', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({enc: chartName})
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                loadCharts(); // Refresh the chart list
            } else {
                alert('Error deleting chart: ' + (data.message || 'Unknown error'));
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Delete failed: ' + error);
        });
    }
}

// Modal functionality
const uploadModal = document.getElementById('uploadModal');
const chartInfoModal = document.getElementById('chartInfoModal');
const btn = document.getElementById('addButton');
const uploadClose = document.querySelector('#uploadModal .close');
const chartInfoClose = document.getElementById('chartInfoClose');
const form = document.getElementById('uploadForm');

btn.onclick = function() {
    uploadModal.style.display = 'block';
}

uploadClose.onclick = function() {
    uploadModal.style.display = 'none';
}

chartInfoClose.onclick = function() {
    chartInfoModal.style.display = 'none';
}

window.onclick = function(event) {
    if (event.target === uploadModal) {
        uploadModal.style.display = 'none';
    }
    if (event.target === chartInfoModal) {
        chartInfoModal.style.display = 'none';
    }
}

// Form submission
form.onsubmit = function(e) {
    e.preventDefault();
    
    const formData = new FormData(form);
    
    fetch('/ecnm/api/charts/add', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            // Close modal and refresh chart list
            uploadModal.style.display = 'none';
            loadCharts(); // Update chart list without page refresh
        } else {
            alert('Error: ' + (data.message || 'Upload failed'));
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Upload failed: ' + error);
    });
};

// Load charts when page loads
document.addEventListener('DOMContentLoaded', loadCharts);