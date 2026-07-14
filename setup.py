from setuptools import setup, find_packages

setup(
    name="wifi-profile-auditor",
    version="1.0.0",
    description="Audit saved Windows WiFi profiles for weak or open security",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "wifi-auditor=wifi_auditor.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: Microsoft :: Windows",
        "Topic :: Security",
        "Environment :: Win32 (MS Windows)",
    ],
)
