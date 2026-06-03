"""
test_backend.py — Test all RAG Chatbot API endpoints.
Run: python test_backend.py
"""
import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000/api"

# Colors for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
END = "\033[0m"


def print_result(test_name, success, message=""):
    symbol = f"{GREEN}✅{END}" if success else f"{RED}❌{END}"
    print(f"{symbol} {test_name}")
    if message:
        print(f"   {message}")


def test_health():
    """Test /health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        success = response.status_code == 200
        print_result("GET /health", success, f"Status: {response.status_code}")
        if success:
            data = response.json()
            print(f"   📊 Documents: {data.get('documents_indexed', 0)}")
            print(f"   💬 Messages: {data.get('chat_messages_stored', 0)}")
    except Exception as e:
        print_result("GET /health", False, str(e))


def test_login():
    """Test /login endpoint"""
    try:
        # Test admin login
        response = requests.post(
            f"{BASE_URL}/login",
            json={"username": "admin", "password": "admin123"}
        )
        success = response.status_code == 200
        print_result("POST /login (Admin)", success, f"Status: {response.status_code}")

        if success:
            token = response.json().get("token")
            return token
        return None
    except Exception as e:
        print_result("POST /login", False, str(e))
        return None


def test_documents(token):
    """Test /documents endpoints"""
    try:
        headers = {"Authorization": f"Bearer {token}"}

        # Get all documents
        response = requests.get(f"{BASE_URL}/documents", headers=headers)
        success = response.status_code == 200
        print_result("GET /documents", success, f"Status: {response.status_code}")

        if success:
            data = response.json()
            print(f"   📄 Total: {data.get('count', 0)} documents")
    except Exception as e:
        print_result("GET /documents", False, str(e))


def test_chat(token):
    """Test /chat endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}

        message = "Hello, what documents have been uploaded?"

        response = requests.post(
            f"{BASE_URL}/chat",
            json={
                "message": message,
                "use_documents": True,
                "top_k": 5
            },
            headers=headers
        )
        success = response.status_code == 200
        print_result("POST /chat", success, f"Status: {response.status_code}")

        if success:
            data = response.json()
            print(f"   🤖 Response: {data['message']['content'][:100]}...")
            print(f"   🔗 Sources used: {len(data.get('sources', []))}")
    except Exception as e:
        print_result("POST /chat", False, str(e))


def test_upload(token):
    """Test /upload endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}

        # Create a test file
        test_file = Path("test_document.txt")
        test_file.write_text("This is a test document for RAG chatbot testing.")

        with open(test_file, "rb") as f:
            files = {"file": f}
            response = requests.post(
                f"{BASE_URL}/upload",
                files=files,
                headers=headers
            )

        success = response.status_code == 200
        print_result("POST /upload", success, f"Status: {response.status_code}")

        # Cleanup
        test_file.unlink()

        return success
    except Exception as e:
        print_result("POST /upload", False, str(e))
        return False


def main():
    print(f"\n{YELLOW}🚀 Testing RAG Chatbot Backend{END}")
    print(f"{YELLOW}{'=' * 50}{END}\n")

    # Test server connection
    print("1️⃣  Testing Server Connection...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"   ✅ Server is running at {BASE_URL}\n")
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Cannot connect to {BASE_URL}")
        print("   ⚠️  Make sure the backend is running: python main.py\n")
        return

    # Test endpoints
    print("2️⃣  Testing Endpoints...")
    test_health()

    print("\n3️⃣  Testing Authentication...")
    token = test_login()

    if token:
        print(f"   🔐 Token received: {token[:20]}...\n")

        print("4️⃣  Testing Documents...")
        test_documents(token)

        print("\n5️⃣  Testing Upload...")
        upload_success = test_upload(token)

        if upload_success:
            print("\n6️⃣  Testing Chat...")
            test_chat(token)
    else:
        print("   ❌ Cannot login. Check credentials in .env\n")

    print(f"\n{YELLOW}{'=' * 50}{END}")
    print(f"{GREEN}✅ Test suite completed!{END}\n")


if __name__ == "__main__":
    main()
