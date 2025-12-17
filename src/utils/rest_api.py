import requests
import time
import json
import shlex
from typing import Optional, Dict, Any

class RestAPI:
    """
    A robust, generic wrapper for handling REST API calls with automated curl logging.
    """

    @staticmethod
    def _generate_curl(method: str, url: str, headers: Dict, payload: Any) -> str:
        """
        Generates a cURL command string for debugging.
        """
        # Escape the URL and headers for shell safety
        command = [f"curl -X {method} {shlex.quote(url)}"]

        if headers:
            for key, value in headers.items():
                command.append(f"-H '{key}: {value}'")

        if payload and method in ["POST", "PUT"]:
            # Dump JSON and escape it for shell
            json_body = json.dumps(payload)
            command.append(f"-d {shlex.quote(json_body)}")

        return " ".join(command)

    @staticmethod
    def request(
        url: str, 
        method: str = "POST", 
        headers: Optional[Dict[str, str]] = None, 
        payload: Optional[Dict[str, Any]] = None, 
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: int = 2,
        verbose: bool = True # <--- New Flag to toggle logs
    ) -> Optional[Dict[str, Any]]:
        
        method = method.upper()
        
        # 1. Generate cURL command for debugging
        if verbose:
            curl_cmd = RestAPI._generate_curl(method, url, headers, payload)
            print(f"\n👇 [cURL Debug] Run this to reproduce:\n{curl_cmd}\n")

        for attempt in range(1, max_retries + 1):
            try:
                if attempt > 1:
                    print(f"   🔄 Retry {attempt}/{max_retries}...")

                # 2. Execute Request
                response = requests.request(
                    method=method,
                    url=url,
                    json=payload if method in ["POST", "PUT"] else None,
                    params=payload if method == "GET" else None,
                    headers=headers,
                    timeout=timeout
                )
                
                # 3. Log Response (Status & Body)
                if verbose:
                    print(f"📩 [Response {response.status_code}]: {response.text[:500]}...") # Limit log size

                # Check for HTTP errors
                response.raise_for_status()

                # If successful, return JSON (Fixed to match your docstring)
                return response

            except requests.exceptions.HTTPError as e:
                if 400 <= response.status_code < 500:
                    print(f"❌ API Client Error ({response.status_code}): {response.text}")
                    return None
                print(f"⚠️ API Server Error ({response.status_code}).")
                
            except requests.exceptions.Timeout:
                print(f"⚠️ API Timeout ({timeout}s).")
                
            except requests.exceptions.ConnectionError:
                print(f"⚠️ API Connection Failed.")
                
            except Exception as e:
                print(f"❌ Unexpected Error: {e}")
                return None 

            # Retry logic
            if attempt < max_retries:
                time.sleep(retry_delay)
            else:
                print(f"❌ API Failed after {max_retries} attempts.")
                return None
        
        return None