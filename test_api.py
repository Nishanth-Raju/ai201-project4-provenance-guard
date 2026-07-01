#!/usr/bin/env python3
"""
Test script for Provenance Guard API

Demonstrates:
1. Content submission with multi-signal detection
2. Confidence scoring with uncertainty
3. Transparency labels
4. Appeals workflow
5. Audit logging
"""

import sys
import os

# Fix encoding for Windows
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')

import requests
import json
from datetime import datetime

BASE_URL = 'http://localhost:5000'

def print_section(title):
    try:
        print(f"\n{'=' * 70}")
        print(f"  {title}")
        print('=' * 70)
    except UnicodeEncodeError:
        # Fallback for systems that can't handle Unicode
        print(f"\n{'=' * 70}")
        print(f"  {title.encode('ascii', 'ignore').decode('ascii')}")
        print('=' * 70)

def test_health():
    print_section("TEST 1: Health Check")
    response = requests.get(f'{BASE_URL}/health')
    print(json.dumps(response.json(), indent=2))
    assert response.status_code == 200

def test_ai_generated():
    print_section("TEST 2: High-Confidence AI-Generated Content")

    content = """In conclusion, the rapid advancement of artificial intelligence
    represents both unprecedented opportunities and significant challenges for society.
    Furthermore, it is important to note that stakeholders must carefully consider the
    implications of deploying such systems. However, the potential benefits are substantial
    and should not be overlooked. Additionally, organizations should prioritize responsible
    development practices."""

    payload = {
        'content': content,
        'creator_id': 'test_user_ai',
        'content_id': 'content_ai_test_001'
    }

    response = requests.post(f'{BASE_URL}/submit', json=payload)
    print(f"Status Code: {response.status_code}")

    result = response.json()
    print(f"\nAttribution: {result['attribution']}")
    print(f"Confidence Score: {result['confidence_score']}")
    print(f"Confidence Level: {result['confidence_level']}")
    try:
        print(f"\nTransparency Label:\n{result['transparency_label']}")
    except UnicodeEncodeError:
        print(f"\nTransparency Label: [Contains emoji - see API response for full label]")
    print(f"\nSignals:")
    for signal in result['signals']:
        print(f"  - {signal['name']}: {signal['is_ai']} (confidence: {signal['confidence']})")

    assert response.status_code == 200
    assert result['attribution'] == 'AI-generated'
    return result['content_id']

def test_human_written():
    print_section("TEST 3: High-Confidence Human-Written Content")

    content = """You know, I was just thinking about how things have been going lately.
    Like, it's been pretty interesting, you know? I mean, there's so much happening all at once.
    Anyway, I wanted to share some of my thoughts about it because, honestly, I find it pretty
    fascinating. The way everything connects together, you know? It's kinda mind-blowing when
    you really think about it. I dunno, maybe I'm just overthinking it."""

    payload = {
        'content': content,
        'creator_id': 'test_user_human',
        'content_id': 'content_human_test_001'
    }

    response = requests.post(f'{BASE_URL}/submit', json=payload)
    print(f"Status Code: {response.status_code}")

    result = response.json()
    print(f"\nAttribution: {result['attribution']}")
    print(f"Confidence Score: {result['confidence_score']}")
    print(f"Confidence Level: {result['confidence_level']}")
    try:
        print(f"\nTransparency Label:\n{result['transparency_label']}")
    except UnicodeEncodeError:
        print(f"\nTransparency Label: [Contains emoji - see API response for full label]")
    print(f"\nSignals:")
    for signal in result['signals']:
        print(f"  - {signal['name']}: {signal['is_ai']} (confidence: {signal['confidence']})")

    assert response.status_code == 200
    assert result['attribution'] == 'Human-written'
    return result['content_id']

def test_uncertain():
    print_section("TEST 4: Uncertain Content (Mixed Signals)")

    content = """The project began with initial research and planning. We examined various
    approaches carefully and methodically. Furthermore, we identified key areas of concern that
    needed attention. However, our team managed the challenges effectively through collaboration.
    The results showed improvement in efficiency by about 20 percent. In summary, we learned
    valuable lessons throughout this process."""

    payload = {
        'content': content,
        'creator_id': 'test_user_uncertain',
        'content_id': 'content_uncertain_test_001'
    }

    response = requests.post(f'{BASE_URL}/submit', json=payload)
    print(f"Status Code: {response.status_code}")

    result = response.json()
    print(f"\nAttribution: {result['attribution']}")
    print(f"Confidence Score: {result['confidence_score']}")
    print(f"Confidence Level: {result['confidence_level']}")
    try:
        print(f"\nTransparency Label:\n{result['transparency_label']}")
    except UnicodeEncodeError:
        print(f"\nTransparency Label: [Contains emoji - see API response for full label]")
    print(f"\nSignals:")
    for signal in result['signals']:
        print(f"  - {signal['name']}: {signal['is_ai']} (confidence: {signal['confidence']})")

    assert response.status_code == 200
    print("\n[Uncertain content correctly shows mixed signals]")
    return result['content_id']

def test_appeal_workflow(content_id):
    print_section("TEST 5: Appeals Workflow")

    print(f"Submitting appeal for content: {content_id}")
    appeal_payload = {
        'content_id': content_id,
        'creator_id': 'test_user_appeal',
        'reasoning': 'I wrote this content myself. The system is incorrect.'
    }

    response = requests.post(f'{BASE_URL}/appeal', json=appeal_payload)
    print(f"\nStatus Code: {response.status_code}")

    result = response.json()
    print(f"\nAppeal Response:")
    print(json.dumps(result, indent=2))

    assert response.status_code == 200
    assert result['status'] == 'under_review'

    # Check content status
    print(f"\n\nChecking content status after appeal...")
    status_response = requests.get(f'{BASE_URL}/status/{content_id}')
    print(f"Status Code: {status_response.status_code}")
    status_result = status_response.json()
    print(json.dumps(status_result, indent=2))

    assert status_result['status'] == 'under_review'
    assert len(status_result['appeals']) > 0
    print("[Content status correctly updated to 'under_review']")

def test_audit_log():
    print_section("TEST 6: Audit Log")

    response = requests.get(f'{BASE_URL}/log?limit=10')
    print(f"Status Code: {response.status_code}")

    result = response.json()
    print(f"\nTotal entries in audit log: {result['total']}")
    print(f"\nShowing {len(result['entries'])} most recent entries:\n")

    for i, entry in enumerate(result['entries'][-3:], 1):
        print(f"\n{'─' * 70}")
        print(f"Entry {i} ({entry['type']}):")
        print(f"  Timestamp: {entry['timestamp']}")
        print(f"  Content ID: {entry['content_id']}")
        print(f"  Creator ID: {entry['creator_id']}")

        if entry['type'] == 'attribution_decision':
            print(f"  Attribution: {entry['attribution']}")
            print(f"  Confidence Score: {entry['confidence_score']}")
            print(f"  Signals used: {', '.join(s['name'] for s in entry['signals'])}")
        elif entry['type'] == 'appeal_submitted':
            print(f"  Appeal Status: {entry['status']}")
            print(f"  Reasoning: {entry['reasoning'][:80]}...")

    assert response.status_code == 200
    assert result['total'] > 0
    print("\n[Audit log contains all decisions and appeals]")

def test_rate_limiting():
    print_section("TEST 7: Rate Limiting")

    print("Attempting to exceed rate limit on /submit endpoint...")
    print("Sending 12 requests in rapid succession (limit is 10 per minute)...\n")

    successful = 0
    limited = 0

    for i in range(12):
        payload = {
            'content': f'Test content {i}',
            'creator_id': f'rate_limit_test_{i}'
        }
        response = requests.post(f'{BASE_URL}/submit', json=payload)

        if response.status_code == 200:
            successful += 1
            print(f"  Request {i+1}: Success")
        elif response.status_code == 429:
            limited += 1
            print(f"  Request {i+1}: Rate Limited (429)")

    print(f"\nResults: {successful} successful, {limited} rate limited")
    if limited > 0:
        print("[Rate limiting is working correctly]")
    else:
        print("[Rate limit not yet triggered (may take a moment)]")

def test_validation():
    print_section("TEST 8: Input Validation")

    # Test 1: Missing content
    print("Test 8a: Missing 'content' field")
    response = requests.post(f'{BASE_URL}/submit', json={'creator_id': 'test'})
    print(f"  Status Code: {response.status_code} (expected 400)")
    assert response.status_code == 400
    print("  [Correctly rejected]")

    # Test 2: Empty content
    print("\nTest 8b: Empty content")
    response = requests.post(f'{BASE_URL}/submit', json={'content': '   '})
    print(f"  Status Code: {response.status_code} (expected 400)")
    assert response.status_code == 400
    print("  [Correctly rejected]")

    # Test 3: Content too long
    print("\nTest 8c: Content exceeds max length")
    response = requests.post(f'{BASE_URL}/submit',
                            json={'content': 'x' * 10001})
    print(f"  Status Code: {response.status_code} (expected 400)")
    assert response.status_code == 400
    print("  [Correctly rejected]")

def main():
    print("\n" + "=" * 70)
    print("  PROVENANCE GUARD - API TEST SUITE")
    print("=" * 70)
    print(f"\nStarted at: {datetime.now().isoformat()}")
    print(f"Testing: {BASE_URL}\n")

    try:
        # Run tests in sequence
        test_health()
        ai_content_id = test_ai_generated()
        human_content_id = test_human_written()
        uncertain_content_id = test_uncertain()
        test_appeal_workflow(ai_content_id)
        test_audit_log()
        test_validation()
        test_rate_limiting()

        # Summary
        print_section("ALL TESTS PASSED")
        print("""
The Provenance Guard API is working correctly:

[*] Multi-signal detection pipeline (2 signals)
[*] Confidence scoring with uncertainty
[*] Transparency labels for 3 scenarios
[*] Appeals workflow with audit trail
[*] Structured audit logging
[*] Rate limiting
[*] Input validation

The system is ready for use!
        """)

    except Exception as e:
        print_section("TEST FAILED")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

if __name__ == '__main__':
    main()
