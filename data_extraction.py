"""
LinkedIn profile data extraction module
Supports mock data loading (primary) and real API calls (optional)
"""

import json
import logging
import time
from typing import Dict, Any, Optional
import requests
import config

logger = logging.getLogger(config.LOGGER_NAME)


def extract_linkedin_profile(
    linkedin_profile_url: str = "",
    api_key: Optional[str] = None,
    use_mock: bool = True
) -> Dict[str, Any]:
    """
    Extracts LinkedIn profile data either from mock data or via API.

    This function provides two options for getting LinkedIn profile data:
    1. Mock data: Uses pre-loaded profile JSON (recommended, no API needed)
    2. Real API: Fetches actual profile data (requires API key)

    Args:
        linkedin_profile_url: LinkedIn profile URL (for API calls).
                             Ignored when use_mock=True.
        api_key: API key for real API calls (if not using mock data).
        use_mock: If True, uses pre-loaded mock data. Default is True.

    Returns:
        Dictionary containing the LinkedIn profile data.
        Returns fallback mock data if anything fails.

    Example:
        # Use mock data (recommended)
        profile = extract_linkedin_profile(use_mock=True)

        # Use real API (requires API key)
        profile = extract_linkedin_profile(
            linkedin_profile_url="https://linkedin.com/in/...",
            api_key="your-api-key",
            use_mock=False
        )
    """
    start_time = time.time()

    try:
        if use_mock:
            logger.info("Extracting LinkedIn profile using mock data...")
            return _extract_mock_profile()
        else:
            logger.info("Extracting LinkedIn profile from API...")
            if not api_key:
                raise ValueError("API key is required when use_mock=False")
            return _extract_via_api(linkedin_profile_url, api_key)

    except Exception as e:
        logger.error(f"Error extracting profile: {e}")
        logger.info("Falling back to default mock profile")
        return config.FALLBACK_MOCK_PROFILE


def _extract_mock_profile() -> Dict[str, Any]:
    """
    Loads mock LinkedIn profile data from a remote URL.

    The mock data is stored in a GitHub repository to simulate
    fetching real LinkedIn profile data without requiring an API key.

    Returns:
        Dictionary with mock LinkedIn profile data.
    """
    try:
        logger.info(f"Loading mock data from: {config.MOCK_DATA_URL}")
        response = requests.get(config.MOCK_DATA_URL, timeout=10)

        if response.status_code == 200:
            data = response.json()
            logger.info(f"Successfully loaded mock profile for {data.get('name', 'Unknown')}")
            return data
        else:
            logger.warning(f"Failed to load mock data: HTTP {response.status_code}")
            return config.FALLBACK_MOCK_PROFILE

    except requests.exceptions.RequestException as e:
        logger.warning(f"Network error loading mock data: {e}")
        logger.info("Using fallback mock profile")
        return config.FALLBACK_MOCK_PROFILE
    except json.JSONDecodeError as e:
        logger.warning(f"JSON parse error in mock data: {e}")
        return config.FALLBACK_MOCK_PROFILE


def _extract_via_api(
    linkedin_profile_url: str,
    api_key: str
) -> Dict[str, Any]:
    """
    Extracts LinkedIn profile data via API call.

    Note: This example uses the Proxycurl API, but you can adapt it
    to work with other LinkedIn data providers.

    API Options (update credentials as needed):
    1. Proxycurl: https://nubela.co/proxycurl
    2. RapidAPI LinkedIn profiles
    3. Custom API endpoint

    Args:
        linkedin_profile_url: The LinkedIn profile URL to extract.
        api_key: API key for authentication.

    Returns:
        Processed LinkedIn profile data.
    """
    try:
        api_endpoint = "https://nubela.co/proxycurl/api/v2/linkedin"
        headers = {
            "Authorization": f"Bearer {api_key}"
        }
        params = {
            "url": linkedin_profile_url,
            "fallback_to_cache": "on-error",
            "use_cache": "if-present",
            "skills": "include",
            "inferred_salary": "include",
            "personal_email": "include",
            "personal_contact_number": "include"
        }

        logger.info(f"Sending API request to: {api_endpoint}")
        response = requests.get(api_endpoint, headers=headers, params=params, timeout=10)

        if response.status_code == 200:
            data = response.json()
            # Clean the data
            data = _clean_profile_data(data)
            logger.info(f"Successfully extracted profile via API")
            return data
        else:
            logger.error(f"API request failed: HTTP {response.status_code}")
            logger.error(f"Response: {response.text}")
            return {}

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error in API call: {e}")
        return {}
    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error in API response: {e}")
        return {}


def _clean_profile_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Cleans LinkedIn profile data by removing empty values and unwanted fields.

    Args:
        data: Raw profile data from API.

    Returns:
        Cleaned profile data dictionary.
    """
    # Remove empty values
    cleaned = {
        k: v
        for k, v in data.items()
        if v not in ([], "", None) and k not in [
            "people_also_viewed",
            "certifications",
            "profile_pic_url"
        ]
    }

    # Remove profile picture URLs from groups
    if cleaned.get("groups"):
        for group_dict in cleaned.get("groups", []):
            group_dict.pop("profile_pic_url", None)

    logger.debug("Profile data cleaned")
    return cleaned


def load_profile_from_file(file_path: str) -> Dict[str, Any]:
    """
    Loads LinkedIn profile data from a local JSON file.

    Useful for testing or when you have pre-downloaded profiles.

    Args:
        file_path: Path to the JSON file containing profile data.

    Returns:
        Profile data dictionary.
    """
    try:
        logger.info(f"Loading profile from file: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logger.info(f"Successfully loaded profile from {file_path}")
        return data
    except FileNotFoundError:
        logger.error(f"Profile file not found: {file_path}")
        return config.FALLBACK_MOCK_PROFILE
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in profile file: {e}")
        return config.FALLBACK_MOCK_PROFILE


def save_profile_to_file(profile_data: Dict[str, Any], file_path: str) -> bool:
    """
    Saves profile data to a local JSON file.

    Useful for caching or sharing profile data.

    Args:
        profile_data: Profile data dictionary.
        file_path: Path where to save the JSON file.

    Returns:
        True if successful, False otherwise.
    """
    try:
        logger.info(f"Saving profile to file: {file_path}")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(profile_data, f, indent=2)
        logger.info(f"Profile saved to {file_path}")
        return True
    except Exception as e:
        logger.error(f"Error saving profile to file: {e}")
        return False


if __name__ == "__main__":
    # Test script
    print("Testing data extraction...\n")

    print("1. Loading mock profile...")
    profile = extract_linkedin_profile(use_mock=True)
    print(f"   Loaded profile for: {profile.get('name', 'Unknown')}")
    print(f"   Profile keys: {list(profile.keys())[:5]}...")

    # Save for later use
    print("\n2. Saving profile to file...")
    save_profile_to_file(profile, "sample_profile.json")

    # Load from file
    print("\n3. Loading profile from file...")
    loaded_profile = load_profile_from_file("sample_profile.json")
    print(f"   Loaded: {loaded_profile.get('name', 'Unknown')}")

    print("\n✓ Data extraction working!")
