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

// Profile input type radio buttons
document.querySelectorAll('input[name="profile-input-type"]').forEach(radio => {
    radio.addEventListener('change', function() {
        const formSection = document.getElementById('form-input-section');
        const mockSection = document.getElementById('mock-input-section');

        if (this.value === 'form') {
            formSection.style.display = 'block';
            mockSection.style.display = 'none';
        } else if (this.value === 'mock') {
            formSection.style.display = 'none';
            mockSection.style.display = 'block';
        }
    });
});

/**
 * Load profile from form input
 */
async function loadProfileFromForm() {
    try {
        // Get form values
        const profileData = {
            name: document.getElementById('profile-name').value.trim(),
            headline: document.getElementById('profile-headline').value.trim(),
            location: document.getElementById('profile-location').value.trim(),
            company: document.getElementById('profile-company').value.trim(),
            summary: document.getElementById('profile-summary').value.trim(),
            experience: parseExperience(document.getElementById('profile-experience').value),
            education: parseEducation(document.getElementById('profile-education').value),
            skills: parseSkills(document.getElementById('profile-skills').value)
        };

        // Validate required fields
        if (!profileData.name) {
            showError('Please enter at least a name');
            return;
        }

        showLoading(true);
        clearError();

        // Send to backend
        const response = await fetch(`${API_BASE}/load-profile`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                use_mock: false,
                profile_data: profileData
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
 * Parse experience from text
 */
function parseExperience(text) {
    if (!text.trim()) return [];

    return text.split('\n')
        .filter(line => line.trim())
        .map(line => {
            // Parse: "Title at Company (Duration)" or "Title at Company - Duration"
            const parts = line.split(/\bat\b|\s-\s/i);
            return {
                title: parts[0]?.trim() || 'Unknown',
                company: parts[1]?.trim()?.replace(/[()]/g, '') || 'Unknown',
                duration: parts[2]?.trim()?.replace(/[()]/g, '') || ''
            };
        });
}

/**
 * Parse education from text
 */
function parseEducation(text) {
    if (!text.trim()) return [];

    return text.split('\n')
        .filter(line => line.trim())
        .map(line => {
            // Parse: "Degree in Field from School (Year)"
            const degreeMatch = line.match(/^([^from]+?)\s+from\s+(.+?)(?:\((\d+)\))?$/i);
            if (degreeMatch) {
                return {
                    degree: degreeMatch[1].trim(),
                    school: degreeMatch[2].trim(),
                    year: degreeMatch[3] || ''
                };
            }
            // Fallback for simpler format
            return {
                degree: line.trim(),
                school: '',
                year: ''
            };
        });
}

/**
 * Parse skills from text
 */
function parseSkills(text) {
    if (!text.trim()) return [];

    return text.split(',')
        .map(skill => skill.trim())
        .filter(skill => skill);
}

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

    // Update profile status (use different IDs to avoid conflicts)
    document.getElementById('profile-status-name').textContent = `📌 ${data.profile_name}`;
    document.getElementById('profile-status-headline').textContent = data.profile_headline;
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
