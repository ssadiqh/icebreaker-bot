// AI Icebreaker Bot - JavaScript

// API Base URL
const API_BASE = '/api';

// Elements
const errorMessage = document.getElementById('error-message');
const loading = document.getElementById('loading');
const factsSection = document.getElementById('facts-section');
const qaSection = document.getElementById('qa-section');
const mockSection = document.getElementById('mock-section');
const apiSection = document.getElementById('api-section');
const profileStatus = document.getElementById('profile-status');

// Track if profile is loaded
let isProfileLoaded = false;

// Data source radio buttons
document.querySelectorAll('input[name="data-source"]').forEach(radio => {
    radio.addEventListener('change', function() {
        if (this.value === 'mock') {
            mockSection.style.display = 'block';
            apiSection.style.display = 'none';
        } else {
            mockSection.style.display = 'none';
            apiSection.style.display = 'block';
        }
    });
});

/**
 * Load mock profile
 */
async function loadMockProfile() {
    try {
        showLoading(true);
        clearError();

        const response = await fetch(`${API_BASE}/load-profile`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                use_mock: true
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to load profile');
        }

        handleProfileLoaded(data);
    } catch (error) {
        showError(`Error loading profile: ${error.message}`);
        console.error('Error:', error);
    } finally {
        showLoading(false);
    }
}

/**
 * Load real LinkedIn profile
 */
async function loadRealProfile() {
    try {
        const linkedinUrl = document.getElementById('linkedin-url').value.trim();
        const apiKey = document.getElementById('api-key').value.trim();

        if (!linkedinUrl) {
            showError('Please enter a LinkedIn profile URL');
            return;
        }

        showLoading(true);
        clearError();

        const response = await fetch(`${API_BASE}/load-profile`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                use_mock: false,
                linkedin_url: linkedinUrl,
                api_key: apiKey
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to load profile');
        }

        handleProfileLoaded(data);
    } catch (error) {
        showError(`Error loading profile: ${error.message}`);
        console.error('Error:', error);
    } finally {
        showLoading(false);
    }
}

/**
 * Handle successful profile load
 */
function handleProfileLoaded(data) {
    isProfileLoaded = true;

    // Update profile status
    document.getElementById('profile-name').textContent = `📌 ${data.profile_name}`;
    document.getElementById('profile-headline').textContent = data.profile_headline;
    profileStatus.style.display = 'block';

    // Show next sections
    factsSection.style.display = 'block';
    qaSection.style.display = 'block';

    // Scroll to sections
    setTimeout(() => {
        factsSection.scrollIntoView({ behavior: 'smooth' });
    }, 300);

    showSuccess('Profile loaded successfully!');
}

/**
 * Generate interesting facts
 */
async function generateFacts() {
    if (!isProfileLoaded) {
        showError('Please load a profile first');
        return;
    }

    try {
        showLoading(true);
        clearError();

        const response = await fetch(`${API_BASE}/generate-facts`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to generate facts');
        }

        const factsOutput = document.getElementById('facts-output');
        factsOutput.innerHTML = `<strong>🎯 Icebreaker Facts:</strong>\n\n${data.facts}`;

        showSuccess('Facts generated successfully!');
    } catch (error) {
        showError(`Error generating facts: ${error.message}`);
        console.error('Error:', error);
    } finally {
        showLoading(false);
    }
}

/**
 * Ask question about the profile
 */
async function askQuestion() {
    if (!isProfileLoaded) {
        showError('Please load a profile first');
        return;
    }

    const questionInput = document.getElementById('question-input');
    const question = questionInput.value.trim();

    if (!question) {
        showError('Please enter a question');
        return;
    }

    try {
        showLoading(true);
        clearError();

        const response = await fetch(`${API_BASE}/ask-question`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question: question
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to answer question');
        }

        const qaOutput = document.getElementById('qa-output');
        const existingContent = qaOutput.textContent;
        const newContent = `Q: ${question}\nA: ${data.answer}\n${'—'.repeat(50)}\n${existingContent}`;
        qaOutput.textContent = newContent;

        // Clear input
        questionInput.value = '';
        questionInput.focus();

        showSuccess('Question answered!');
    } catch (error) {
        showError(`Error: ${error.message}`);
        console.error('Error:', error);
    } finally {
        showLoading(false);
    }
}

/**
 * UI Helper Functions
 */

function showLoading(show) {
    loading.style.display = show ? 'block' : 'none';
}

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
}

function showSuccess(message) {
    // Show brief success message
    const originalContent = errorMessage.textContent;
    errorMessage.textContent = `✓ ${message}`;
    errorMessage.style.display = 'block';
    errorMessage.style.borderColor = '#059669';
    errorMessage.style.backgroundColor = '#f0fdf4';
    errorMessage.style.color = '#166534';

    // Revert after 3 seconds
    setTimeout(() => {
        errorMessage.style.display = 'none';
        errorMessage.style.borderColor = '';
        errorMessage.style.backgroundColor = '';
        errorMessage.style.color = '';
        errorMessage.textContent = originalContent;
    }, 3000);
}

function clearError() {
    errorMessage.textContent = '';
    errorMessage.style.display = 'none';
}

/**
 * Keyboard shortcuts
 */
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + Enter to generate facts
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
        if (factsSection.style.display !== 'none') {
            event.preventDefault();
            generateFacts();
        }
    }
});

/**
 * Initialize
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('AI Icebreaker Bot loaded');
    // Check API health
    fetch(`${API_BASE}/health`)
        .then(r => r.json())
        .then(data => console.log('API Status:', data))
        .catch(err => console.error('API Error:', err));
});
