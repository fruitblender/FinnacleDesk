"""Module 1: Gemini API client tests. LOCKED: don't change this file; add your own tests in a new file.

No API key is needed for most tests: they use mocked Gemini responses. Only the test marked "live" 
uses your real API key, and it runs only when you set RUN_LIVE=1.
"""

import os
from unittest.mock import Mock, patch, MagicMock
import pytest
from google.genai import types
from tenacity import RetryError

from gemini_client import call_gemini, GeminiAPIError


# Test successful API call with complete response
def test_successful_call_returns_reply_and_tokens():
    """Test that a successful Gemini call extracts reply text and token counts correctly."""
    mock_response = Mock()
    mock_response.text = "FinnacleDesk is a Finance help desk."
    mock_response.usage_metadata = Mock()
    mock_response.usage_metadata.prompt_token_count = 10
    mock_response.usage_metadata.candidates_token_count = 8
    mock_response.usage_metadata.total_token_count = 18
    
    with patch('gemini_client.genai.Client') as mock_client_class:
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.return_value = mock_response
        
        result = call_gemini("What is FinnacleDesk?", "You are a helpful assistant.")
        
        assert result["reply"] == "FinnacleDesk is a Finance help desk."
        assert result["usage_metadata"]["input_tokens"] == 10
        assert result["usage_metadata"]["output_tokens"] == 8
        assert result["usage_metadata"]["total_tokens"] == 18
        assert result["duration"] > 0
        assert isinstance(result["duration"], float)


# Test handling of missing response text
def test_missing_response_text_returns_empty_string():
    """Test that missing or None response.text returns empty string instead of failing."""
    mock_response = Mock()
    mock_response.text = None  # Simulate missing text
    mock_response.usage_metadata = Mock()
    mock_response.usage_metadata.prompt_token_count = 5
    mock_response.usage_metadata.candidates_token_count = 0
    mock_response.usage_metadata.total_token_count = 5
    
    with patch('gemini_client.genai.Client') as mock_client_class:
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.return_value = mock_response
        
        result = call_gemini("Test", "System")
        
        assert result["reply"] == ""
        assert result["usage_metadata"]["total_tokens"] == 5


# Test handling of missing token counts
def test_missing_token_metadata_returns_zeros():
    """Test that missing usage_metadata fields return 0 instead of causing errors."""
    mock_response = Mock()
    mock_response.text = "Response text"
    # Create usage_metadata without the token count attributes
    mock_response.usage_metadata = Mock(spec=[])  # Empty spec = no attributes
    
    with patch('gemini_client.genai.Client') as mock_client_class:
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.return_value = mock_response
        
        result = call_gemini("Test", "System")
        
        assert result["reply"] == "Response text"
        assert result["usage_metadata"]["input_tokens"] == 0
        assert result["usage_metadata"]["output_tokens"] == 0
        assert result["usage_metadata"]["total_tokens"] == 0


# Test API key validation
def test_missing_api_key_raises_error():
    """Test that missing GEMINI_API_KEY raises ValueError."""
    with patch.dict(os.environ, {}, clear=True):
        # Remove GEMINI_API_KEY from environment
        with pytest.raises(ValueError, match="GEMINI_API_KEY not found"):
            call_gemini("Test", "System")


# Test retry logic with transient failures
def test_retries_on_transient_failure():
    """Test that the function retries up to 3 times on failures."""
    mock_response = Mock()
    mock_response.text = "Success after retries"
    mock_response.usage_metadata = Mock()
    mock_response.usage_metadata.prompt_token_count = 5
    mock_response.usage_metadata.candidates_token_count = 10
    mock_response.usage_metadata.total_token_count = 15
    
    call_count = 0
    
    def side_effect(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count < 3:  # Fail first 2 times
            raise Exception("Transient error")
        return mock_response  # Succeed on 3rd attempt
    
    with patch('gemini_client.genai.Client') as mock_client_class:
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.side_effect = side_effect
        
        result = call_gemini("Test", "System")
        
        assert call_count == 3  # Should have tried 3 times
        assert result["reply"] == "Success after retries"


# Test exhausted retries raise GeminiAPIError
def test_exhausted_retries_raises_gemini_api_error():
    """Test that after 3 failed attempts, GeminiAPIError is raised."""
    # Mock the helper function to simulate retry exhaustion
    with patch('gemini_client._call_gemini_with_retry') as mock_retry_func:
        mock_retry_func.side_effect = RetryError(last_attempt=None)
        
        with pytest.raises(GeminiAPIError) as exc_info:
            call_gemini("Test", "System")
        
        error_msg = str(exc_info.value)
        assert "3 attempts" in error_msg or "retries" in error_msg.lower()


# Test that API key is never in error messages
def test_api_key_not_in_error_message():
    """Test that API key doesn't appear in error messages."""
    test_key = "test-secret-api-key-12345"
    
    with patch.dict(os.environ, {"GEMINI_API_KEY": test_key}):
        with patch('gemini_client.genai.Client') as mock_client_class:
            mock_client = Mock()
            mock_client_class.return_value = mock_client
            mock_client.models.generate_content.side_effect = Exception("API error")
            
            with pytest.raises(GeminiAPIError) as exc_info:
                call_gemini("Test", "System")
            
            error_msg = str(exc_info.value)
            assert test_key not in error_msg


# Test response structure
def test_response_has_required_structure():
    """Test that response dict has all required keys with correct types."""
    mock_response = Mock()
    mock_response.text = "Test response"
    mock_response.usage_metadata = Mock()
    mock_response.usage_metadata.prompt_token_count = 5
    mock_response.usage_metadata.candidates_token_count = 10
    mock_response.usage_metadata.total_token_count = 15
    
    with patch('gemini_client.genai.Client') as mock_client_class:
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.return_value = mock_response
        
        result = call_gemini("Test", "System")
        
        # Check required keys exist
        assert "reply" in result
        assert "usage_metadata" in result
        assert "duration" in result
        
        # Check types
        assert isinstance(result["reply"], str)
        assert isinstance(result["usage_metadata"], dict)
        assert isinstance(result["duration"], float)
        
        # Check usage_metadata structure
        assert "input_tokens" in result["usage_metadata"]
        assert "output_tokens" in result["usage_metadata"]
        assert "total_tokens" in result["usage_metadata"]
        assert isinstance(result["usage_metadata"]["input_tokens"], int)
        assert isinstance(result["usage_metadata"]["output_tokens"], int)
        assert isinstance(result["usage_metadata"]["total_tokens"], int)


@pytest.mark.live
def test_live_gemini_call():
    """Live test: Call real Gemini API and verify response."""
    result = call_gemini("What is 2+2?", "You are a helpful math assistant.")
    
    assert result["reply"]  # Should have non-empty reply
    assert result["usage_metadata"]["input_tokens"] > 0
    assert result["usage_metadata"]["output_tokens"] > 0
    assert result["usage_metadata"]["total_tokens"] > 0
    assert result["duration"] > 0
    print(f"\nLive test result: {result['reply'][:100]}...")
    print(f"Tokens: {result['usage_metadata']['total_tokens']}, Duration: {result['duration']:.2f}s")
