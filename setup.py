from setuptools import setup, find_packages

setup(
    name="pdf-watermark",
    version="1.0.0",
    description="PDF水印工具 - 为PDF文件添加文字水印",
    author="PDF Watermark Tool",
    packages=find_packages(),
    py_modules=["pdf_watermark"],
    install_requires=[
        "pypdf>=4.0.0",
        "click>=8.0.0",
        "reportlab>=4.0.0",
    ],
    entry_points={
        "console_scripts": [
            "pdf-watermark=pdf_watermark:main",
        ],
    },
    python_requires=">=3.8",
)
