// Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// State management
let tasks = [];
let nextTaskId = 1;

// DOM Elements
const taskForm = document.getElementById('task-form');
const jsonInput = document.getElementById('json-input');
const loadJsonBtn = document.getElementById('load-json-btn');
const analyzeBtn = document.getElementById('analyze-btn');
const suggestBtn = document.getElementById('suggest-btn');
const clearBtn = document.getElementById('clear-btn');
const loading = document.getElementById('loading');
const errorMessage = document.getElementById('error-message');
const resultsSection = document.getElementById('results-section');
const resultsContainer = document.getElementById('results-container');
const resultsInfo = document.getElementById('results-info');
const taskListPreview = document.getElementById('task-items');
const taskCount = document.getElementById('task-count');
const strategySelect = document.getElementById('strategy');
const strategyDescription = document.getElementById('strategy-description');

// Tab switching
const tabBtns = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.getAttribute('data-tab');
        
        // Update active tab button
        tabBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Update active tab content
        tabContents.forEach(content => {
            if (content.id === `${tabName}-tab`) {
                content.classList.add('active');
            } else {
                content.classList.remove('active');
            }
        });
    });
});

// Strategy descriptions
const strategyDescriptions = {
    'smart_balance': 'Balances urgency, importance, effort, and dependencies',
    'fastest_wins': 'Prioritizes quick, low-effort tasks for fast completion',
    'high_impact': 'Focuses on high-importance tasks regardless of other factors',
    'deadline_driven': 'Prioritizes tasks based primarily on due dates'
};

strategySelect.addEventListener('change', (e) => {
    strategyDescription.textContent = strategyDescriptions[e.target.value];
});

// Form submission
taskForm.addEventListener('submit', (e) => {
    e.preventDefault();
    
    const title = document.getElementById('title').value;
    const dueDate = document.getElementById('due-date').value;
    const estimatedHours = parseFloat(document.getElementById('estimated-hours').value);
    const importance = parseInt(document.getElementById('importance').value);
    const dependenciesInput = document.getElementById('dependencies').value;
    
    // Parse dependencies
    const dependencies = dependenciesInput
        .split(',')
        .map(d => parseInt(d.trim()))
        .filter(d => !isNaN(d));
    
    // Validate
    if (!title || !dueDate || !estimatedHours || !importance) {
        showError('Please fill in all required fields');
        return;
    }
    
    if (importance < 1 || importance > 10) {
        showError('Importance must be between 1 and 10');
        return;
    }
    
    if (estimatedHours <= 0) {
        showError('Estimated hours must be positive');
        return;
    }
    
    // Add task
    const task = {
        id: nextTaskId++,
        title,
        due_date: dueDate,
        estimated_hours: estimatedHours,
        importance,
        dependencies
    };
    
    tasks.push(task);
    updateTaskListPreview();
    taskForm.reset();
    hideError();
    
    showSuccess('Task added successfully!');
});

// Load JSON tasks
loadJsonBtn.addEventListener('click', () => {
    try {
        const jsonText = jsonInput.value.trim();
        if (!jsonText) {
            showError('Please paste JSON data');
            return;
        }
        
        const parsedTasks = JSON.parse(jsonText);
        
        if (!Array.isArray(parsedTasks)) {
            showError('JSON must be an array of tasks');
            return;
        }
        
        // Validate each task
        for (const task of parsedTasks) {
            if (!task.title || !task.due_date || !task.estimated_hours || !task.importance) {
                showError('Each task must have title, due_date, estimated_hours, and importance');
                return;
            }
        }
        
        // Assign IDs if not present
        parsedTasks.forEach(task => {
            if (!task.id) {
                task.id = nextTaskId++;
            } else {
                nextTaskId = Math.max(nextTaskId, task.id + 1);
            }
            if (!task.dependencies) {
                task.dependencies = [];
            }
        });
        
        tasks = parsedTasks;
        updateTaskListPreview();
        hideError();
        showSuccess(`Loaded ${tasks.length} tasks from JSON`);
        
    } catch (error) {
        showError(`Invalid JSON: ${error.message}`);
    }
});

// Analyze tasks
analyzeBtn.addEventListener('click', async () => {
    if (tasks.length === 0) {
        showError('Please add some tasks first');
        return;
    }
    
    const strategy = strategySelect.value;
    
    showLoading();
    hideError();
    resultsSection.classList.add('hidden');
    
    try {
        const response = await fetch(`${API_BASE_URL}/tasks/analyze/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                tasks: tasks,
                strategy: strategy
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Failed to analyze tasks');
        }
        
        const data = await response.json();
        displayAnalysisResults(data);
        
    } catch (error) {
        showError(`Error: ${error.message}`);
    } finally {
        hideLoading();
    }
});

// Get suggestions
suggestBtn.addEventListener('click', async () => {
    if (tasks.length === 0) {
        showError('Please add some tasks first');
        return;
    }
    
    const strategy = strategySelect.value;
    
    showLoading();
    hideError();
    resultsSection.classList.add('hidden');
    
    try {
        const response = await fetch(`${API_BASE_URL}/tasks/suggest/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                tasks: tasks,
                strategy: strategy,
                limit: 3
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Failed to get suggestions');
        }
        
        const data = await response.json();
        displaySuggestions(data);
        
    } catch (error) {
        showError(`Error: ${error.message}`);
    } finally {
        hideLoading();
    }
});

// Clear all tasks
clearBtn.addEventListener('click', () => {
    if (confirm('Are you sure you want to clear all tasks?')) {
        tasks = [];
        nextTaskId = 1;
        updateTaskListPreview();
        resultsSection.classList.add('hidden');
        hideError();
        showSuccess('All tasks cleared');
    }
});

// Update task list preview
function updateTaskListPreview() {
    taskCount.textContent = tasks.length;
    
    if (tasks.length === 0) {
        taskListPreview.innerHTML = '<p style="color: #64748b; text-align: center; padding: 20px;">No tasks added yet</p>';
        return;
    }
    
    taskListPreview.innerHTML = tasks.map(task => `
        <div class="task-item">
            <div class="task-item-info">
                <h4>${task.title}</h4>
                <p>Due: ${task.due_date} | Hours: ${task.estimated_hours} | Importance: ${task.importance}/10</p>
            </div>
            <div class="task-item-actions">
                <button onclick="removeTask(${task.id})">Remove</button>
            </div>
        </div>
    `).join('');
}

// Remove task
function removeTask(taskId) {
    tasks = tasks.filter(t => t.id !== taskId);
    updateTaskListPreview();
    showSuccess('Task removed');
}

// Display analysis results
function displayAnalysisResults(data) {
    resultsInfo.innerHTML = `
        <strong>Strategy:</strong> ${data.strategy.replace('_', ' ').toUpperCase()} | 
        <strong>Total Tasks:</strong> ${data.total_tasks} | 
        <strong>Sorted by Priority Score</strong>
    `;
    
    resultsContainer.innerHTML = data.tasks.map(task => createTaskCard(task)).join('');
    resultsSection.classList.remove('hidden');
}

// Display suggestions
function displaySuggestions(data) {
    resultsInfo.innerHTML = `
        <strong>${data.message}</strong><br>
        <small>Strategy: ${data.strategy.replace('_', ' ').toUpperCase()}</small>
    `;
    
    resultsContainer.innerHTML = data.suggestions.map(task => createTaskCard(task, true)).join('');
    resultsSection.classList.remove('hidden');
}

// Create task card HTML
function createTaskCard(task, isSuggestion = false) {
    const priorityClass = `priority-${task.priority_level.toLowerCase()}`;
    
    return `
        <div class="task-card">
            <div class="task-card-header">
                <div>
                    ${isSuggestion ? `<span class="suggestion-rank">${task.rank}</span>` : ''}
                    <h3 class="task-title">${task.title}</h3>
                </div>
                <div>
                    <span class="priority-badge ${priorityClass}">${task.priority_level}</span>
                </div>
            </div>
            
            <div class="task-score">
                Score: ${task.priority_score}
            </div>
            
            <div class="task-details">
                <div class="detail-item">
                    <span class="detail-label">Due Date</span>
                    <span class="detail-value">${task.due_date}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">Estimated Hours</span>
                    <span class="detail-value">${task.estimated_hours}h</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">Importance</span>
                    <span class="detail-value">${task.importance}/10</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">Dependencies</span>
                    <span class="detail-value">${task.dependencies.length > 0 ? task.dependencies.join(', ') : 'None'}</span>
                </div>
            </div>
            
            <div class="task-explanation">
                <strong>Why this priority?</strong><br>
                ${task.explanation}
            </div>
            
            ${isSuggestion ? `
                <div class="suggestion-reason">
                    💡 <strong>Suggestion:</strong> ${task.suggestion_reason}
                </div>
            ` : ''}
        </div>
    `;
}

// UI Helper functions
function showLoading() {
    loading.classList.remove('hidden');
}

function hideLoading() {
    loading.classList.add('hidden');
}

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');
    setTimeout(() => {
        errorMessage.classList.add('hidden');
    }, 5000);
}

function hideError() {
    errorMessage.classList.add('hidden');
}

function showSuccess(message) {
    // Create temporary success message
    const successDiv = document.createElement('div');
    successDiv.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #10b981;
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        z-index: 1000;
        animation: slideIn 0.3s ease-out;
    `;
    successDiv.textContent = message;
    document.body.appendChild(successDiv);
    
    setTimeout(() => {
        successDiv.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => successDiv.remove(), 300);
    }, 3000);
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Initialize
updateTaskListPreview();