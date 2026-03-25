from pdf2image import convert_from_path
import os

# 创建一个简单的PDF文件内容
pdf_content = '''%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>
endobj
4 0 obj
<< /Length 44 >>
stream
100 700 moveto 500 700 lineto 500 650 lineto 100 650 lineto closepath
0.8 setgray fill
150 680 moveto
/Helvetica 12 selectfont
(Test PDF File) show
endstream
endobj
xref
0 5
0000000000 65535 f 
0000000010 00000 n 
0000000053 00000 n 
0000000101 00000 n 
0000000159 00000 n 
trailer
<< /Size 5 /Root 1 0 R >>
%%EOF'''

# 保存为测试PDF文件
with open('test.pdf', 'w') as f:
    f.write(pdf_content)

print("测试PDF文件已创建")

try:
    # 尝试转换PDF为图片
    print("开始转换PDF为图片...")
    images = convert_from_path('test.pdf', dpi=150, fmt='png')
    print(f"转换成功！生成了{len(images)}张图片")
    
    # 保存图片
    for i, img in enumerate(images):
        img.save(f'test_{i+1}.png', 'PNG')
        print(f"保存图片：test_{i+1}.png")
        
    print("测试完成！")
    
except Exception as e:
    print(f"转换失败：{str(e)}")
    import traceback
    traceback.print_exc()
