import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import json
import logging
from pdf2image import convert_from_path
from PIL import Image
import concurrent.futures
from typing import List, Optional, Tuple

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class PDFToImageConverter:
    """PDF转图片工具类"""

    def __init__(self, poppler_path: Optional[str] = None):
        """
        初始化转换器
        :param poppler_path: poppler的bin目录路径（如果未添加到系统PATH）
        """
        self.poppler_path = poppler_path

    def parse_input_data(self, file_path: str) -> dict:
        """
        解析输入的文件路径，生成文件信息字典
        :param file_path: PDF文件路径
        :return: 提取后的PDF信息字典
        """
        if not file_path:
            raise ValueError("文件路径不能为空")
        
        file_name = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        
        file_info = {
            "file_name": file_name,  # 原文件名
            "file_key": file_path,  # 文件路径
            "file_size": file_size,  # 文件大小
            "file_type": 1  # 文件类型
        }
        return file_info

    def convert(self, 
                file_path: str, 
                image_format: str = "png", 
                dpi: int = 300, 
                first_page: Optional[int] = None, 
                last_page: Optional[int] = None, 
                quality: int = 95, 
                size: Optional[Tuple[int, int]] = None) -> List[str]:
        """
        核心转换方法：PDF转图片
        :param file_path: PDF文件路径
        :param image_format: 输出图片格式（png/jpg等）
        :param dpi: 图片分辨率（越高越清晰，默认300）
        :param first_page: 起始页码（默认从第一页开始）
        :param last_page: 结束页码（默认到最后一页）
        :param quality: 图片质量（仅JPEG格式有效，默认95）
        :param size: 图片尺寸（宽度, 高度），默认保持原始尺寸
        :return: 生成的图片路径列表
        """
        # 1. 验证PDF文件
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF文件不存在：{file_path}")
        
        if not file_path.lower().endswith('.pdf'):
            raise ValueError(f"文件不是PDF格式：{file_path}")

        # 2. 确定输出目录（与PDF文件在同一目录）
        output_dir = os.path.dirname(file_path)

        # 3. 解析文件信息
        file_info = self.parse_input_data(file_path)

        # 4. PDF转图片
        try:
            logger.info(f"开始转换PDF文件：{file_path}")
            logger.info(f"转换配置：格式={image_format}, DPI={dpi}, 页面范围={first_page}-{last_page}")
            
            # 转换PDF为PIL Image对象列表
            images = convert_from_path(
                pdf_path=file_path,
                dpi=dpi,
                fmt=image_format,
                output_folder=output_dir,
                first_page=first_page,
                last_page=last_page,
                poppler_path=self.poppler_path,
                # 自定义图片命名：原文件名_页码.格式
                output_file=lambda x: f"{os.path.splitext(file_info['file_name'])[0]}_{x + 1}"
            )

            # 5. 处理图片（调整尺寸、质量等）
            image_paths = []
            base_name = os.path.splitext(file_info['file_name'])[0]
            for idx, img in enumerate(images):
                img_path = os.path.join(
                    output_dir,
                    f"{base_name}_{idx + 1}.{image_format}"
                )
                
                # 调整图片尺寸
                if size:
                    img = img.resize(size, Image.Resampling.LANCZOS)
                    # 重新保存调整后的图片
                    img.save(img_path, format=image_format, quality=quality)
                elif image_format.lower() == 'jpg' or image_format.lower() == 'jpeg':
                    # 仅JPEG格式需要设置质量
                    img.save(img_path, format=image_format, quality=quality)
                
                image_paths.append(img_path)

            logger.info(f"转换完成，生成{len(image_paths)}张图片")
            return image_paths

        except FileNotFoundError as e:
            logger.error(f"文件不存在：{str(e)}")
            raise FileNotFoundError(f"文件不存在：{str(e)}")
        except Exception as e:
            logger.error(f"PDF转图片失败：{str(e)}")
            raise RuntimeError(f"PDF转图片失败：{str(e)}")


class PDFToImageGUI:
    """PDF转图片GUI界面"""

    def __init__(self, root):
        """
        初始化GUI
        :param root: Tkinter根窗口
        """
        self.root = root
        self.root.title("PDF转图片工具")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # 变量
        self.pdf_file_path = tk.StringVar()
        self.image_format = tk.StringVar(value="png")
        self.dpi = tk.IntVar(value=300)
        self.first_page = tk.IntVar(value=1)
        self.last_page = tk.IntVar(value=0)  # 0表示到最后一页
        self.quality = tk.IntVar(value=95)
        self.poppler_path = tk.StringVar()
        
        # 创建转换器实例
        self.converter = PDFToImageConverter(poppler_path=self.poppler_path.get())
        
        # 创建界面
        self.create_widgets()

    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 文件选择部分
        file_frame = ttk.LabelFrame(main_frame, text="文件选择", padding="10")
        file_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(file_frame, text="PDF文件：").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(file_frame, textvariable=self.pdf_file_path, width=50).grid(row=0, column=1, padx=10, pady=5)
        ttk.Button(file_frame, text="浏览", command=self.browse_file).grid(row=0, column=2, padx=10, pady=5)
        
        # Poppler路径设置
        ttk.Label(file_frame, text="Poppler路径：").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(file_frame, textvariable=self.poppler_path, width=50).grid(row=1, column=1, padx=10, pady=5)
        ttk.Button(file_frame, text="浏览", command=self.browse_poppler).grid(row=1, column=2, padx=10, pady=5)
        ttk.Label(file_frame, text="(可选，未添加到系统PATH时需要设置)", font=('Arial', 8)).grid(row=2, column=1, sticky=tk.W, pady=2)
        
        # 转换设置部分
        settings_frame = ttk.LabelFrame(main_frame, text="转换设置", padding="10")
        settings_frame.pack(fill=tk.X, pady=10)
        
        # 图片格式
        ttk.Label(settings_frame, text="图片格式：").grid(row=0, column=0, sticky=tk.W, pady=5)
        format_combobox = ttk.Combobox(settings_frame, textvariable=self.image_format, values=["png", "jpg", "jpeg"], width=10)
        format_combobox.grid(row=0, column=1, padx=10, pady=5)
        
        # DPI设置
        ttk.Label(settings_frame, text="DPI：").grid(row=0, column=2, sticky=tk.W, pady=5)
        ttk.Entry(settings_frame, textvariable=self.dpi, width=10).grid(row=0, column=3, padx=10, pady=5)
        
        # 页面范围
        ttk.Label(settings_frame, text="起始页码：").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(settings_frame, textvariable=self.first_page, width=10).grid(row=1, column=1, padx=10, pady=5)
        
        ttk.Label(settings_frame, text="结束页码：").grid(row=1, column=2, sticky=tk.W, pady=5)
        ttk.Entry(settings_frame, textvariable=self.last_page, width=10).grid(row=1, column=3, padx=10, pady=5)
        ttk.Label(settings_frame, text="(0表示到最后一页)").grid(row=1, column=4, sticky=tk.W, pady=5)
        
        # 图片质量
        ttk.Label(settings_frame, text="图片质量：").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(settings_frame, textvariable=self.quality, width=10).grid(row=2, column=1, padx=10, pady=5)
        ttk.Label(settings_frame, text="(仅JPEG格式有效)").grid(row=2, column=2, sticky=tk.W, pady=5)
        
        # 转换按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(button_frame, text="开始转换", command=self.start_conversion, width=20).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="退出", command=self.root.quit, width=20).pack(side=tk.RIGHT, padx=10)
        
        # 状态显示
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(main_frame, textvariable=self.status_var).pack(side=tk.BOTTOM, pady=10)

    def browse_file(self):
        """浏览选择PDF文件"""
        file_path = filedialog.askopenfilename(
            title="选择PDF文件",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        if file_path:
            self.pdf_file_path.set(file_path)

    def browse_poppler(self):
        """浏览选择poppler的bin目录"""
        directory = filedialog.askdirectory(
            title="选择Poppler的bin目录"
        )
        if directory:
            self.poppler_path.set(directory)

    def start_conversion(self):
        """开始转换"""
        # 获取参数
        file_path = self.pdf_file_path.get()
        if not file_path:
            messagebox.showerror("错误", "请选择PDF文件")
            return
        
        image_format = self.image_format.get()
        dpi = self.dpi.get()
        first_page = self.first_page.get()
        last_page = self.last_page.get()
        if last_page == 0:
            last_page = None
        quality = self.quality.get()
        poppler_path = self.poppler_path.get()
        
        # 更新转换器的poppler路径
        self.converter = PDFToImageConverter(poppler_path=poppler_path)
        
        # 更新状态
        self.status_var.set("正在转换...")
        self.root.update()
        
        try:
            # 执行转换
            image_paths = self.converter.convert(
                file_path=file_path,
                image_format=image_format,
                dpi=dpi,
                first_page=first_page,
                last_page=last_page,
                quality=quality
            )
            
            # 转换成功
            self.status_var.set(f"转换完成，生成{len(image_paths)}张图片")
            messagebox.showinfo("成功", f"转换完成！\n生成了{len(image_paths)}张图片\n保存位置：{os.path.dirname(file_path)}")
            
        except Exception as e:
            # 转换失败
            self.status_var.set("转换失败")
            error_message = str(e)
            
            # 检测是否是poppler问题
            if "poppler" in error_message.lower() or "PDFInfoNotInstalledError" in str(type(e)):
                detailed_message = "转换失败：缺少Poppler工具\n\n"
                detailed_message += "解决方案：\n"
                detailed_message += "1. 下载Poppler for Windows：https://github.com/oschwartz10612/poppler-windows/releases\n"
                detailed_message += "2. 解压到任意目录\n"
                detailed_message += "3. 在本工具中设置Poppler的bin目录路径\n"
                detailed_message += "   例如：D:\\poppler-24.02.0\\Library\\bin\n"
                detailed_message += "\n或者将Poppler的bin目录添加到系统环境变量PATH中"
                messagebox.showerror("错误", detailed_message)
            else:
                messagebox.showerror("错误", f"转换失败：{error_message}")
            
            logger.error(f"转换失败：{error_message}")


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFToImageGUI(root)
    root.mainloop()
