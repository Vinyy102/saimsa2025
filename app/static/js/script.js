// static/js/script.js

document.addEventListener('DOMContentLoaded', function() {
    // Initialize the application
    initTournamentManager();
    
    // Set up event listeners
    setupEventListeners();
    
    // Auto-update progress every 5 minutes instead of 30 seconds to reduce load
    setInterval(checkForUpdates, 300000); // 5 minutes = 300000ms
    
    // Ensure dropdown works properly
    setupDropdownHandlers();
});

function initTournamentManager() {
    console.log('Tournament Manager initialized');
    
    // Add visual enhancements to match cards
    enhanceMatchCards();
    
    // Add hover effects to team standings
    enhanceStandingsTable();
}

function setupEventListeners() {
    // Score input validation
    const scoreInputs = document.querySelectorAll('.score-input');
    scoreInputs.forEach(input => {
        input.addEventListener('input', validateScoreInput);
        input.addEventListener('keypress', preventNegativeInput);
    });
    
    // Form submission handling
    const scoreForms = document.querySelectorAll('.score-form form');
    scoreForms.forEach(form => {
        form.addEventListener('submit', handleScoreSubmission);
    });
    
    // Confirmation for destructive actions
    const clearButtons = document.querySelectorAll('form[onsubmit*="confirm"]');
    clearButtons.forEach(button => {
        button.addEventListener('submit', enhanceConfirmationDialog);
    });
    
    // Real-time progress indicator
    const progressFill = document.querySelector('.progress-fill');
    if (progressFill) {
        animateProgressBar(progressFill);
    }
}

function validateScoreInput(e) {
    const input = e.target;
    const value = parseInt(input.value);
    
    if (isNaN(value) || value < 0) {
        input.value = '';
    } else if (value > 100) {
        input.value = 100;
    }
}

function preventNegativeInput(e) {
    if (e.key === '-' || e.key === 'e' || e.key === 'E') {
        e.preventDefault();
    }
}

function handleScoreSubmission(e) {
    e.preventDefault();
    
    const form = e.target;
    const homeScoreInput = form.querySelector('input[name="home_score"]');
    const awayScoreInput = form.querySelector('input[name="away_score"]');
    const button = form.querySelector('button[type="submit"]');
    
    const homeScore = parseInt(homeScoreInput.value);
    const awayScore = parseInt(awayScoreInput.value);
    
    // Validate scores
    if (isNaN(homeScore) || isNaN(awayScore)) {
        showNotification('Please enter valid scores for both teams', 'error');
        return;
    }
    
    // Disable button to prevent double submission
    button.disabled = true;
    button.textContent = 'Updating...';
    
    // Show loading state
    const matchCard = form.closest('.match-card');
    matchCard.classList.add('updating');
    
    // Submit the form via AJAX for better UX
    fetch(form.action, {
        method: 'POST',
        body: new FormData(form),
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => {
        if (response.redirected) {
            window.location.href = response.url;
        } else if (response.ok) {
            return response.json();
        } else {
            throw new Error('Network response was not ok');
        }
    })
    .then(data => {
        if (data && data.success) {
            showNotification('Score updated successfully!', 'success');
            // Update UI without full page reload if possible
            updateMatchUI(matchCard, homeScore, awayScore);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error updating score. Please try again.', 'error');
        button.disabled = false;
        button.textContent = 'Update Score';
        matchCard.classList.remove('updating');
    });
}

function updateMatchUI(matchCard, homeScore, awayScore) {
    // Replace form with score display
    const scoreForm = matchCard.querySelector('.score-form');
    const scoreHTML = `
        <div class="match-score">
            ${homeScore} - ${awayScore}
        </div>
    `;
    scoreForm.innerHTML = scoreHTML;
    
    // Update match card styling
    matchCard.classList.remove('updating');
    matchCard.classList.add('completed');
    
    // Update progress bar
    updateProgressBar();
}

function updateProgressBar() {
    const progressFill = document.querySelector('.progress-fill');
    if (!progressFill) return;
    
    // Extract current progress from text
    const text = progressFill.textContent;
    const match = text.match(/(\d+)\/(\d+)/);
    
    if (match) {
        const completed = parseInt(match[1]) + 1;
        const total = parseInt(match[2]);
        const percentage = (completed / total) * 100;
        
        progressFill.style.width = `${percentage}%`;
        progressFill.textContent = `${completed}/${total} matches completed`;
        
        // Check if tournament is complete
        if (completed === total) {
            showTournamentCompleteMessage();
        }
    }
}

function animateProgressBar(progressFill) {
    const currentWidth = parseFloat(progressFill.style.width) || 0;
    progressFill.style.transition = 'width 0.5s ease-in-out';
    progressFill.style.width = `${currentWidth}%`;
}

function showTournamentCompleteMessage() {
    const completionMessage = document.querySelector('.completion-message');
    if (completionMessage) {
        completionMessage.style.animation = 'pulse 2s 3'; // Only pulse 3 times, not infinitely
        
        // Add CSS animation if not already present
        if (!document.querySelector('style#animations')) {
            const style = document.createElement('style');
            style.id = 'animations';
            style.textContent = `
                @keyframes pulse {
                    0% { transform: scale(1); }
                    50% { transform: scale(1.02); }
                    100% { transform: scale(1); }
                }
                .completion-message {
                    animation: pulse 2s 3;
                }
            `;
            document.head.appendChild(style);
        }
    }
}

function showNotification(message, type = 'info') {
    // Remove any existing notifications
    const existingNotification = document.querySelector('.notification');
    if (existingNotification) {
        existingNotification.remove();
    }
    
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <span>${message}</span>
        <button class="notification-close">&times;</button>
    `;
    
    // Add styles if not already present
    if (!document.querySelector('style#notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            .notification {
                position: fixed;
                top: 20px;
                right: 20px;
                padding: 15px 20px;
                border-radius: 5px;
                color: white;
                z-index: 1000;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                display: flex;
                align-items: center;
                justify-content: space-between;
                min-width: 300px;
                transform: translateX(100%);
                transition: transform 0.3s ease;
            }
            .notification-success { background-color: #28a745; }
            .notification-error { background-color: #dc3545; }
            .notification-info { background-color: #17a2b8; }
            .notification-warning { background-color: #ffc107; color: #212529; }
            .notification-close {
                background: none;
                border: none;
                color: inherit;
                font-size: 20px;
                cursor: pointer;
                margin-left: 15px;
            }
            .notification.show {
                transform: translateX(0);
            }
        `;
        document.head.appendChild(style);
    }
    
    // Add to page and animate in
    document.body.appendChild(notification);
    setTimeout(() => notification.classList.add('show'), 10);
    
    // Set up close button
    notification.querySelector('.notification-close').addEventListener('click', () => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    });
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.classList.remove('show');
            setTimeout(() => notification.remove(), 300);
        }
    }, 5000);
}

function enhanceMatchCards() {
    const matchCards = document.querySelectorAll('.match-card');
    matchCards.forEach(card => {
        // Add hover effect
        card.addEventListener('mouseenter', () => {
            card.style.transform = 'translateY(-2px)';
            card.style.boxShadow = '0 4px 8px rgba(0,0,0,0.15)';
        });
        
        card.addEventListener('mouseleave', () => {
            card.style.transform = '';
            card.style.boxShadow = '';
        });
        
        // Add click effect for completed matches
        if (card.classList.contains('completed')) {
            card.style.cursor = 'pointer';
            card.addEventListener('click', () => {
                const score = card.querySelector('.match-score').textContent;
                showNotification(`Match result: ${score}`, 'info');
            });
        }
    });
}

function enhanceStandingsTable() {
    const standingsRows = document.querySelectorAll('.standings-table tr');
    standingsRows.forEach(row => {
        if (row.classList.contains('qualified')) {
            row.addEventListener('mouseenter', () => {
                row.style.backgroundColor = '#c3e6cb';
            });
            
            row.addEventListener('mouseleave', () => {
                row.style.backgroundColor = '';
            });
            
            // Add tooltip for qualified teams
            row.setAttribute('title', 'Qualified for knockout stage');
        }
    });
}

function enhanceConfirmationDialog(e) {
    // You can enhance the native confirm dialog here
    // For now, we'll just use the browser's default
}

function checkForUpdates() {
    // This could be used to check for updates from other users
    // if you implement real-time features later
    console.log('Checking for updates...');
}

function setupDropdownHandlers() {
    // Ensure dropdown appears above all content
    const dropdown = document.getElementById('navDropdown');
    if (dropdown) {
        const dropdownButton = dropdown.querySelector('.dropdown-button');
        const dropdownContent = dropdown.querySelector('.dropdown-content');
        
        dropdownButton.addEventListener('click', function(e) {
            e.stopPropagation();
            dropdown.classList.toggle('active');
            
            // Ensure dropdown content has the highest z-index
            if (dropdown.classList.contains('active')) {
                dropdownContent.style.zIndex = '9999';
            }
        });
        
        // Close dropdown when clicking outside
        document.addEventListener('click', function(event) {
            if (!dropdown.contains(event.target)) {
                dropdown.classList.remove('active');
            }
        });
    }
}

// Utility function for making AJAX requests
function makeRequest(url, method = 'GET', data = null) {
    return fetch(url, {
        method: method,
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: data ? JSON.stringify(data) : null
    });
}

// Export functions for potential modular use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        initTournamentManager,
        setupEventListeners,
        validateScoreInput,
        handleScoreSubmission,
        showNotification
    };
}