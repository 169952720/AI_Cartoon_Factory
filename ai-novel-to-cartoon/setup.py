from setuptools import setup, find_packages

setup(
    name="ai-comic-system",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "streamlit",
        "opencv-python",
        "pillow",
        "numpy",
        "pandas",
        "plotly",
        "psutil",
        "py-cpuinfo"
    ],
    entry_points={
        "console_scripts": [
            "ai-comic=ai_comic_web_ui:main"
        ]
    }
)
