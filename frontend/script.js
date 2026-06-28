const API_BASE = 'http://localhost:8000';

const elements = {
    urlInput: document.getElementById('url'),
    stepsInput: document.getElementById('steps'),
    startBtn: document.getElementById('startBtn'),
    stopBtn: document.getElementById('stopBtn'),
    statusIndicator: document.getElementById('statusIndicator'),
    logOutput: document.getElementById('logOutput')
};

let isTesting = false;

function updateStatus(status, message) {
    const statusMap = {
        idle: { text: '● Idle', className: '' },
        running: { text: '▶ Running', className: 'status-running' },
        error: { text: '✗ Error', className: 'status-error' },
        success: { text: '✓ Success', className: 'status-success' }
    };
    
    const statusInfo = statusMap[status];
    elements.statusIndicator.textContent = statusInfo.text;
    elements.statusIndicator.className = `status-indicator ${statusInfo.className}`;
    
    if (message) {
        logMessage(message);
    }
}

function logMessage(message) {
    const timestamp = new Date().toLocaleTimeString();
    elements.logOutput.textContent += `\n[${timestamp}] ${message}`;
    elements.logOutput.scrollTop = elements.logOutput.scrollHeight;
}

function setTestingState(testing) {
    isTesting = testing;
    elements.startBtn.disabled = testing;
    elements.stopBtn.disabled = !testing;
    elements.urlInput.disabled = testing;
    elements.stepsInput.disabled = testing;
    
    updateStatus(testing ? 'running' : 'idle');
}

async function startTest() {
    if (isTesting) return;
    
    const url = elements.urlInput.value.trim();
    const steps = elements.stepsInput.value.trim();
    
    if (!steps) {
        alert('Please enter test steps');
        return;
    }
    
    setTestingState(true);
    logMessage('Starting test...');
    logMessage(`Testing URL: ${url}`);
    
    try {
        const response = await fetch(`${API_BASE}/start-test`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ steps, url })
        });
        
        const result = await response.json();
        
        if (result.success) {
            logMessage(result.message);
            updateStatus('success', 'Test completed successfully!');
        } else {
            logMessage(`ERROR at ${result.error_step}: ${result.error_log}`);
            updateStatus('error', 'Test failed with errors');
        }
    } catch (error) {
        logMessage(`API Error: ${error.message}`);
        updateStatus('error', 'Connection failed');
    } finally {
        setTestingState(false);
    }
}

async function stopTest() {
    if (!isTesting) return;
    
    logMessage('Stopping test...');
    
    try {
        await fetch(`${API_BASE}/stop-test`, { method: 'POST' });
        logMessage('Test stopped by user');
    } catch (error) {
        logMessage(`Stop error: ${error.message}`);
    }
    
    setTestingState(false);
}

// Event listeners
elements.startBtn.addEventListener('click', startTest);
elements.stopBtn.addEventListener('click', stopTest);

// Initialize
elements.logOutput.textContent = 'Ready to start test...\nBackend: http://localhost:8000';
updateStatus('idle');

// Example test steps for demo
elements.stepsInput.value = `Type your test steps...`;