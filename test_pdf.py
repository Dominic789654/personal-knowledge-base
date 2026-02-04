"""PDF 处理演示和测试脚本"""

import os
from pathlib import Path

def explain_pdf_processing():
    """解释 PDF 处理流程"""
    print("=" * 60)
    print("📄 PDF 处理流程说明")
    print("=" * 60)

    print("""
当你把 PDF 放入知识库时，会发生以下步骤：

1️⃣  【检测】系统识别 .pdf 文件扩展名

2️⃣  【提取文本】使用 PyPDF2 库提取 PDF 中的文本内容
    - 逐页读取 PDF
    - 提取文本内容
    - 保留基本结构

3️⃣  【分块】将长文本分割成小块（默认 1000 字符）
    - chunk_size: 1000 字符
    - chunk_overlap: 200 字符重叠

4️⃣  【嵌入】使用 Sentence Transformers 转换为向量
    - 模型: all-MiniLM-L6-v2
    - 维度: 384 维向量

5️⃣  【存储】保存到向量数据库
    - data/vectordb/documents.pkl
    - data/vectordb/embeddings.pkl

6️⃣  【可搜索】现在你可以通过自然语言搜索 PDF 内容！

    """)

    print("✅ 支持的 PDF 类型：")
    print("   - 纯文本 PDF")
    print("   - 扫描版 PDF（需要 OCR，暂不支持）")
    print("   - 包含图片的 PDF（图片会被忽略）")
    print("   - 多页 PDF（所有页面都会索引）")

    print("\n⚠️  当前限制：")
    print("   - 表格、公式格式可能丢失")
    print("   - 图片中的文字无法提取")
    print("   - 复杂排版可能不准确")
    print("   - 加密 PDF 无法读取")


def create_sample_pdf():
    """创建一个简单的示例 PDF"""
    print("\n" + "=" * 60)
    print("创建测试 PDF...")
    print("=" * 60)

    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter

        pdf_path = 'data/documents/python_guide.pdf'
        c = canvas.Canvas(pdf_path, pagesize=letter)

        # 第一页
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, 750, "Python 编程完全指南")

        c.setFont("Helvetica", 12)
        c.drawString(100, 720, "第一章：Python 简介")
        c.drawString(100, 700, "Python 是一种高级编程语言，由 Guido van Rossum 于 1991 年创建。")
        c.drawString(100, 680, "")
        c.drawString(100, 660, "主要特点：")
        c.drawString(120, 640, "• 语法简洁易读")
        c.drawString(120, 620, "• 跨平台运行")
        c.drawString(120, 600, "• 丰富的标准库")
        c.drawString(120, 580, "• 强大的社区支持")

        c.showPage()

        # 第二页
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, 750, "第二章：安装与配置")

        c.setFont("Helvetica", 12)
        c.drawString(100, 720, "在 macOS 上安装 Python：")
        c.drawString(100, 700, "")
        c.drawString(100, 680, "方法 1: 使用 Homebrew")
        c.drawString(120, 660, "$ brew install python")
        c.drawString(100, 640, "")
        c.drawString(100, 620, "方法 2: 官方安装包")
        c.drawString(120, 600, "访问 python.org/downloads/")

        c.showPage()

        # 第三页 - 代码示例
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, 750, "第三章：基础语法")

        c.setFont("Helvetica", 12)
        c.drawString(100, 720, "Hello World 示例：")
        c.drawString(100, 690, "print('Hello, World!')")
        c.drawString(100, 670, "")
        c.drawString(100, 650, "变量定义：")
        c.drawString(100, 630, "name = 'Alice'")
        c.drawString(100, 610, "age = 25")
        c.drawString(100, 590, "height = 1.75")

        c.save()

        print(f"✅ 测试 PDF 已创建: {pdf_path}")
        print(f"   包含 3 页，涵盖 Python 基础知识")
        return pdf_path

    except ImportError:
        print("⚠️  需要安装 reportlab 来创建 PDF")
        print("   安装命令: pip install reportlab")
        return None


def test_pdf_processing(pdf_path):
    """测试 PDF 处理"""
    if not pdf_path or not os.path.exists(pdf_path):
        print("\n⚠️  PDF 文件不存在，跳过测试")
        return

    print("\n" + "=" * 60)
    print("测试 PDF 处理...")
    print("=" * 60)

    # 添加 PDF 到知识库
    import sys
    sys.path.insert(0, 'src')

    from loaders import FileLoader
    from storage import VectorStore

    print(f"\n📂 加载 PDF: {pdf_path}")
    loader = FileLoader()

    try:
        documents = loader.load_file(pdf_path)
        print(f"✅ 成功加载 {len(documents)} 个文档块")

        # 显示第一个块的内容
        if documents:
            print(f"\n📝 第一个文档块预览：")
            print("-" * 40)
            content = documents[0]['content'][:300]
            print(content + "...")
            print("-" * 40)

        # 添加到向量库
        print(f"\n💾 添加到向量数据库...")
        vector_store = VectorStore()
        vector_store.add_documents(documents)
        print(f"✅ PDF 已成功索引！")

        # 测试搜索
        print(f"\n🔍 测试语义搜索...")
        results = vector_store.search("如何安装 Python", top_k=2)
        print(f"✅ 找到 {len(results)} 个相关结果")

        for i, result in enumerate(results, 1):
            print(f"\n   [{i}] 相关度: {result['score']:.3f}")
            print(f"       内容: {result['content'][:100]}...")

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()


def show_usage_example():
    """展示使用示例"""
    print("\n" + "=" * 60)
    print("💡 使用示例")
    print("=" * 60)

    print("""
# 将你的 PDF 添加到知识库：

python src/cli/main.py add-file ~/Documents/论文.pdf
python src/cli/main.py add-file ~/Downloads/电子书/
python src/cli/main.py add-file ~/Documents/参考资料/

# 搜索 PDF 内容：

python src/cli/main.py search "Python 的特点"
python src/cli/main.py search "如何安装 Homebrew"

# 提问：

python src/cli/main.py ask "Python 有哪些主要特点？"
python src/cli/main.py ask "在 macOS 上如何安装 Python？"

# 查看统计：

python src/cli/main.py stats
    """)


if __name__ == '__main__':
    # 1. 解释流程
    explain_pdf_processing()

    # 2. 创建测试 PDF
    pdf_path = create_sample_pdf()

    # 3. 测试处理
    if pdf_path:
        test_pdf_processing(pdf_path)

    # 4. 显示使用示例
    show_usage_example()

    print("\n" + "=" * 60)
    print("🎉 完成！")
    print("=" * 60)
