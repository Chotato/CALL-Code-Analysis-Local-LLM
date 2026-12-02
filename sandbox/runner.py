import os
import re
import subprocess
import tempfile
import time
from typing import Any

IMAGE_MAP = {
    "python": "judge-python:latest",
    "cpp": "judge-cpp:latest",
    "java": "judge-java:latest",
}

TIMEOUT_SECONDS = 5


def _run_container(image: str, host_dir: str, cmd: list[str], stdin_data: str = "") -> tuple[int, str, str, float]:
    """Execute a command inside a locked-down Docker container and measure in-container runtime."""
    timed_wrapper = 't0=$(date +%s%N); "$@"; rc=$?; t1=$(date +%s%N); echo "__JUDGE_NS__:$((t1 - t0))" >&2; exit $rc'
    docker_cmd = [
        "docker", "run", "--rm", "-i",
        "--network", "none",
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
        "--memory=256m",
        "--cpus=0.5",
        "--pids-limit=64",
        "--user", "1000:1000",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "-v", f"{host_dir}:/workspace:rw",
        "-w", "/workspace",
        image,
        "sh", "-c", timed_wrapper, "_", *cmd,
    ]
    start = time.perf_counter()
    try:
        proc = subprocess.run(
            docker_cmd,
            input=stdin_data,
            text=True,
            capture_output=True,
            timeout=TIMEOUT_SECONDS,
        )
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        stderr_lines = []
        for line in proc.stderr.splitlines():
            if line.startswith("__JUDGE_NS__:"):
                try:
                    elapsed_ms = round(int(line.split(":", 1)[1]) / 1_000_000, 2)
                except ValueError:
                    pass
            else:
                stderr_lines.append(line)
        return proc.returncode, proc.stdout.strip(), "\n".join(stderr_lines).strip(), elapsed_ms
    except subprocess.TimeoutExpired:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return -1, "", f"Time Limit Exceeded ({TIMEOUT_SECONDS}s)", elapsed_ms


def run_submission(language: str, code: str, test_cases: list[dict[str, str]]) -> dict[str, Any]:
    """Compile (if needed) and run user code against all test cases in an isolated container."""
    lang = language.lower()
    if lang not in IMAGE_MAP:
        return {"error": f"Unsupported language: {language}"}

    image = IMAGE_MAP[lang]

    with tempfile.TemporaryDirectory() as tmpdir:
        if lang == "python":
            src = os.path.join(tmpdir, "solution.py")
            with open(src, "w", encoding="utf-8") as f:
                f.write(code)
            exec_cmd = ["python3", "solution.py"]

        elif lang == "cpp":
            src = os.path.join(tmpdir, "solution.cpp")
            with open(src, "w", encoding="utf-8") as f:
                f.write(code)
            rc, _, err, _ = _run_container(image, tmpdir, ["g++", "-O2", "solution.cpp", "-o", "solution"])
            if rc != 0:
                return {
                    "passed": 0,
                    "total": len(test_cases),
                    "compile_error": err,
                    "results": [],
                    "avg_runtime_ms": 0.0,
                }
            exec_cmd = ["./solution"]

        elif lang == "java":
            match = re.search(r"\bpublic\s+class\s+([A-Za-z_]\w*)", code)
            class_name = match.group(1) if match else "Solution"
            src = os.path.join(tmpdir, f"{class_name}.java")
            with open(src, "w", encoding="utf-8") as f:
                f.write(code)
            rc, _, err, _ = _run_container(image, tmpdir, ["javac", f"{class_name}.java"])
            if rc != 0:
                return {
                    "passed": 0,
                    "total": len(test_cases),
                    "compile_error": err,
                    "results": [],
                    "avg_runtime_ms": 0.0,
                }
            exec_cmd = ["java", class_name]

        results = []
        passed = 0
        total_ms = 0.0

        for idx, tc in enumerate(test_cases, start=1):
            rc, out, err, ms = _run_container(image, tmpdir, exec_cmd, stdin_data=tc["input"])
            total_ms += ms
            expected = tc["expected_output"].strip()
            is_pass = rc == 0 and out == expected
            if is_pass:
                passed += 1
            results.append({
                "case": idx,
                "passed": is_pass,
                "runtime_ms": ms,
                "output": out,
                "expected": expected,
                "error": err if rc != 0 else "",
            })

        return {
            "passed": passed,
            "total": len(test_cases),
            "compile_error": None,
            "avg_runtime_ms": round(total_ms / max(len(test_cases), 1), 2),
            "results": results,
        }
