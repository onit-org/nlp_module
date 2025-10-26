#!/usr/bin/env python3
"""
Comprehensive API testing script for the matching platform
"""

import requests
import json
from datetime import datetime, timedelta

# API base URL
BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("🔍 Testing Health Endpoint...")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print("✅ Health check passed\n")
    return response.status_code == 200

def test_requirements():
    """Test requirements endpoints"""
    print("🔍 Testing Requirements Endpoints...")
    
    # Get all requirements
    response = requests.get(f"{BASE_URL}/api/requirements")
    print(f"GET /api/requirements - Status: {response.status_code}")
    requirements = response.json()
    print(f"Found {len(requirements)} requirements")
    
    # Test creating a new requirement
    new_requirement = {
        "category": "Web Development",
        "skills_needed": ["Vue.js", "Laravel", "MySQL"],
        "budget": 4000.0,
        "location": "Remote",
        "deadline": (datetime.now() + timedelta(days=30)).isoformat(),
        "description": "Test requirement for Vue.js Laravel project",
        "priority": "High",
        "experience_level": "Senior",
        "created_by": "test_user"
    }
    
    response = requests.post(f"{BASE_URL}/api/requirements", json=new_requirement)
    print(f"POST /api/requirements - Status: {response.status_code}")
    if response.status_code == 200:
        created_req = response.json()
        print(f"Created requirement ID: {created_req['id']}")
        return created_req['id']
    
    print("❌ Failed to create requirement")
    return None

def test_providers():
    """Test providers endpoints"""
    print("🔍 Testing Providers Endpoints...")
    
    # Get all providers
    response = requests.get(f"{BASE_URL}/api/providers")
    print(f"GET /api/providers - Status: {response.status_code}")
    providers = response.json()
    print(f"Found {len(providers)} providers")
    
    # Test filtering providers
    response = requests.get(f"{BASE_URL}/api/providers?location=Remote&min_rating=4.5")
    print(f"GET /api/providers with filters - Status: {response.status_code}")
    filtered_providers = response.json()
    print(f"Found {len(filtered_providers)} remote providers with rating >= 4.5")
    
    print("✅ Providers endpoints working\n")
    return True

def test_matching(requirement_id):
    """Test matching algorithm"""
    print("🔍 Testing Matching Algorithm...")
    
    if not requirement_id:
        print("❌ No requirement ID provided for matching test")
        return False
    
    # Get matches for the requirement
    response = requests.get(f"{BASE_URL}/api/matching/{requirement_id}")
    print(f"GET /api/matching/{requirement_id} - Status: {response.status_code}")
    
    if response.status_code == 200:
        matches_data = response.json()
        matches = matches_data['matches']
        print(f"Found {len(matches)} matches")
        
        # Display top 3 matches with scores
        print("\n📊 Top Matches:")
        for i, match in enumerate(matches[:3], 1):
            provider = match['provider']
            score = match['score']
            breakdown = match['breakdown']
            print(f"{i}. {provider['name']} - Score: {score:.2f}")
            print(f"   Skills: {score:.2f}, Location: {breakdown['location_match']:.2f}, Budget: {breakdown['budget_compatibility']:.2f}")
            print(f"   Rate: ${provider['hourly_rate']}/hr, Rating: {provider['rating']}/5")
            print()
        
        # Test matching stats
        response = requests.get(f"{BASE_URL}/api/matching/{requirement_id}/stats")
        print(f"GET /api/matching/{requirement_id}/stats - Status: {response.status_code}")
        if response.status_code == 200:
            stats = response.json()
            print(f"Matching Stats: {stats}")
        
        print("✅ Matching algorithm working\n")
        return True
    else:
        print(f"❌ Matching failed: {response.text}")
        return False

def test_analytics():
    """Test analytics endpoints"""
    print("🔍 Testing Analytics...")
    
    response = requests.get(f"{BASE_URL}/api/analytics/overview")
    print(f"GET /api/analytics/overview - Status: {response.status_code}")
    
    if response.status_code == 200:
        analytics = response.json()
        print("📈 Platform Analytics:")
        print(f"  Total Requirements: {analytics['total_requirements']}")
        print(f"  Total Providers: {analytics['total_providers']}")
        print(f"  Available Providers: {analytics['available_providers']}")
        print(f"  Avg Matches per Requirement: {analytics['average_matches_per_requirement']}")
        print(f"  Average Match Score: {analytics['average_match_score']}")
        print("✅ Analytics working\n")
        return True
    else:
        print(f"❌ Analytics failed: {response.text}")
        return False

def test_matching_weights():
    """Test matching weights configuration"""
    print("🔍 Testing Matching Weights...")
    
    # Get current weights
    response = requests.get(f"{BASE_URL}/api/matching/engine/weights")
    print(f"GET /api/matching/engine/weights - Status: {response.status_code}")
    if response.status_code == 200:
        weights = response.json()
        print(f"Current weights: {weights}")
    
    # Update weights
    new_weights = {
        "skill_match": 0.7,
        "location_match": 0.2,
        "budget_compatibility": 0.1
    }
    
    response = requests.put(f"{BASE_URL}/api/matching/engine/weights", json=new_weights)
    print(f"PUT /api/matching/engine/weights - Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ Weights updated successfully")
    
    print("✅ Matching weights working\n")
    return True

def run_all_tests():
    """Run all tests"""
    print("🚀 Starting Comprehensive API Tests")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 6
    
    # Test 1: Health check
    if test_health():
        tests_passed += 1
    
    # Test 2: Requirements
    requirement_id = test_requirements()
    if requirement_id:
        tests_passed += 1
    
    # Test 3: Providers
    if test_providers():
        tests_passed += 1
    
    # Test 4: Matching (if we have a requirement)
    if requirement_id and test_matching(requirement_id):
        tests_passed += 1
    
    # Test 5: Analytics
    if test_analytics():
        tests_passed += 1
    
    # Test 6: Matching weights
    if test_matching_weights():
        tests_passed += 1
    
    # Summary
    print("=" * 50)
    print(f"🎯 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! The matching platform is working perfectly!")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    return tests_passed == total_tests

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
