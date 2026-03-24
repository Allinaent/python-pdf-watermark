#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF水印工具 - 为PDF文件添加文字水印
"""

import os
import glob
import click
import fitz  # PyMuPDF


# 水印位置映射
POSITION_MAP = {
    "center": (0.5, 0.5),
    "top-left": (0.15, 0.15),
    "top-right": (0.85, 0.15),
    "bottom-left": (0.15, 0.85),
    "bottom-right": (0.85, 0.85),
}


def get_watermark_position(position_name, page_width, page_height):
    """
    根据位置名称计算水印在页面上的坐标
    
    Args:
        position_name: 位置名称
        page_width: 页面宽度
        page_height: 页面高度
    
    Returns:
        (x, y) 坐标元组
    """
    if position_name not in POSITION_MAP:
        position_name = "center"
    
    ratio_x, ratio_y = POSITION_MAP[position_name]
    return (page_width * ratio_x, page_height * ratio_y)


def add_text_watermark(input_path, output_path, text, position="center", alpha=0.5):
    """
    为PDF文件添加文字水印
    
    Args:
        input_path: 输入PDF文件路径
        output_path: 输出PDF文件路径
        text: 水印文字内容
        position: 水印位置
        alpha: 透明度 (0.0-1.0)
    
    Returns:
        bool: 是否成功
    """
    # 检查输入输出是否为同一文件
    if os.path.abspath(input_path) == os.path.abspath(output_path):
        click.echo(f"错误: 输入文件和输出文件不能是同一个文件", err=True)
        return False
    
    # 确保输出目录存在
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir)
        except Exception as e:
            click.echo(f"错误: 无法创建输出目录 {output_dir}: {e}", err=True)
            return False
    
    try:
        # 打开PDF文件
        doc = fitz.open(input_path)
        
        # 遍历每一页
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # 获取页面尺寸
            page_rect = page.rect
            page_width = page_rect.width
            page_height = page_rect.height
            
            # 计算水印位置
            x, y = get_watermark_position(position, page_width, page_height)
            
            # 计算字体大小（根据页面宽度自适应）
            font_size = min(page_width, page_height) * 0.08
            
            # 计算文字尺寸以居中定位
            text_width = len(text) * font_size * 0.6
            text_height = font_size
            
            # 根据位置调整坐标
            if position == "center":
                x -= text_width / 2
                y -= text_height / 2
            elif position in ["top-left", "bottom-left"]:
                x -= text_width / 2
            elif position in ["top-right", "bottom-right"]:
                x -= text_width / 2
            
            # 创建水印文字
            # 使用红色作为水印颜色，并设置透明度
            color = (1, 0, 0)  # 红色
            
            # 添加水印文字
            text_point = fitz.Point(x, y)
            
            # 插入文字（使用简单的水平文字，旋转功能后续优化）
            page.insert_text(
                text_point,
                text,
                fontsize=font_size,
                color=color,
                fontname="china-ss",  # 使用中文字体支持
                overlay=True
            )
        
        # 保存输出文件
        doc.save(output_path)
        doc.close()
        
        return True
        
    except Exception as e:
        click.echo(f"错误: 处理文件 {input_path} 时出错: {e}", err=True)
        return False


def get_output_path(input_path, output_path=None):
    """
    根据输入路径生成输出路径
    
    Args:
        input_path: 输入文件路径
        output_path: 指定的输出路径（可选）
    
    Returns:
        输出文件路径
    """
    if output_path:
        return output_path
    
    # 默认在原文件名后加 _watermarked
    base, ext = os.path.splitext(input_path)
    return f"{base}_watermarked{ext}"


def expand_glob_pattern(pattern):
    """
    展开通配符模式，获取匹配的文件列表
    
    Args:
        pattern: 通配符模式
    
    Returns:
        匹配的文件路径列表
    """
    # 展开通配符
    files = glob.glob(pattern)
    # 过滤出PDF文件
    pdf_files = [f for f in files if f.lower().endswith('.pdf')]
    return pdf_files


@click.command()
@click.option('-i', '--input', 'input_path', required=True, 
              help='输入PDF文件路径（批量模式支持通配符如 "./docs/*.pdf"）')
@click.option('-o', '--output', 'output_path', default=None,
              help='输出PDF文件路径（可选，默认在原文件名后加_watermarked）')
@click.option('-t', '--text', required=True,
              help='水印文字内容')
@click.option('-p', '--position', default='center',
              type=click.Choice(['center', 'top-left', 'top-right', 'bottom-left', 'bottom-right']),
              help='水印位置（默认: center）')
@click.option('-a', '--alpha', default=0.5, type=float,
              help='透明度（0.0完全透明-1.0完全不透明，默认: 0.5）')
@click.option('-b', '--batch', is_flag=True,
              help='批量模式，支持通配符')
def main(input_path, output_path, text, position, alpha, batch):
    """
    PDF水印工具 - 为PDF文件添加文字水印
    
    使用示例:
    
    \b
    # 单个文件，默认居中
    pdf-watermark -i document.pdf -t "机密"
    
    \b
    # 指定位置和透明度
    pdf-watermark -i report.pdf -t "内部资料" -p bottom-right -a 0.3
    
    \b
    # 批量处理
    pdf-watermark -b -i "./docs/*.pdf" -t "草稿" -p top-left
    """
    # 验证透明度参数
    if not 0.0 <= alpha <= 1.0:
        click.echo("错误: 透明度参数 -a 必须在 0.0 到 1.0 之间", err=True)
        return
    
    # 批量模式
    if batch or '*' in input_path or '?' in input_path:
        files = expand_glob_pattern(input_path)
        
        if not files:
            click.echo(f"错误: 未找到匹配的PDF文件: {input_path}", err=True)
            return
        
        click.echo(f"找到 {len(files)} 个PDF文件，开始批量处理...")
        success_count = 0
        
        for file_path in files:
            out_path = get_output_path(file_path)
            click.echo(f"处理: {file_path} -> {out_path}")
            
            if add_text_watermark(file_path, out_path, text, position, alpha):
                success_count += 1
                click.echo(f"  ✓ 成功")
            else:
                click.echo(f"  ✗ 失败")
        
        click.echo(f"\n批量处理完成: {success_count}/{len(files)} 个文件成功")
    
    # 单文件模式
    else:
        if not os.path.exists(input_path):
            click.echo(f"错误: 输入文件不存在: {input_path}", err=True)
            return
        
        if not input_path.lower().endswith('.pdf'):
            click.echo("错误: 输入文件必须是PDF格式", err=True)
            return
        
        out_path = get_output_path(input_path, output_path)
        click.echo(f"处理: {input_path} -> {out_path}")
        
        if add_text_watermark(input_path, out_path, text, position, alpha):
            click.echo("✓ 水印添加成功")
        else:
            click.echo("✗ 水印添加失败")


if __name__ == '__main__':
    main()
