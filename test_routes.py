import requests

def test_routes():
    base_url = "http://localhost:5000"
    
    # Test index route
    try:
        response = requests.get(base_url + "/")
        print(f"Index route: {response.status_code}")
    except Exception as e:
        print(f"Index route error: {e}")
    
    # Test admin route
    try:
        response = requests.get(base_url + "/admin")
        print(f"Admin route: {response.status_code}")
    except Exception as e:
        print(f"Admin route error: {e}")

if __name__ == "__main__":
    test_routes()