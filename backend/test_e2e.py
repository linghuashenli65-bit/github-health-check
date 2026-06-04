"""End-to-end test: start API, submit task, wait for worker, check result.

Usage:
    python test_e2e.py
"""
import subprocess
import sys
import time
import urllib.request
import urllib.error
import json
import os

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
API_URL = "http://localhost:8888"


def api(method, path, body=None):
    """Make an API request."""
    url = f"{API_URL}{path}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())
    except Exception as e:
        return None, str(e)


def main():
    # Step 1: Start API server
    print("=== Step 1: Starting API server ===")
    api_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8888"],
        cwd=BACKEND_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(3)

    # Health check
    for i in range(10):
        try:
            status, data = api("GET", "/api/health")
            if data and data.get("status") == "ok":
                print("  API server is healthy")
                break
        except Exception:
            pass
        time.sleep(1)
    else:
        print("  ERROR: API server did not start")
        api_proc.terminate()
        return 1

    # Step 2: Submit a task
    print("\n=== Step 2: Submitting task ===")
    status, data = api("POST", "/api/tasks", {"repo_url": "https://github.com/pallets/flask"})
    if status not in (200, 201) or not data.get("id"):
        print(f"  ERROR (status={status}): {data}")
        api_proc.terminate()
        return 1
    task_id = data["id"]
    print(f"  Task created: {task_id}")
    print(f"  Status: {data['status']}")

    # Step 3: Run pipeline directly (since worker needs separate terminal)
    print("\n=== Step 3: Running pipeline (subprocess) ===")
    result = subprocess.run(
        [sys.executable, "run_pipeline_direct.py", "--task-id", task_id],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
        timeout=120,
    )
    print("  STDOUT:", result.stdout[-500:] if result.stdout else "(empty)")
    if result.returncode != 0:
        print("  STDERR:", result.stderr[-500:] if result.stderr else "(empty)")
    print(f"  Exit code: {result.returncode}")

    # Step 4: Check task status
    print("\n=== Step 4: Checking task status ===")
    status, data = api("GET", f"/api/tasks/{task_id}")
    print(f"  Status: {data.get('status')}")
    print(f"  Progress: {data.get('progress')}%")
    if data.get("error_message"):
        print(f"  Error: {data['error_message']}")

    # Step 5: Check report
    print("\n=== Step 5: Checking report ===")
    status, report = api("GET", f"/api/report/{task_id}")
    if status == 200:
        print(f"  Report ID: {report.get('id')}")
        rd = report.get("report_data", {})
        if rd.get("repository"):
            r = rd["repository"]
            print(f"  Repo: {r.get('full_name')}, stars={r.get('stars')}")
        if rd.get("score"):
            s = rd["score"]
            print(f"  Score: {s.get('overall_score')}, level={s.get('maturity_level')}")
        print("  All sections:", list(rd.keys()))
    else:
        print(f"  Report not found: {status}")

    # Cleanup
    api_proc.terminate()
    api_proc.wait()

    if data.get("status") == "completed":
        print("\n=== PASS ===")
        return 0
    else:
        print(f"\n=== FAIL (status={data.get('status')}) ===")
        return 1


if __name__ == "__main__":
    sys.exit(main())
