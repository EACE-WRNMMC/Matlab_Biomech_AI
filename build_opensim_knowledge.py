from pathlib import Path
import json
import re

ROOT = Path("/home/sparky/MatlabRepo/Raw")
OPENSIM = ROOT / "OpenSim" / "4.5" / "Code" / "Matlab"

OUT = Path("matlab_knowledge")
OUT.mkdir(exist_ok=True)


def matlab_functions(text):
    funcs = []

    for m in re.finditer(
        r"function\s+(?:\[[^\]]*\]\s*=)?\s*([A-Za-z]\w*)",
        text,
        flags=re.IGNORECASE,
    ):
        funcs.append(m.group(1))

    return funcs


def extract_imports(text):
    imports = []

    for line in text.splitlines():

        line = line.strip()

        if line.startswith("import org.opensim"):
            imports.append(line)

        elif line.startswith("import org.opensim.modeling"):
            imports.append(line)

    return imports


def detect_topics(path):

    s = str(path).lower()

    topics = []

    keywords = {
        "ik": "Inverse Kinematics",
        "id": "Inverse Dynamics",
        "scale": "Scaling",
        "rra": "Residual Reduction",
        "cmc": "Computed Muscle Control",
        "moco": "Moco",
        "c3d": "C3D",
        "marker": "Markers",
        "actuator": "Actuators",
        "optimiz": "Optimization",
        "simulation": "Simulation",
        "analysis": "Analysis",
        "force": "External Loads",
        "imu": "IMU",
        "emg": "EMG",
        "walking": "Walking",
        "walk": "Walking",
        "run": "Running",
    }

    for k, v in keywords.items():
        if k in s:
            topics.append(v)

    return sorted(set(topics))


def main():

    examples = []

    print("Scanning OpenSim MATLAB examples...")

    for file in OPENSIM.rglob("*.m"):

        try:
            text = file.read_text(errors="ignore")
        except Exception:
            continue

        examples.append(
            {
                "name": file.stem,
                "relative_path": str(file.relative_to(ROOT)),
                "functions": matlab_functions(text),
                "imports": extract_imports(text),
                "topics": detect_topics(file),
            }
        )

    with open(OUT / "opensim_examples.json", "w") as f:
        json.dump(examples, f, indent=2)

    print()
    print(f"Examples: {len(examples)}")
    print("Saved:", OUT / "opensim_examples.json")


if __name__ == "__main__":
    main()
