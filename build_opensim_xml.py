from pathlib import Path
import json
import xml.etree.ElementTree as ET

ROOT = Path("/home/sparky/MatlabRepo/Raw")
OPENSIM = ROOT / "OpenSim"

OUT = Path("matlab_knowledge")
OUT.mkdir(exist_ok=True)


def detect_tool(root_tag, filename):
    """
    Guess the OpenSim tool type.
    """

    name = filename.lower()

    if "ik" in name:
        return "InverseKinematics"

    if "scale" in name:
        return "Scale"

    if "id" in name:
        return "InverseDynamics"

    if "rra" in name:
        return "ResidualReduction"

    if "cmc" in name:
        return "ComputedMuscleControl"

    if "analyze" in name:
        return "Analyze"

    if "forward" in name:
        return "ForwardDynamics"

    if "grf" in name or "externalload" in name:
        return "ExternalLoads"

    return root_tag


def main():

    xml_db = []

    print("Scanning OpenSim XML files...")

    for xml in OPENSIM.rglob("*.xml"):

        try:
            tree = ET.parse(xml)
            root = tree.getroot()

        except Exception:
            continue

        tags = sorted(set(elem.tag for elem in root.iter()))

        xml_db.append({

            "name": xml.name,

            "relative_path": str(xml.relative_to(ROOT)),

            "tool": detect_tool(root.tag, xml.name),

            "root_tag": root.tag,

            "tags": tags,

        })

    with open(OUT / "opensim_xml.json", "w") as f:
        json.dump(xml_db, f, indent=2)

    print()
    print(f"XML files: {len(xml_db)}")
    print("Saved:", OUT / "opensim_xml.json")


if __name__ == "__main__":
    main()
