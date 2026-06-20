from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="fa-detector",
    version="1.0.0",
    author="Automata Detection Team",
    author_email="example@example.com",
    description="NFA/DFA detection from images and conversion system",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/fa-detector",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "Topic :: Scientific/Engineering :: Mathematics",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=[
        "opencv-python>=4.8.1",
        "pytesseract>=0.3.10",
        "Pillow>=10.1.0",
        "numpy>=1.24.3",
        "graphviz>=0.20.1",
        "scikit-image>=0.22.0",
        "imutils>=0.5.4",
        "networkx>=3.1",
        "matplotlib>=3.8.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-cov>=4.1.0",
            "black>=23.11.0",
            "flake8>=6.1.0",
            "mypy>=1.7.0",
        ],
        "web": [
            "Flask>=3.0.0",
            "flask-cors>=4.0.0",
            "waitress>=2.1.2",
        ],
    },
    entry_points={
        "console_scripts": [
            "fa-detector=main:main",
        ],
    },
    include_package_data=True,
)