"""
Flask web application for AI Icebreaker Bot
Provides REST API and web interface for generating icebreakers
"""

import logging
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import config
from data_extraction import extract_linkedin_profile, save_profile_to_file
from data_processing import process_profile_for_rag
from query_engine import generate_initial_facts, answer_user_question

# Setup logging
logger = logging.getLogger(config.LOGGER_NAME)

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Global variable to store the current index
current_index = None
current_profile = None


@app.route('/')
def home():
    """Render the home page."""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'message': 'AI Icebreaker Bot is running',
        'index_loaded': current_index is not None
    })


@app.route('/api/load-profile', methods=['POST'])
def load_profile():
    """
    Load a profile and prepare it for querying.

    Request body (Option 1 - User-provided profile):
    {
        "use_mock": false,
        "profile_data": {
            "name": "John Smith",
            "headline": "Senior Engineer",
            "location": "San Francisco",
            "company": "Google",
            "summary": "...",
            "experience": [...],
            "education": [...],
            "skills": [...]
        }
    }

    Request body (Option 2 - Mock data):
    {
        "use_mock": true
    }

    Request body (Option 3 - LinkedIn API):
    {
        "use_mock": false,
        "linkedin_url": "https://linkedin.com/in/...",
        "api_key": "..."
    }

    Returns:
        JSON with success status and profile information
    """
    try:
        data = request.get_json()
        use_mock = data.get('use_mock', True)

        logger.info(f"Loading profile (use_mock={use_mock})")

        # Option 1: User-provided profile data from form
        if not use_mock and 'profile_data' in data:
            logger.info("Using user-provided profile data from form")
            profile = data.get('profile_data', {})

        # Option 2: Mock data
        elif use_mock:
            logger.info("Using mock profile data")
            profile = extract_linkedin_profile(use_mock=True)

        # Option 3: LinkedIn API (if credentials available)
        else:
            logger.info("Fetching from API")
            profile = extract_linkedin_profile(
                linkedin_profile_url=data.get('linkedin_url', ''),
                api_key=data.get('api_key'),
                use_mock=False
            )

        if not profile:
            return jsonify({
                'success': False,
                'error': 'Failed to load profile'
            }), 400

        # Process for RAG
        logger.info("Processing profile for RAG...")
        global current_index, current_profile
        current_index = process_profile_for_rag(profile)
        current_profile = profile

        if not current_index:
            return jsonify({
                'success': False,
                'error': 'Failed to process profile'
            }), 400

        return jsonify({
            'success': True,
            'profile_name': profile.get('name', 'Unknown'),
            'profile_headline': profile.get('headline', 'N/A'),
            'message': 'Profile loaded and indexed successfully'
        })

    except Exception as e:
        logger.error(f"Error loading profile: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/generate-facts', methods=['POST'])
def generate_facts():
    """
    Generate interesting facts about the loaded profile.

    Returns:
        JSON with generated facts
    """
    try:
        if not current_index:
            return jsonify({
                'success': False,
                'error': 'No profile loaded. Load a profile first.'
            }), 400

        logger.info("Generating facts...")
        facts = generate_initial_facts(current_index)

        return jsonify({
            'success': True,
            'facts': facts
        })

    except Exception as e:
        logger.error(f"Error generating facts: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/ask-question', methods=['POST'])
def ask_question():
    """
    Answer a question about the loaded profile.

    Request body:
    {
        "question": "What are their top skills?"
    }

    Returns:
        JSON with the answer
    """
    try:
        if not current_index:
            return jsonify({
                'success': False,
                'error': 'No profile loaded. Load a profile first.'
            }), 400

        data = request.get_json()
        question = data.get('question', '').strip()

        if not question:
            return jsonify({
                'success': False,
                'error': 'Question cannot be empty'
            }), 400

        logger.info(f"Answering question: {question}")
        response = answer_user_question(current_index, question)

        return jsonify({
            'success': True,
            'question': question,
            'answer': response.response
        })

    except Exception as e:
        logger.error(f"Error answering question: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/profile-info', methods=['GET'])
def profile_info():
    """Get information about the currently loaded profile."""
    if not current_profile:
        return jsonify({
            'success': False,
            'error': 'No profile loaded'
        }), 400

    return jsonify({
        'success': True,
        'profile': {
            'name': current_profile.get('name'),
            'headline': current_profile.get('headline'),
            'location': current_profile.get('location'),
            'summary': current_profile.get('summary')
        }
    })


@app.route('/api/save-profile', methods=['POST'])
def save_profile():
    """Save the current profile to a file."""
    try:
        if not current_profile:
            return jsonify({
                'success': False,
                'error': 'No profile loaded'
            }), 400

        data = request.get_json()
        file_path = data.get('file_path', 'profile.json')

        success = save_profile_to_file(current_profile, file_path)

        if success:
            return jsonify({
                'success': True,
                'message': f'Profile saved to {file_path}'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to save profile'
            }), 500

    except Exception as e:
        logger.error(f"Error saving profile: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    logger.error(f"Server error: {error}")
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    logger.info(f"Starting AI Icebreaker Bot on {config.FLASK_HOST}:{config.FLASK_PORT}")
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG
    )
