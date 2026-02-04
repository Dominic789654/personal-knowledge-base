"""创建知识库可视化图表"""

import sys
sys.path.insert(0, 'src')

from storage import VectorStore
from pathlib import Path
from collections import Counter

def create_visualization():
    """创建 ASCII 艺术风格的知识库可视化"""

    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                    🧠 个人 AI 知识库结构可视化                               ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")

    # 加载向量库
    vector_store = VectorStore()

    # 按文件分组统计
    file_stats = {}
    for doc in vector_store.documents:
        source = Path(doc['metadata']['source']).name
        if source not in file_stats:
            file_stats[source] = {
                'chunks': 0,
                'chars': 0,
                'type': doc['metadata'].get('extension', '')
            }
        file_stats[source]['chunks'] += 1
        file_stats[source]['chars'] += len(doc['content'])

    # 创建可视化
    total_chunks = len(vector_store.documents)
    total_chars = sum(fs['chars'] for fs in file_stats.values())

    print("📊 知识库概览")
    print("─" * 80)
    print(f"总文档块: {total_chunks} 个")
    print(f"总字符数: {total_chars:,} 字符")
    print(f"向量维度: 384 维")
    print(f"文件数量: {len(file_stats)} 个")
    print(f"磁盘占用: ~517 KB")
    print()

    print("📚 文件分布")
    print("─" * 80)

    # 按块数排序
    sorted_files = sorted(file_stats.items(), key=lambda x: x[1]['chunks'], reverse=True)

    for filename, stats in sorted_files:
        chunks = stats['chunks']
        chars = stats['chars']
        pct = (chunks / total_chunks) * 100

        # 计算条形长度
        bar_length = int((chunks / total_chunks) * 50)
        bar = "█" * bar_length + "░" * (50 - bar_length)

        print(f"\n📄 {filename}")
        print(f"   类型: {stats['type'] or 'unknown'}")
        print(f"   文档块: {chunks} 个 ({pct:.1f}%)")
        print(f"   字符数: {chars:,} 字符")
        print(f"   占比: [{bar}]")

    print("\n\n🔍 搜索能力矩阵")
    print("─" * 80)

    # 创建一个搜索能力矩阵
    search_topics = {
        "Python": ["语法", "异步", "装饰器", "函数"],
        "机器学习": ["线性回归", "神经网络", "模型评估", "训练"],
        "Qwen3": ["架构", "性能", "Benchmark", "代码生成"]
    }

    for category, topics in search_topics.items():
        print(f"\n{category}:")
        for topic in topics:
            query = f"{category} {topic}"
            results = vector_store.search(query, top_k=1)

            if results:
                score = results[0]['score']
                source = Path(results[0]['metadata']['source']).name

                # 评分可视化
                if score >= 0.5:
                    rating = "🟢 优秀"
                elif score >= 0.3:
                    rating = "🟡 良好"
                else:
                    rating = "🔴 一般"

                print(f"  ├─ {topic:12s} → {score:.3f} {rating}")
                print(f"  │  └─ 来源: {source}")
            else:
                print(f"  ├─ {topic:12s} → ❌ 未找到")

    print("\n\n📈 数据流向")
    print("─" * 80)
    print("""
    原始文档
       │
       ├─ 📄 test_notes.md (2 chunks)
       ├─ 📄 ml_notes.md (2 chunks)
       ├─ 📄 qwen3_report.pdf (116 chunks)
       └─ 📄 CLAUDE.md (1 chunk)
       │
       ↓
    【文本提取】
       │
       ↓
    【分块处理】chunk_size=1000, overlap=200
       │
       ↓
    【向量化】all-MiniLM-L6-v2 (384维)
       │
       ↓
    💾 向量数据库 (data/vectordb/)
       │
       ├─ documents.pkl (108 KB) ← 文档内容
       └─ embeddings.pkl (409 KB) ← 向量数据
       │
       ↓
    🔍 语义搜索引擎
       │
       ↓
    ✨ 自然语言问答
    """)

    print("\n🎯 使用场景")
    print("─" * 80)
    print("""
1. 💻 代码查询
   └─ "如何使用 Python 装饰器？"
   └─ "PyTorch 如何定义神经网络？"

2. 📚 技术学习
   └─ "什么是线性回归？"
   └─ "监督学习和无监督学习的区别"

3. 📖 文档检索
   └─ "Qwen3 的模型架构"
   └─ "SWE-Bench 测试结果"

4. 🔬 跨文档关联
   └─ "Python 在机器学习中的应用"
   └─ "不同模型的性能对比"
    """)

    print("\n💡 扩展方向")
    print("─" * 80)
    print("""
📥 添加更多内容
├── 论文、技术文档 (PDF)
├── 代码仓库 (GitHub)
├── 网页文章 (URL)
└── 个人笔记 (Markdown)

🤖 集成 AI 能力
├── ChatGPT API → 完整答案生成
├── Claude API → 高质量回复
├── 本地 LLM → 离线使用
└── 多模态 → 图片、音频支持

🚀 功能增强
├── Web UI → 可视化界面
├── API 服务 → 远程访问
├── 定时同步 → 自动更新
└── 协作共享 → 团队知识库
    """)

    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "  ✨ 你的个人 AI 知识库已经就绪！开始探索吧！".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝")


if __name__ == '__main__':
    create_visualization()
