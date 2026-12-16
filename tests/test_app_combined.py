# import requests
# import json
# import time

# def test_app_combined():
#     """
#     Test the combined Flask app endpoints.
#     """
#     print("\n" + "="*60)
#     print("TESTING COMBINED FLASK APP")
#     print("="*60)
    
#     # Define the base URL for the Flask app
#     base_url = "http://127.0.0.1:5000"
    
#     # Test cases for quick check and deep check
#     test_cases = [
#         {
#             "text": "He go to teh stoer and she enjoy to reed boks.",
#             "expected": "He goes to the store and she enjoys reading books."
#         }
#     ]
    
#     # First, check if the server is running
#     try:
#         response = requests.get(f"{base_url}/status")
#         if response.status_code != 200:
#             print("❌ ERROR: Server is not responding correctly. Make sure it is running.")
#             return
        
#         status = response.json()
#         print(f"Server status: {status['server']}")
#         spelling_loaded = status['layer1'].get('spelling_checker', False)
#         grammar_loaded = status['layer1'].get('grammar_checker', False)
#         print(f"Layer 1 (Spelling): {'Loaded' if spelling_loaded else 'Not loaded'}")
#         print(f"Layer 1 (Grammar): {'Loaded' if grammar_loaded else 'Not loaded'}")
#         print(f"Layer 2 AI models available: {status['layer2'].get('t5_available', False) or status['layer2'].get('seq2seq_available', False)}")
#     except requests.exceptions.ConnectionError:
#         print("❌ ERROR: Could not connect to the server. Make sure it is running on http://127.0.0.1:5000")
#         return
    
#     # Test the /check endpoint (quick check)
#     print("\n" + "-"*60)
#     print("TESTING /check ENDPOINT (QUICK CHECK)")
#     print("-"*60)
    
#     for i, test in enumerate(test_cases, 1):
#         print(f"\nTest #{i}: \"{test['text']}\"")
        
#         # Send the request
#         start_time = time.time()
#         response = requests.post(
#             f"{base_url}/check",
#             data={"text": test["text"]}
#         )
#         request_time = time.time() - start_time
        
#         # Check the response
#         if response.status_code != 200:
#             print(f"❌ ERROR: Request failed with status code {response.status_code}")
#             continue
        
#         # Parse the response
#         result = response.json()
#         corrected_text = result.get("final_corrected_text", "")
#         corrections = result.get("corrections", [])
        
#         # Print the results
#         print(f"Corrected text: \"{corrected_text}\"")
#         print(f"Total corrections: {len(corrections)}")
#         print(f"Request time: {request_time:.4f}s")
        
#         # Check if the correction matches the expected result
#         if corrected_text.lower() == test['expected'].lower():  # Case-insensitive comparison
#             print("✅ PASS")
#         else:
#             print(f"❌ FAIL - Expected: \"{test['expected']}\"")
    
#     # Test the /deepcheck endpoint
#     print("\n" + "-"*60)
#     print("TESTING /deepcheck ENDPOINT (DEEP CHECK)")
#     print("-"*60)
    
#     for i, test in enumerate(test_cases, 1):
#         print(f"\nTest #{i}: \"{test['text']}\"")
        
#         # Send the request
#         start_time = time.time()
#         response = requests.post(
#             f"{base_url}/deepcheck",
#             data={"text": test["text"]}
#         )
#         request_time = time.time() - start_time
        
#         # Check the response
#         if response.status_code != 200:
#             print(f"❌ ERROR: Request failed with status code {response.status_code}")
#             continue
        
#         # Parse the response
#         result = response.json()
#         corrected_text = result.get("final_corrected_text", "")
#         corrections = result.get("corrections", [])
#         layer2_triggered = result.get("layer2_triggered", False)
#         layer2_available = result.get("layer2_available", False)
        
#         # Print the results
#         print(f"Corrected text: \"{corrected_text}\"")
#         print(f"Total corrections: {len(corrections)}")
#         print(f"Layer 2 triggered: {layer2_triggered}")
#         print(f"Layer 2 available: {layer2_available}")
#         print(f"Request time: {request_time:.4f}s")
        
#         # Check if the correction matches the expected result
#         if corrected_text.lower() == test['expected'].lower():  # Case-insensitive comparison
#             print("✅ PASS")
#         else:
#             print(f"❌ FAIL - Expected: \"{test['expected']}\"")

# if __name__ == "__main__":
#     test_app_combined() 

import requests
import json
import time

def test_sequential_correction_flow():
    """
    Tests the new sequential two-layer correction flow.
    This test will conditionally SKIP the Layer 2 check if the server reports
    that AI models are not available, preventing the test from failing on an
    environment issue.
    """
    print("\n" + "="*60)
    print("TESTING SEQUENTIAL CORRECTION FLOW")
    print("="*60)
    
    base_url = "http://127.0.0.1:5000"
    
    # Flag to determine if we should run the Layer 2 test
    can_run_layer2_test = False
    
    # 1. Check server status to see if AI models are available
    print("\n--- Step 0: Checking Server Status ---")
    try:
        response = requests.get(f"{base_url}/status")
        response.raise_for_status()
        status = response.json()
        print(f"Server status: {status.get('server', 'unknown')}")
        
        # Check the specific flag from the server
        if status.get('layer2', {}).get('ai_models_available'):
            print("✅ DIAGNOSIS: Server reports that AI models are available.")
            can_run_layer2_test = True
        else:
            print("⚠️ DIAGNOSIS: Server reports that AI models are NOT available.")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ ERROR: Could not connect to the server at {base_url}. Make sure it is running.")
        print(f"   Details: {e}")
        # Halt all tests if we can't even connect
        return

    # Test case definition
    test_case = {
        "text": "He go to teh stoer and she enjoy to reed boks.",
        "expected_l1": "He goes to the store and she enjoy to read books.",
        "expected_final": "He goes to the store and she enjoys reading books."
    }
    
    # 2. Test Layer 1 endpoint (this runs regardless)
    print("\n" + "-"*60)
    print("STEP 1: TESTING /layer1_check")
    print("-"*60)
    
    text_for_l2 = None
    try:
        print(f"Input: \"{test_case['text']}\"")
        response = requests.post(f"{base_url}/layer1_check", data={"text": test_case["text"]})
        response.raise_for_status()
        result_l1 = response.json()
        corrected_l1 = result_l1.get("final_corrected_text", "")
        text_for_l2 = corrected_l1

        print(f"L1 Corrected: \"{corrected_l1}\"")
        if corrected_l1.lower() == test_case['expected_l1'].lower():
            print("✅ PASS: Layer 1 output is correct.")
        else:
            print(f"❌ FAIL: Layer 1 output did not match.")
            print(f"   Expected: \"{test_case['expected_l1']}\"")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ ERROR during /layer1_check request: {e}")
        return

    # 3. Conditionally test Layer 2 endpoint
    print("\n" + "-"*60)
    print("STEP 2: TESTING /layer2_check")
    print("-"*60)

    if can_run_layer2_test:
        try:
            print(f"Input (from L1): \"{text_for_l2}\"")
            response = requests.post(f"{base_url}/layer2_check", data={"text": text_for_l2})
            response.raise_for_status()
            result_l2 = response.json()
            corrected_final = result_l2.get("final_corrected_text", "")

            print(f"Final Corrected: \"{corrected_final}\"")
            if corrected_final.lower() == test_case['expected_final'].lower():
                print("✅ PASS: Final output is correct.")
            else:
                print(f"❌ FAIL: Final output did not match.")
                print(f"   Expected: \"{test_case['expected_final']}\"")
        except requests.exceptions.RequestException as e:
            print(f"❌ ERROR during /layer2_check request: {e}")
    else:
        print("⏭️ SKIPPED: Layer 2 test was skipped because the server environment is missing required AI libraries.")
        print("\n   >>> HOW TO FIX <<<")
        print("   1. Stop your `app.py` server.")
        print("   2. In your terminal, run `source venv/bin/activate` to enter the virtual environment.")
        print("   3. Run `pip install torch transformers`.")
        print("   4. Restart the server with `python app.py` and run this test again.")

if __name__ == "__main__":
    test_sequential_correction_flow()