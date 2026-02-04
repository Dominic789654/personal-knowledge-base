"""探索和可视化知识库内容"""

import sys
import os
sys.path.insert(0, 'src')

from storage import VectorStore
import pickle
from pathlib import Path

def explore_knowledge_base():
    """探索知识库的详细内容"""

    print("=" * 80)
    print("🧠 个人 AI 知识库内容探索")
    print("=" * 80)

    # 1. 基本信息
    print("\n📂 文件系统结构")
    print("-" * 80)

    data_dir = Path('data')
    for category in ['documents', 'vectordb']:
        cat_dir = data_dir / category
        if cat_dir.exists():
            files = list(cat_dir.glob('*'))
            print(f"\n{category}/")
            for f in sorted(files):
                if f.is_file():
                    size = f.stat().st_size
                    size_mb = size / (1024 * 1024)
                    print(f"  ├── {f.name} ({size:.1f} KB)" if size < 1024*1024 else f"  ├── {f.name} ({size_mb:.2f} MB)")

    # 2. 向量数据库内容
    print("\n\n💾 向量数据库详情")
    print("-" * 80)

    vector_store = VectorStore()

    print(f"\n总文档数: {len(vector_store.documents)}")
    print(f"总向量数: {len(vector_store.embeddings)}")
    print(f"向量维度: {len(vector_store.embeddings[0]) if vector_store.embeddings else 'N/A'}")

    # 3. 按文件分组
    print("\n\n📚 按源文件分组")
    print("-" * 80)

    from collections import defaultdict
    file_groups = defaultdict(list)

    for doc in vector_store.documents:
        source = doc['metadata'].get('source', 'Unknown')
        file_groups[source].append(doc)

    print(f"\n共有 {len(file_groups)} 个不同的源文件:\n")

    for source, docs in sorted(file_groups.items()):
        source_name = Path(source).name
        doc_type = docs[0]['metadata'].get('extension', '')
        print(f"📄 {source_name}")
        print(f"   类型: {doc_type}")
        print(f"   文档块: {len(docs)} 个")

        # 显示第一个块的内容预览
        if docs:
            preview = docs[0]['content'][:150].replace('\n', ' ')
            print(f"   预览: {preview}...")

        # 计算总字符数
        total_chars = sum(len(d['content']) for d in docs)
        print(f"   总字符: {total_chars:,}")
        print()

    # 4. 文档块示例
    print("\n\n📝 文档块示例")
    print("-" * 80)

    print("\n显示 3 个不同类型的文档块:\n")

    shown_sources = set()
    count = 0

    for doc in vector_store.documents:
        source = doc['metadata'].get('source', 'Unknown')

        if source not in shown_sources and count < 3:
            shown_sources.add(source)
            count += 1

            source_name = Path(source).name
            chunk_id = doc['metadata'].get('chunk_id', 0)

            print(f"【{count}】{source_name} (Chunk #{chunk_id})")
            print("-" * 40)

            content = doc['content']
            if len(content) > 300:
                content = content[:300] + "..."

            print(content)
            print()

    # 5. 搜索能力演示
    print("\n\n🔍 搜索能力演示")
    print("-" * 80)

    test_queries = [
        "Python 异步编程",
        "机器学习算法",
        "Qwen3 模型性能"
    ]

    for query in test_queries:
        print(f"\n查询: {query}")
        results = vector_store.search(query, top_k=2)

        if results:
            for i, result in enumerate(results, 1):
                source = Path(result['metadata']['source']).name
                print(f"  {i}. {source}")
                print(f"     相关度: {result['score']:.3f}")
                print(f"     内容: {result['content'][:80]}...")
        else:
            print("  未找到相关结果")

    # 6. 统计信息
    print("\n\n📊 知识库统计")
    print("-" * 80)

    stats = vector_store.get_stats()

    print(f"\n总文档数: {stats['total_documents']}")
    print(f"总嵌入向量: {stats['total_embeddings']}")
    print(f"存储位置: {stats['persist_directory']}")

    if stats['types']:
        print(f"\n按类型分布:")
        for doc_type, count in sorted(stats['types'].items()):
            print(f"  - {doc_type}: {count} 个")

    # 计算存储大小
    docs_file = Path('data/vectordb/documents.pkl')
    embs_file = Path('data/vectordb/embeddings.pkl')

    if docs_file.exists() and embs_file.exists():
        docs_size = docs_file.stat().st_size / 1024  # KB
        embs_size = embs_file.stat().st_size / 1024  # KB
        total_size = docs_size + embs_size

        print(f"\n磁盘占用:")
        print(f"  - documents.pkl: {docs_size:.1f} KB")
        print(f"  - embeddings.pkl: {embs_size:.1f} KB")
        print(f"  - 总计: {total_size:.1f} KB")

    print("\n" + "=" * 80)
    print("✨ 知识库探索完成！")
    print("=" * 80)


if __name__ == '__main__':
    explore_knowledge_base()
