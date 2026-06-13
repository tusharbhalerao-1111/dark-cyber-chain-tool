const terminal = document.getElementById('terminalOutput');
let logCount = 0;

function addLog(message, type = 'info') {
    logCount++;
    const logLine = document.createElement('div');
    logLine.className = `prompt log-${type}`;
    logLine.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
    terminal.appendChild(logLine);
    terminal.scrollTop = terminal.scrollHeight;
    
    // Typewriter effect
    logLine.style.opacity = '0';
    setTimeout(() => {
        logLine.style.transition = 'opacity 0.5s';
        logLine.style.opacity = '1';
    }, 100);
}

async function launchTool(tool) {
    const btn = event.target.closest('.action-btn');
    const originalText = btn.innerHTML;
    
    // Button animation
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Running...';
    btn.style.transform = 'scale(0.95)';
    
    try {
        const response = await fetch(`/api/run/${tool}`);
        const data = await response.json();
        
        addLog(`${tool.toUpperCase()}: ${data.status}`, data.status);
        if (data.file) {
            addLog(`📁 Report: ${data.file} - <a href="/reports/${data.file}" target="_blank">Download</a>`);
        }
        
        // Success feedback
        btn.style.background = 'linear-gradient(45deg, #00ff88, #00cc66)';
        btn.innerHTML = '<i class="fas fa-check-circle"></i> Success';
        
    } catch (error) {
        addLog(`❌ ${tool} failed: ${error.message}`, 'error');
        btn.style.background = 'linear-gradient(45deg, #ff4757, #ff6b6b)';
        btn.innerHTML = '<i class="fas fa-times-circle"></i> Failed';
    }
    
    setTimeout(() => {
        btn.innerHTML = originalText;
        btn.style.transform = '';
        btn.style.background = '';
    }, 3000);
}

function editTarget() {
    document.getElementById('targetModal').style.display = 'block';
}

function closeModal() {
    document.getElementById('targetModal').style.display = 'none';
}

async function saveTarget() {
    const newTarget = document.getElementById('newTarget').value.trim();
    if (newTarget) {
        await fetch('/api/target', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({target: newTarget})
        });
        document.getElementById('targetIP').textContent = newTarget;
        addLog(`🎯 Target changed to ${newTarget}`);
        closeModal();
    }
}

function clearLogs() {
    terminal.innerHTML = '<div class="prompt">$ Terminal cleared</div>';
    logCount = 0;
}

function downloadReports() {
    window.open('/reports/', '_blank');
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Auto refresh logs
    setInterval(async () => {
        try {
            const res = await fetch('/api/logs');
            const data = await res.json();
            // Update terminal if new logs
        } catch(e) {}
    }, 2000);
    
    // Easter egg
    document.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') {
            launchTool('nmap');
        }
    });
});
