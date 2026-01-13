import requests
import json

BASE_URL = "http://localhost:8000"


def print_response(title: str, response: requests.Response):
    print("\n\n\n\n")
    print(title)
    print("\n")
    
    if response.status_code == 200:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    else:
        print(f"Error: {response.text}")



def test_acme_redaction():
    """Esempio di redaction per ACME."""
    payload = {
        "customer_id": "ACME",
        "policy_version": "v2",
        "content": {
            "text": "L'utente Mario Rossi (mario@acme.com) ha chiamato il 333-123456.",
            "entities": [
                {"type": "NAME", "value": "Mario Rossi", "start": 9, "end": 20},
                {"type": "EMAIL", "value": "mario@acme.com", "start": 22, "end": 36},
                {"type": "PHONE", "value": "333-123456", "start": 53, "end": 63}  
            ]
        }
    }
    
    response = requests.post(f"{BASE_URL}/redact", json=payload)
    print_response("ACME", response)
    

def test_beta_redaction():
    """Esempio di redaction per BETA"""
    payload = {
        "customer_id": "BETA",
        "content": {
            "text": "Paziente: Giovanni Bianchi, email: g.bianchi@beta.com, tel: 555-9876",
            "entities": [
                {"type": "NAME", "value": "Giovanni Bianchi", "start": 10, "end": 26},
                {"type": "EMAIL", "value": "g.bianchi@beta.com", "start": 35, "end": 53},
                {"type": "PHONE", "value": "555-9876", "start": 60, "end": 68}
            ]
        }
    }
    
    response = requests.post(f"{BASE_URL}/redact", json=payload)
    print_response("BETA", response)
    


def test_policy_explain_acme():
    payload = {"customer_id": "ACME", "entity_type": "EMAIL"}
    response = requests.post(f"{BASE_URL}/policy/explain", json=payload)
    print_response("Policy Explain ACME - EMAIL", response)


def test_policy_explain_beta():
    payload = {"customer_id": "BETA", "entity_type": "PHONE"}
    response = requests.post(f"{BASE_URL}/policy/explain", json=payload)
    print_response("Policy Explain BETA - PHONE", response)


def main():
    print("\n\n\n\n")
    print("Test Requests")
    print("\n\n\n\n")
    
    tests = [
        test_acme_redaction,
        test_beta_redaction,
        test_policy_explain_acme,
        test_policy_explain_beta,
    ]
    
    for test_func in tests:
        try:
            test_func()
        except Exception as e:
            print(f"\nErrore durante {test_func.__name__}: {e}")
    


if __name__ == "__main__":
    main()
