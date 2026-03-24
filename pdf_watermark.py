#!/usr/bin/env python3
"""
PDF水印工具 - 为PDF文件添加文字水印
"""
import os
import glob
from typing import Tuple
from pypdf import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
import click

def create_watermark(
    text: str,
    page_size: Tuple[float, float],
    position: str = "center",
    alpha: float = 0.5
) -> str:
    """
    创建水印PDF文件
    
    Args:
        text: 水印文字内容
        page_size: 页面大小 (width, height)
        position: 水印位置 (center, top-left, top-right, bottom-left, bottom-right)
        alpha: 透明度 (0.0-1.0)
    
    Returns:
        水印PDF文件路径
    """
    width, height = page_size
    watermark_path = f".watermark_{os.getpid()}.pdf"
    
    c = canvas.Canvas(watermark_path, pagesize=page_size)
    
    c.saveState()
    c.setFillAlpha(alpha)
    c.setFont("Helvetica", 40)
    
    text_width = c.stringWidth(text, "Helvetica", 40)
    text_height = 40
    
    if position == "center":
        x = (width - text_width) / 2
        y = (height - text_height) / 2
    elif position == "top-left":
        x = 50
        y = height - 80
    elif position == "top-right":
        x = width - text_width - 50
        y = height - 80
    elif position == "bottom-left":
        x = 50
        y = 80
    elif position == "bottom-right":
        x = width - text_width - 50
        y = 80
    else:
        x = (width - text_width) / 2
        y = (height - text_height) / 2
    
    c.drawString(x, y, text)
    c.restoreState()
    c.save()
    
    return watermark_path

def add_watermark_to_pdf(
    input_path: str,
    output_path: str,
    watermark_text: str,
    position: str = "center",
    alpha: float = 0.5
) -> None:
    """
    为单个PDF文件添加水印
    
    Args:
        input_path: 输入PDF文件路径
        output_path: 输出PDF文件路径
        watermark_text: 水印文字
        position: 水印位置
        alpha: 透明度
    """
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    if len(reader.pages) == 0:
        raise ValueError("PDF文件没有页面")
    
    first_page = reader.pages[0]
    page_size = (float(first_page.mediabox.width), float(first_page.mediabox.height))
    
    watermark_path = create_watermark(watermark_text, page_size, position, alpha)
    
    with open(watermark_path, "rb") as wm_file:
        watermark_reader = PdfReader(wm_file)
        watermark_page = watermark_reader.pages[0]
        
        for page in reader.pages:
            page.merge_page(watermark_page, over=False)
            writer.add_page(page)
    
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    os.remove(watermark_path)
    click.echo(f"已处理: {input_path} -> {output_path}")

def get_output_path(input_path: str) -> str:
    """
    生成默认输出文件路径
    
    Args:
        input_path: 输入文件路径
    
    Returns:
        输出文件路径（原文件名后加_watermarked）
    """
    dir_name = os.path.dirname(input_path)
    base_name = os.path.basename(input_path)
    name, ext = os.path.splitext(base_name)
    return os.path.join(dir_name, f"{name}_watermarked{ext}")

@click.command()
@click.option("-i", "--input", required=True, help="输入PDF文件路径（支持通配符）")
@click.option("-o", "--output", help="输出PDF文件路径（可选，默认在原文件名后加_watermarked）")
@click.option("-t", "--text", required=True, help="水印文字内容")
@click.option("-p", "--position", type=click.Choice(["center", "top-left", "top-right", "bottom-left", "bottom-right"]), default="center", help="水印位置（默认center）")
@click.option("-a", "--alpha", type=click.FloatRange(0.0, 1.0), default=0.5, help="透明度（0.0-1.0，默认0.5）")
@click.option("-b", "--batch", is_flag=True, help="批量模式，支持通配符如 *.pdf")
def main(input, output, text, position, alpha, batch):
    """PDF水印工具 - 为PDF文件添加文字水印"""
    if batch:
        input_files = glob.glob(input)
        if not input_files:
            click.echo(f"错误: 未找到匹配的文件: {input}", err=True)
            return
        
        for input_file in input_files:
            if not input_file.lower().endswith(".pdf"):
                continue
            # 跳过已加水印的文件（避免重复处理）
            if "_watermarked" in input_file:
                continue
            output_file = get_output_path(input_file)
            # 如果输出文件已存在，跳过（避免重复处理）
            if os.path.exists(output_file):
                click.echo(f"跳过: {input_file}（输出文件已存在）")
                continue
            try:
                add_watermark_to_pdf(input_file, output_file, text, position, alpha)
            except Exception as e:
                click.echo(f"处理 {input_file} 时出错: {str(e)}", err=True)
    else:
        if not os.path.exists(input):
            click.echo(f"错误: 文件不存在: {input}", err=True)
            return
        
        if not input.lower().endswith(".pdf"):
            click.echo(f"错误: 不是PDF文件: {input}", err=True)
            return
        
        output_file = output or get_output_path(input)
        try:
            add_watermark_to_pdf(input, output_file, text, position, alpha)
        except Exception as e:
            click.echo(f"处理失败: {str(e)}", err=True)

if __name__ == "__main__":
    main()
