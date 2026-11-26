from pathlib import Path

from setuptools import find_packages, setup


ROOT = Path(__file__).parent
README = ROOT / "README.md"
DESCRIPTION = "AGIBOT X2 MuJoCo simulator with keyboard, GUI, and ROS 2 control"

setup(
    name="hooman_sim",
    version="0.1.0",
    description=DESCRIPTION,
    long_description=README.read_text(encoding="utf-8") if README.is_file() else DESCRIPTION,
    long_description_content_type="text/markdown",
    license="MIT",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.10",
    install_requires=["mujoco>=3.2,<5", "numpy>=1.24,<3"],
    extras_require={"dev": ["pytest>=8", "ruff>=0.8"]},
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/hooman_sim"]),
        ("share/hooman_sim", ["package.xml"]),
        ("share/hooman_sim/launch", ["launch/hooman_sim.launch.py"]),
    ],
    entry_points={
        "console_scripts": [
            "hooman-sim=hooman_sim.cli:main",
            "hooman-ros=hooman_sim.ros_bridge:main",
            "hooman-gui=hooman_sim.gui:main",
        ]
    },
)
