import os
import re
import subprocess
import trimesh

INPUT_DIR = "asserts"


def sanitize(name: str) -> str:
    return re.sub(r"\s+", "-", name.strip())


def step_to_stl(step_path, stl_path):
    script = f"""
import FreeCAD
import Part
import MeshPart
import Mesh

shape = Part.Shape()
shape.read("{step_path}")

mesh = MeshPart.meshFromShape(shape, LinearDeflection=0.1, AngularDeflection=0.5)
Mesh.Mesh(mesh).write("{stl_path}")
"""

    subprocess.run(
        ["freecadcmd", "-c", script],
        check=True
    )


def stl_to_glb(stl_path, glb_path):
    mesh = trimesh.load(stl_path, force="mesh")

    if mesh.is_empty:
        raise Exception("ERROR_EMPTY_MESH")

    mesh.export(glb_path)


def convert(step_file):
    base = sanitize(step_file.replace(".STEP", "").replace(".step", ""))

    step_path = os.path.join(INPUT_DIR, step_file)
    stl_path = os.path.join(INPUT_DIR, base + ".stl")
    glb_path = os.path.join(INPUT_DIR, base + ".glb")

    print(f"CONVERTING {step_file}")

    step_to_stl(step_path, stl_path)
    stl_to_glb(stl_path, glb_path)

    os.remove(stl_path)

    print(f"DONE {glb_path}")


def main():
    files = os.listdir(INPUT_DIR)

    for f in files:
        if f.lower().endswith(".step"):
            try:
                convert(f)
            except Exception as e:
                print(f"ERROR_CONVERSION_FAILED {f}: {e}")


if __name__ == "__main__":
    main()
