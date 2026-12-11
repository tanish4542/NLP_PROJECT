"""
Fetch and extract text content from web pages.
"""
import ipaddress
import socket
import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict
from cache import cache
import re
from urllib.parse import urlparse


MAX_DOWNLOAD_BYTES = 1024 * 1024
MAX_REDIRECTS = 3


def is_safe_public_url(url: str) -> bool:
    if not isinstance(url, str):
        return False
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False
    try:
        addresses = socket.getaddrinfo(parsed.hostname, None)
    except socket.gaierror:
        return False
    if not addresses:
        return False
    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            return False
    return True

def fetch_and_extract(url: str) -> Dict[str, Optional[str]]:
    """
    Fetch a webpage and extract its text content.
    
    Returns:
        Dict with 'text' (extracted content) and 'snippet' (first paragraph)
    """
    if not is_safe_public_url(url):
        return {
            'text': None,
            'snippet': None,
            'preview_unavailable': True
        }

    cached = cache.get('page_text', url)
    if cached:
        return cached

    # Use a bounded BeautifulSoup request. Redirects are followed manually
    # so every destination is checked before its content is downloaded.
    current_url = url
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        for _ in range(MAX_REDIRECTS + 1):
            if not is_safe_public_url(current_url):
                break
            response = requests.get(
                current_url,
                headers=headers,
                timeout=1.5,
                allow_redirects=False,
                stream=True,
            )
            if response.is_redirect or response.is_permanent_redirect:
                location = response.headers.get("Location")
                if not location:
                    break
                current_url = requests.compat.urljoin(current_url, location)
                continue
            response.raise_for_status()
            content = response.raw.read(MAX_DOWNLOAD_BYTES + 1)
            if len(content) > MAX_DOWNLOAD_BYTES:
                break

            soup = BeautifulSoup(content, 'html.parser')

            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()

            main_content = soup.find('main') or soup.find('article') or soup.find('body')
            if main_content:
                text = main_content.get_text(separator=' ', strip=True)
                text = preprocess_text(text)

                if len(text.strip()) > 100:
                    snippet = extract_snippet(text, 300)
                    result = {
                        'text': text,
                        'snippet': snippet,
                        'preview_unavailable': False
                    }
                    cache.set('page_text', url, result)
                    return result
            break
    except Exception as e:
        print(f"[FETCHER] BeautifulSoup fallback failed for {url}: {str(e)}")
    
    # If all extraction methods fail
    result = {
        'text': None,
        'snippet': None,
        'preview_unavailable': True
    }
    cache.set('page_text', url, result)
    return result

def preprocess_text(text: str) -> str:
    """
    Preprocess text: lowercase, remove excessive whitespace.
    Keep content intact, just normalize.
    """
    if not text:
        return ""
    
    # Lowercase
    text = text.lower()
    
    # Remove excessive whitespace but keep single spaces
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    return text

def extract_snippet(text: str, max_length: int = 300) -> Optional[str]:
    """
    Extract a snippet from text (first relevant passage).
    """
    if not text:
        return None
    
    # Take first max_length characters, but try to end at sentence boundary
    if len(text) <= max_length:
        return text
    
    snippet = text[:max_length]
    # Try to find last sentence boundary
    last_period = snippet.rfind('.')
    last_exclamation = snippet.rfind('!')
    last_question = snippet.rfind('?')
    
    last_boundary = max(last_period, last_exclamation, last_question)
    if last_boundary > max_length * 0.5:  # Only use boundary if it's not too early
        snippet = snippet[:last_boundary + 1]
    else:
        snippet = snippet.rstrip() + "..."
    
    return snippet

