# test_analytics_api.py
# Script để test các endpoints của Analytics API

import requests
import json
from typing import Dict, Any

# Base URL của API
BASE_URL = "http://localhost:8000"

# Test user ID (thay bằng user ID thực tế trong DB của bạn)
TEST_USER_ID = 1
TEST_CLASS_ID = 1

def print_response(title: str, response: requests.Response):
    """Helper function để print response đẹp"""
    print(f"\n{'='*60}")
    print(f"📊 {title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False)[:500])  # Limit output
        if len(json.dumps(data)) > 500:
            print("... (truncated)")
    else:
        print(f"Error: {response.text}")

def test_analytics_endpoints():
    """Test tất cả endpoints của Analytics API"""
    
    print("\n" + "🚀 TESTING ANALYTICS API ENDPOINTS".center(60, "="))
    
    # 1. Test Health Check
    print("\n1. Testing Health Check...")
    response = requests.get(f"{BASE_URL}/analytics/health")
    print_response("Health Check", response)
    
    # 2. Test Student Overview
    print("\n2. Testing Student Overview...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/overview")
    print_response("Student Overview", response)
    
    # 3. Test Subject Analysis
    print("\n3. Testing Subject Analysis...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/subjects")
    print_response("Subject Analysis", response)
    
    # 4. Test Topic Analysis
    print("\n4. Testing Topic Analysis...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/topics")
    print_response("Topic Analysis", response)
    
    # 5. Test Strengths & Weaknesses
    print("\n5. Testing Strengths & Weaknesses...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/strengths-weaknesses")
    print_response("Strengths & Weaknesses", response)
    
    # 6. Test Score Prediction
    print("\n6. Testing Score Prediction...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/predict")
    print_response("Score Prediction", response)
    
    # 7. Test Peer Comparison
    print("\n7. Testing Peer Comparison...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/comparison")
    print_response("Peer Comparison", response)
    
    # 8. Test Recommendations
    print("\n8. Testing Study Recommendations...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/recommendations")
    print_response("Study Recommendations", response)
    
    # 9. Test Progress Report
    print("\n9. Testing Progress Report...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/progress?days=30")
    print_response("Progress Report (30 days)", response)
    
    # 10. Test Full Dashboard
    print("\n10. Testing Full Dashboard...")
    response = requests.get(f"{BASE_URL}/analytics/student/{TEST_USER_ID}/dashboard")
    print_response("Full Dashboard", response)
    
    # 11. Test Class Analytics (for teachers)
    print("\n11. Testing Class Analytics...")
    response = requests.get(f"{BASE_URL}/analytics/class/{TEST_CLASS_ID}/analytics")
    print_response("Class Analytics", response)
    
    print("\n" + "✅ ALL TESTS COMPLETED".center(60, "="))

def test_post_endpoints():
    """Test POST endpoints"""
    
    print("\n" + "🔧 TESTING POST ENDPOINTS".center(60, "="))
    
    # 1. Test Predict Score with POST
    print("\n1. Testing Predict Score (POST)...")
    payload = {
        "user_id": TEST_USER_ID,
        "subject": "Math"  # Optional
    }
    response = requests.post(
        f"{BASE_URL}/analytics/predict-score",
        json=payload
    )
    print_response("Predict Score (POST)", response)
    
    # 2. Test Compare Peers with POST
    print("\n2. Testing Compare Peers (POST)...")
    payload = {
        "user_id": TEST_USER_ID,
        "class_id": TEST_CLASS_ID  # Optional
    }
    response = requests.post(
        f"{BASE_URL}/analytics/compare-peers",
        json=payload
    )
    print_response("Compare Peers (POST)", response)
    
    # 3. Test Custom Analysis
    print("\n3. Testing Custom Analysis...")
    payload = {
        "user_id": TEST_USER_ID,
        "subject": "Math",
        "topic": "Algebra",
        "period_days": 30
    }
    response = requests.post(
        f"{BASE_URL}/analytics/custom-analysis",
        json=payload
    )
    print_response("Custom Analysis", response)

def test_error_handling():
    """Test error handling với invalid data"""
    
    print("\n" + "⚠️ TESTING ERROR HANDLING".center(60, "="))
    
    # Test với user không tồn tại
    print("\n1. Testing with non-existent user...")
    response = requests.get(f"{BASE_URL}/analytics/student/99999/overview")
    print_response("Non-existent User", response)
    
    # Test với class không tồn tại
    print("\n2. Testing with non-existent class...")
    response = requests.get(f"{BASE_URL}/analytics/class/99999/analytics")
    print_response("Non-existent Class", response)

def interactive_test():
    """Interactive testing mode"""
    
    print("\n" + "🎮 INTERACTIVE TEST MODE".center(60, "="))
    
    while True:
        print("\nChoose an option:")
        print("1. Test specific student")
        print("2. Test specific class")
        print("3. Test prediction for subject")
        print("4. Get full dashboard")
        print("5. Exit")
        
        choice = input("\nEnter choice (1-5): ")
        
        if choice == "1":
            user_id = input("Enter User ID: ")
            response = requests.get(f"{BASE_URL}/analytics/student/{user_id}/overview")
            print_response(f"Student {user_id} Overview", response)
            
        elif choice == "2":
            class_id = input("Enter Class ID: ")
            response = requests.get(f"{BASE_URL}/analytics/class/{class_id}/analytics")
            print_response(f"Class {class_id} Analytics", response)
            
        elif choice == "3":
            user_id = input("Enter User ID: ")
            subject = input("Enter Subject (or press Enter to skip): ")
            url = f"{BASE_URL}/analytics/student/{user_id}/predict"
            if subject:
                url += f"?subject={subject}"
            response = requests.get(url)
            print_response(f"Prediction for User {user_id}", response)
            
        elif choice == "4":
            user_id = input("Enter User ID: ")
            response = requests.get(f"{BASE_URL}/analytics/student/{user_id}/dashboard")
            print_response(f"Dashboard for User {user_id}", response)
            
        elif choice == "5":
            print("Exiting...")
            break
        else:
            print("Invalid choice!")

def main():
    """Main function"""
    
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║         QUIZ APP ANALYTICS API TEST SUITE               ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    print("Select test mode:")
    print("1. Run all tests automatically")
    print("2. Test POST endpoints")
    print("3. Test error handling")
    print("4. Interactive mode")
    print("5. Full test suite (all of above)")
    
    choice = input("\nEnter choice (1-5): ")
    
    if choice == "1":
        test_analytics_endpoints()
    elif choice == "2":
        test_post_endpoints()
    elif choice == "3":
        test_error_handling()
    elif choice == "4":
        interactive_test()
    elif choice == "5":
        test_analytics_endpoints()
        test_post_endpoints()
        test_error_handling()
        print("\n✅ Full test suite completed!")
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Server is running!")
            main()
        else:
            print("⚠️ Server is not responding properly")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server at", BASE_URL)
        print("Please make sure the server is running:")
        print("  uvicorn main:app --reload --port 8000")