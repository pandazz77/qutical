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
                        <div class="chart-id">ID: ${details.id}</div>
                    </div>
                    <button class="delete-btn" data-chart-name="${name}">×</button>
                `;
                chartList.appendChild(chartItem);
            }
            
            // Add event listeners to delete buttons
            document.querySelectorAll('.delete-btn').forEach(button => {
                button.addEventListener('click', function() {
                    const chartName = this.getAttribute('data-chart-name');
                    deleteChart(chartName);
                });
            });
        })
        .catch(error => console.error('Error loading charts:', error));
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
const modal = document.getElementById('uploadModal');
const btn = document.getElementById('addButton');
const span = document.querySelector('.close');
const form = document.getElementById('uploadForm');

btn.onclick = function() {
    modal.style.display = 'block';
}

span.onclick = function() {
    modal.style.display = 'none';
}

window.onclick = function(event) {
    if (event.target === modal) {
        modal.style.display = 'none';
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
            modal.style.display = 'none';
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