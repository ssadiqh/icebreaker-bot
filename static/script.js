// AI Icebreaker Bot - JavaScript

// API Base URL
const API_BASE = '/api';

// Elements
const errorMessage = document.getElementById('error-message');
const loading = document.getElementById('loading');
const factsSection = document.getElementById('facts-section');
const qaSection = document.getElementById('qa-section');
const profileStatus = document.getElementById('profile-status');

// Track if profile is loaded
let isProfileLoaded = false;

/**
 * Parse resume text and extract profile information
 */
function parseResume(resumeText) {
    if (!resumeText.trim()) {
        throw new Error('Resume text cannot be empty');
    }

    const lines = resumeText.split('\n').filter(line => line.trim());

    // Extract name (usually first line)
    const firstLine = lines[0] || 'Unknown';
    const name = firstLine.split('|')[0]?.trim() || firstLine;

    // Extract headline and location (might be in first line)
    let headline = '';
    let location = '';
    if (firstLine.includes('|')) {
        const parts = firstLine.split('|');
        headline = parts[1]?.trim() || '';
        location = parts[2]?.trim() || '';
    }

    // Extract sections
    const experienceLines = [];
    const educationLines = [];
    const skillsLines = [];
    let currentSection = '';

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].toLowerCase();

        // Detect sections
        if (line.includes('experience') || line.includes('work')) {
            currentSection = 'experience';
            continue;
        } else if (line.includes('education')) {
            currentSection = 'education';
            continue;
        } else if (line.includes('skill')) {
            currentSection = 'skills';
            continue;
        }

        // Add content to appropriate section
        const content = lines[i].trim();
        if (content && !content.includes(':')) {
            if (currentSection === 'experience' && (content.includes('-') || content.includes('at') || content.includes('•'))) {
                experienceLines.push(content.replace(/^[•\-*]\s*/, ''));
            } else if (currentSection === 'education' && (content.toLowerCase().includes('university') || content.toLowerCase().includes('college') || content.toLowerCase().includes('school') || content.toLowerCase().includes('degree'))) {
                educationLines.push(content.replace(/^[•\-*]\s*/, ''));
            } else if (currentSection === 'skills') {
                skillsLines.push(content.replace(/^[•\-*]\s*/, ''));
            }
        }
    }

    // Extract skills from skill lines
    const skills = [];
    skillsLines.forEach(line => {
        skills.push(...line.split(',').map(s => s.trim()).filter(s => s && s.length < 50));
    });

    // Create profile object
    const profile = {
        name: name || 'Professional',
        headline: headline || 'Professional',
        location: location || '',
        summary: resumeText.substring(0, 500),
        experience: experienceLines.slice(0, 5),
        education: educationLines.slice(0, 3),
        skills: skills.slice(0, 20)
    };

    return profile;
}

/**
 * Load profile from resume text
 */
async function loadProfileFromResume() {
    try {
        const resumeText = document.getElementById('resume-text').value;

        if (!resumeText.trim()) {
            showError('Please paste your resume or bio');
            return;
        }

        showLoading(true);
        clearError();

        // Parse resume locally
        const profileData = parseResume(resumeText);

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
 * Handle successful profile load
 */
function handleProfileLoaded(data) {
    isProfileLoaded = true;

    // Update profile status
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
