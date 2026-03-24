#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import glob
import os
from io import BytesIO

import click
from PyPDF2 import PdfReader, PdfWriter
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors


def create_watermark(text, position, alpha, page_width, page_height):
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=(page_width, page_height))
    
    can.setFillColor(colors.Color(0.5, 0.5, 0.5, alpha=alpha))
    can.setFont("Helvetica", 40)
    
    text_width = can.stringWidth(text, "Helvetica", 40)
    text_height = 40
    
    positions = {
        'center': ((page_width - text_width) / 2, page_height / 2),
        'top-left': (50, page_height - 100),
        'top-right': (page_width - text_width - 50, page_height - 100),
        'bottom-left': (50, 100),
        'bottom-right': (page_width - text_width - 50, 100),
    }
    
    x, y = positions.get(position, positions['center'])
    
    can.saveState()
    can.translate(x + text_width / 2, y + text_height / 2)
    can.rotate(45)
    can.translate(-(x + text_width / 2), -(y + text_height / 2))
    can.drawString(x, y, text)
    can.restoreState()
    
    can.save()
    packet.seek(0)
    return packet


def add_watermark_to_pdf(input_path, output_path, text, position, alpha):
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    for page in reader.pages:
        page_width = float(page.mediabox.width)
        page_height = float(page.mediabox.height)
        
        watermark_packet = create_watermark(text, position, alpha, page_width, page_height)
        watermark_reader = PdfReader(watermark_packet)
        watermark_page = watermark_reader.pages[0]
        
        page.merge_page(watermark_page)
        writer.add_page(page)
    
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)


def get_output_path(input_path, output_path=None):
    if output_path:
        return output_path
    
    base, ext = os.path.splitext(input_path)
    return f"{base}_watermarked{ext}"


@click.command()
@click.option('-i', '--input', 'input_path', required=True, help='输入PDF文件路径')
@click.option('-o', '--output', 'output_path', default=None, help='输出PDF文件路径（可选，默认在原文件名后加_watermarked）')
@click.option('-t', '--text', 'watermark_text', required=True, help='水印文字内容')
@click.option('-p', '--position', type=click.Choice(['center', 'top-left', 'top-right', 'bottom-left', 'bottom-right']), default='center', help='水印位置（默认center）')
@click.option('-a', '--alpha', type=click.FloatRange(0.0, 1.0), default=0.5, help='透明度（0.0-1.0，默认0.5）')
@click.option('-b', '--batch', is_flag=True, help='批量模式，支持通配符')
def main(input_path, output_path, watermark_text, position, alpha, batch):
    """PDF水印添加工具"""
    
    if batch:
        pdf_files = glob.glob(input_path)
        if not pdf_files:
            click.echo(f"未找到匹配的PDF文件: {input_path}", err=True)
            return
        
        pdf_files = [f for f in pdf_files if '_watermarked' not in os.path.basename(f)]
        
        for pdf_file in pdf_files:
            try:
                out_path = get_output_path(pdf_file)
                add_watermark_to_pdf(pdf_file, out_path, watermark_text, position, alpha)
                click.echo(f"已处理: {pdf_file} -> {out_path}")
            except Exception as e:
                click.echo(f"处理 {pdf_file} 时出错: {e}", err=True)
    else:
        if not os.path.exists(input_path):
            click.echo(f"文件不存在: {input_path}", err=True)
            return
        
        try:
            out_path = get_output_path(input_path, output_path)
            add_watermark_to_pdf(input_path, out_path, watermark_text, position, alpha)
            click.echo(f"水印已添加: {out_path}")
        except Exception as e:
            click.echo(f"处理文件时出错: {e}", err=True)


if __name__ == '__main__':
    main()
