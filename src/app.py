import streamlit as st
import os
from pathlib import Path
from openai import OpenAI
import tempfile
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 页面配置
st.set_page_config(
    page_title=os.getenv("APP_TITLE", "论文阅读辅助工具"),
    page_icon=os.getenv("APP_ICON", "📚"),
    layout="wide"
)

# 初始化OpenAI客户端
@st.cache_resource
def get_openai_client():
    api_key = os.getenv("MOONSHOT_API_KEY")
    base_url = os.getenv("MOONSHOT_BASE_URL", "https://api.moonshot.cn/v1")
    
    if not api_key:
        st.error("❌ 请设置 MOONSHOT_API_KEY 环境变量")
        st.stop()
    
    return OpenAI(
        api_key=api_key,
        base_url=base_url,
    )

# 侧边栏
with st.sidebar:
    st.title("📚 论文阅读辅助工具")
    
    # 文档上传
    st.header("📄 文档上传")
    uploaded_file = st.file_uploader(
        "选择论文文件",
        type=['pdf', 'doc', 'docx', 'txt'],
        help="支持PDF、Word文档和文本文件"
    )
    
    # 功能列表
    st.header("🔧 功能列表")
    function_choice = st.radio(
        "选择功能",
        ["论文导读", "精准问答", "对比阅读", "代码复现"],
        index=0
    )

# 主界面
st.title("📖 论文阅读辅助工具")
st.markdown("---")

# 如果上传了文件，显示文件信息
if uploaded_file is not None:
    st.success(f"✅ 已上传文件: {uploaded_file.name}")
    
    # 保存上传的文件到临时目录
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_file_path = tmp_file.name
    
    # 根据选择的功能显示不同内容
    if function_choice == "论文导读":
        st.header("📖 论文导读")
        
        if st.button("开始分析论文", type="primary"):
            with st.spinner("正在分析论文内容，请稍候..."):
                try:
                    client = get_openai_client()
                    
                    # 上传文件到Moonshot API
                    file_object = client.files.create(
                        file=Path(tmp_file_path), 
                        purpose="file-extract"
                    )
                    
                    # 获取文件内容
                    file_content = client.files.content(file_id=file_object.id).text
                    
                    # 构建消息
                    messages = [
                        {
                            "role": "system",
                            "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。",
                        },
                        {
                            "role": "system",
                            "content": file_content,
                        },
                        {"role": "user", "content": f"""请对论文《{uploaded_file.name}》进行详细的导读分析，按照以下结构进行：

## 📋 论文基本信息
- 论文标题
- 作者信息
- 发表期刊/会议
- 发表时间

## 🎯 研究背景与动机
- 研究领域和背景
- 研究问题和动机
- 现有研究的不足

## 🔬 研究方法
- 研究方法和实验设计
- 使用的数据集和工具
- 技术路线和算法

## 📊 主要发现与结果
- 核心实验结果
- 关键数据和指标
- 创新点和贡献

## 💡 结论与意义
- 主要结论
- 理论意义和实际应用价值
- 研究局限性和未来工作

## 🔍 关键要点总结
- 3-5个最重要的观点
- 对读者的启发和建议

请确保分析全面、准确，并突出论文的核心价值。"""},
                    ]
                    
                    # 调用API获取回答
                    completion = client.chat.completions.create(
                        model="kimi-k2-0905-preview",
                        messages=messages,
                        temperature=0.6,
                    )
                    
                    # 显示结果
                    st.markdown("### 📋 论文导读结果")
                    st.markdown(completion.choices[0].message.content)
                    
                except Exception as e:
                    st.error(f"❌ 分析失败: {str(e)}")
                finally:
                    # 清理临时文件
                    if os.path.exists(tmp_file_path):
                        os.unlink(tmp_file_path)
    
    elif function_choice == "精准问答":
        st.header("❓ 精准问答")
        st.info("💡 上传文档后，您可以针对论文内容进行多轮对话")
        
        if uploaded_file:
            # 初始化对话历史
            if "chat_history" not in st.session_state:
                st.session_state.chat_history = []
            
            # 显示对话历史
            if st.session_state.chat_history:
                st.markdown("### 💬 对话历史")
                for i, message in enumerate(st.session_state.chat_history):
                    if message["role"] == "user":
                        with st.chat_message("user"):
                            st.write(message["content"])
                    else:
                        with st.chat_message("assistant"):
                            st.write(message["content"])
            
            # 输入框
            with st.form("question_form", clear_on_submit=True):
                question = st.text_input(
                    "请输入您的问题：", 
                    placeholder="例如：这篇论文的主要贡献是什么？",
                    key="question_input"
                )
                col1, col2 = st.columns([1, 4])
                with col1:
                    submit_question = st.form_submit_button("提问", type="primary")
                with col2:
                    clear_chat = st.form_submit_button("清空对话")
            
            # 清空对话
            if clear_chat:
                st.session_state.chat_history = []
                st.rerun()
            
            # 处理提问
            if submit_question and question:
                # 添加用户问题到历史
                st.session_state.chat_history.append({
                    "role": "user", 
                    "content": question
                })
                
                with st.spinner("正在分析问题，请稍候..."):
                    try:
                        client = get_openai_client()
                        
                        # 上传文件到Moonshot API
                        file_object = client.files.create(
                            file=Path(tmp_file_path), 
                            purpose="file-extract"
                        )
                        
                        # 获取文件内容
                        file_content = client.files.content(file_id=file_object.id).text
                        
                        # 构建消息 - 包含对话历史
                        messages = [
                            {
                                "role": "system",
                                "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。",
                            },
                            {
                                "role": "system",
                                "content": f"以下是论文《{uploaded_file.name}》的内容：\n{file_content}",
                            }
                        ]
                        
                        # 添加对话历史
                        for msg in st.session_state.chat_history:
                            messages.append({
                                "role": msg["role"],
                                "content": msg["content"]
                            })
                        
                        # 调用API获取回答
                        completion = client.chat.completions.create(
                            model="kimi-k2-0905-preview",
                            messages=messages,
                            temperature=0.6,
                        )
                        
                        # 获取回答
                        answer = completion.choices[0].message.content
                        
                        # 添加AI回答到历史
                        st.session_state.chat_history.append({
                            "role": "assistant", 
                            "content": answer
                        })
                        
                        # 显示最新回答
                        with st.chat_message("assistant"):
                            st.write(answer)
                        
                        # 重新运行以显示完整对话
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ 问答失败: {str(e)}")
                    finally:
                        # 清理临时文件
                        if os.path.exists(tmp_file_path):
                            os.unlink(tmp_file_path)
    
    elif function_choice == "对比阅读":
        st.header("📊 对比阅读")
        st.info("💡 上传两个文档进行深度对比分析")
        
        # 文档上传区域
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📄 文档A")
            doc_a = st.file_uploader(
                "选择第一篇文档",
                type=['pdf', 'doc', 'docx', 'txt'],
                key="doc_a",
                help="第一篇要对比的文档"
            )
            if doc_a:
                st.success(f"✅ 已上传: {doc_a.name}")
        
        with col2:
            st.markdown("### 📄 文档B")
            doc_b = st.file_uploader(
                "选择第二篇文档",
                type=['pdf', 'doc', 'docx', 'txt'],
                key="doc_b",
                help="第二篇要对比的文档"
            )
            if doc_b:
                st.success(f"✅ 已上传: {doc_b.name}")
        
        # 对比选项
        if doc_a and doc_b:
            st.markdown("### ⚙️ 对比选项")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                comparison_type = st.selectbox(
                    "对比类型",
                    ["全面对比", "研究方法对比", "实验结果对比", "创新点对比", "应用场景对比"],
                    help="选择对比的重点方向"
                )
            
            with col2:
                detail_level = st.selectbox(
                    "详细程度",
                    ["简要对比", "详细对比", "深度分析"],
                    help="选择分析的详细程度"
                )
            
            with col3:
                output_format = st.selectbox(
                    "输出格式",
                    ["对比表格", "逐项分析", "综合报告"],
                    help="选择结果展示格式"
                )
            
            # 开始对比按钮
            if st.button("🔍 开始对比分析", type="primary"):
                with st.spinner("正在分析两篇文档，请稍候..."):
                    try:
                        client = get_openai_client()
                        
                        # 保存文档到临时文件
                        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(doc_a.name).suffix) as tmp_file_a:
                            tmp_file_a.write(doc_a.getvalue())
                            tmp_file_path_a = tmp_file_a.name
                        
                        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(doc_b.name).suffix) as tmp_file_b:
                            tmp_file_b.write(doc_b.getvalue())
                            tmp_file_path_b = tmp_file_b.name
                        
                        # 上传文档到API
                        file_object_a = client.files.create(
                            file=Path(tmp_file_path_a), 
                            purpose="file-extract"
                        )
                        file_object_b = client.files.create(
                            file=Path(tmp_file_path_b), 
                            purpose="file-extract"
                        )
                        
                        # 获取文档内容
                        content_a = client.files.content(file_id=file_object_a.id).text
                        content_b = client.files.content(file_id=file_object_b.id).text
                        
                        # 构建对比分析提示词
                        comparison_prompt = f"""请对以下两篇文档进行{comparison_type}分析，详细程度为{detail_level}，输出格式为{output_format}。

文档A: {doc_a.name}
文档B: {doc_b.name}

请按照以下结构进行对比分析：

## 📋 文档基本信息对比
- 标题对比
- 作者信息对比
- 发表信息对比
- 研究领域对比

## 🎯 研究内容对比
- 研究问题对比
- 研究目标对比
- 研究背景对比
- 研究动机对比

## 🔬 方法论对比
- 研究方法对比
- 实验设计对比
- 数据集对比
- 技术路线对比

## 📊 实验结果对比
- 主要发现对比
- 性能指标对比
- 实验结果对比
- 创新点对比

## 💡 结论与意义对比
- 主要结论对比
- 理论贡献对比
- 实际应用对比
- 局限性对比

## 🔍 综合对比分析
- 相似点总结
- 差异点总结
- 优劣分析
- 互补性分析

## 📈 发展趋势分析
- 研究趋势分析
- 技术发展方向
- 未来研究建议

请确保分析客观、全面，突出两篇文档的核心差异和联系。"""

                        # 构建消息
                        messages = [
                            {
                                "role": "system",
                                "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。",
                            },
                            {
                                "role": "system",
                                "content": f"文档A内容：\n{content_a}\n\n文档B内容：\n{content_b}",
                            },
                            {"role": "user", "content": comparison_prompt},
                        ]
                        
                        # 调用API获取对比分析
                        completion = client.chat.completions.create(
                            model="kimi-k2-0905-preview",
                            messages=messages,
                            temperature=0.4,
                        )
                        
                        # 获取分析结果
                        analysis_result = completion.choices[0].message.content
                        
                        # 显示对比分析结果
                        st.markdown("### 📊 对比分析结果")
                        st.markdown(analysis_result)
                        
                        # 生成对比摘要
                        st.markdown("### 📝 对比摘要")
                        
                        # 创建摘要提示词
                        summary_prompt = f"""基于以上对比分析，请生成一个简洁的对比摘要，包括：

1. 两篇文档的核心差异（3-5个要点）
2. 主要相似点（2-3个要点）
3. 研究价值评估
4. 推荐阅读顺序

文档A: {doc_a.name}
文档B: {doc_b.name}"""
                        
                        summary_messages = [
                            {
                                "role": "system",
                                "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手。",
                            },
                            {
                                "role": "system",
                                "content": f"文档A内容：\n{content_a}\n\n文档B内容：\n{content_b}\n\n对比分析结果：\n{analysis_result}",
                            },
                            {"role": "user", "content": summary_prompt},
                        ]
                        
                        summary_completion = client.chat.completions.create(
                            model="kimi-k2-0905-preview",
                            messages=summary_messages,
                            temperature=0.3,
                        )
                        
                        summary_result = summary_completion.choices[0].message.content
                        st.markdown(summary_result)
                        
                        # 提供下载功能
                        st.markdown("### 💾 下载对比报告")
                        
                        # 生成完整的对比报告
                        full_report = f"""# 文档对比分析报告

## 对比文档
- 文档A: {doc_a.name}
- 文档B: {doc_b.name}
- 对比类型: {comparison_type}
- 详细程度: {detail_level}
- 分析时间: {st.session_state.get('current_time', 'N/A')}

## 对比分析结果

{analysis_result}

## 对比摘要

{summary_result}

---
*本报告由论文阅读辅助工具自动生成*
"""
                        
                        # 提供报告下载
                        st.download_button(
                            label="📄 下载完整对比报告",
                            data=full_report,
                            file_name=f"对比分析报告_{doc_a.name.split('.')[0]}_vs_{doc_b.name.split('.')[0]}.md",
                            mime="text/markdown"
                        )
                        
                        # 清理临时文件
                        if os.path.exists(tmp_file_path_a):
                            os.unlink(tmp_file_path_a)
                        if os.path.exists(tmp_file_path_b):
                            os.unlink(tmp_file_path_b)
                        
                    except Exception as e:
                        st.error(f"❌ 对比分析失败: {str(e)}")
        
        else:
            if not doc_a and not doc_b:
                st.info("👆 请上传两个文档开始对比分析")
            elif not doc_a:
                st.warning("⚠️ 请上传文档A")
            elif not doc_b:
                st.warning("⚠️ 请上传文档B")
    
    elif function_choice == "代码复现":
        st.header("💻 代码复现")
        st.info("💡 此功能将帮助您从论文中提取代码信息并生成复现脚本")
        
        if uploaded_file:
            if st.button("开始代码复现分析", type="primary"):
                with st.spinner("正在分析论文中的代码信息，请稍候..."):
                    try:
                        client = get_openai_client()
                        
                        # 上传文件到Moonshot API
                        file_object = client.files.create(
                            file=Path(tmp_file_path), 
                            purpose="file-extract"
                        )
                        
                        # 获取文件内容
                        file_content = client.files.content(file_id=file_object.id).text
                        
                        # 构建消息 - 专门用于代码复现
                        messages = [
                            {
                                "role": "system",
                                "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。",
                            },
                            {
                                "role": "system",
                                "content": file_content,
                            },
                            {"role": "user", "content": f"""请分析论文《{uploaded_file.name}》中的代码实现相关内容，并生成完整的代码复现包。请按照以下结构提供：

## 📋 代码复现分析

### 1. 算法概述
- 论文中使用的主要算法
- 核心算法步骤
- 关键技术点

### 2. 数据集信息
- 使用的数据集名称和来源
- 数据预处理步骤
- 数据格式和结构

### 3. 实验设置
- 训练参数配置
- 硬件要求
- 软件环境依赖

### 4. 代码实现
请生成以下Python脚本：

**a) 数据集准备脚本 (data_preparation.py)**
- 数据下载和预处理
- 数据加载和批处理
- 数据增强（如果有）

**b) 模型训练脚本 (train.py)**
- 模型定义
- 训练循环
- 损失函数和优化器
- 模型保存

**c) 模型评估脚本 (evaluate.py)**
- 测试集评估
- 性能指标计算
- 结果可视化

**d) 配置文件 (config.py)**
- 超参数配置
- 路径设置
- 模型参数

**e) 依赖文件 (requirements.txt)**
- Python包依赖
- 版本要求

**f) 说明文档 (README.md)**
- 项目介绍
- 安装说明
- 使用方法
- 复现步骤

请确保生成的代码：
1. 基于论文的实际内容
2. 代码结构清晰，注释完整
3. 可以直接运行（需要用户提供数据集）
4. 包含必要的错误处理
5. 遵循Python最佳实践

请为每个文件提供完整的代码内容。"""},
                        ]
                        
                        # 调用API获取回答
                        completion = client.chat.completions.create(
                            model="kimi-k2-0905-preview",
                            messages=messages,
                            temperature=0.3,  # 降低温度以获得更稳定的代码生成
                        )
                        
                        # 获取回答
                        answer = completion.choices[0].message.content
                        
                        # 显示分析结果
                        st.markdown("### 📋 代码复现分析结果")
                        st.markdown(answer)
                        
                        # 解析并生成可下载的文件
                        st.markdown("### 📁 生成的文件")
                        
                        # 尝试从回答中提取代码文件
                        import re
                        
                        # 定义要提取的文件
                        files_to_extract = [
                            "data_preparation.py",
                            "train.py", 
                            "evaluate.py",
                            "config.py",
                            "requirements.txt",
                            "README.md"
                        ]
                        
                        generated_files = {}
                        
                        # 使用正则表达式提取代码块
                        code_pattern = r'```(?:python|py|txt|markdown|md)?\n(.*?)\n```'
                        code_blocks = re.findall(code_pattern, answer, re.DOTALL)
                        
                        # 尝试匹配文件名和内容
                        for i, file_name in enumerate(files_to_extract):
                            if i < len(code_blocks):
                                generated_files[file_name] = code_blocks[i]
                            else:
                                # 如果没有足够的代码块，生成基础模板
                                if file_name == "data_preparation.py":
                                    generated_files[file_name] = '''# 数据集准备脚本
import os
import torch
from torch.utils.data import Dataset, DataLoader
import numpy as np

class CustomDataset(Dataset):
    def __init__(self, data_path, transform=None):
        self.data_path = data_path
        self.transform = transform
        # 在这里添加数据加载逻辑
        
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        # 在这里添加数据获取逻辑
        pass

def prepare_data():
    """准备训练数据"""
    # 在这里添加数据预处理逻辑
    pass

if __name__ == "__main__":
    prepare_data()
'''
                                elif file_name == "train.py":
                                    generated_files[file_name] = '''# 模型训练脚本
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from config import Config

class Model(nn.Module):
    def __init__(self):
        super(Model, self).__init__()
        # 在这里定义模型结构
        
    def forward(self, x):
        # 在这里定义前向传播
        pass

def train_model():
    """训练模型"""
    # 在这里添加训练逻辑
    pass

if __name__ == "__main__":
    train_model()
'''
                                elif file_name == "evaluate.py":
                                    generated_files[file_name] = '''# 模型评估脚本
import torch
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score

def evaluate_model(model, test_loader):
    """评估模型性能"""
    # 在这里添加评估逻辑
    pass

if __name__ == "__main__":
    # 在这里添加评估调用
    pass
'''
                                elif file_name == "config.py":
                                    generated_files[file_name] = '''# 配置文件
class Config:
    # 数据配置
    DATA_PATH = "data/"
    BATCH_SIZE = 32
    
    # 模型配置
    LEARNING_RATE = 0.001
    EPOCHS = 100
    
    # 其他配置
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
'''
                                elif file_name == "requirements.txt":
                                    generated_files[file_name] = '''torch>=1.9.0
numpy>=1.21.0
scikit-learn>=1.0.0
matplotlib>=3.5.0
pandas>=1.3.0
'''
                                elif file_name == "README.md":
                                    generated_files[file_name] = f'''# {uploaded_file.name} 代码复现

## 项目介绍
基于论文《{uploaded_file.name}》的代码复现项目。

## 安装说明
```bash
pip install -r requirements.txt
```

## 使用方法
1. 准备数据集
2. 运行训练脚本
3. 评估模型性能

## 文件说明
- `data_preparation.py`: 数据集准备
- `train.py`: 模型训练
- `evaluate.py`: 模型评估
- `config.py`: 配置文件
'''
                        
                        # 显示生成的文件并提供下载
                        for file_name, content in generated_files.items():
                            st.markdown(f"#### 📄 {file_name}")
                            st.code(content, language="python" if file_name.endswith('.py') else "text")
                            
                            # 提供下载按钮
                            st.download_button(
                                label=f"下载 {file_name}",
                                data=content,
                                file_name=file_name,
                                mime="text/plain"
                            )
                            st.markdown("---")
                        
                        # 提供打包下载
                        import zipfile
                        import io
                        
                        zip_buffer = io.BytesIO()
                        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                            for file_name, content in generated_files.items():
                                zip_file.writestr(file_name, content)
                        
                        zip_buffer.seek(0)
                        
                        st.download_button(
                            label="📦 下载完整代码包",
                            data=zip_buffer.getvalue(),
                            file_name=f"{uploaded_file.name}_code_reproduction.zip",
                            mime="application/zip"
                        )
                        
                    except Exception as e:
                        st.error(f"❌ 代码复现分析失败: {str(e)}")
                    finally:
                        # 清理临时文件
                        if os.path.exists(tmp_file_path):
                            os.unlink(tmp_file_path)
        else:
            st.info("👆 请先上传论文文件")
    

else:
    st.info("👆 请在左侧上传论文文件开始使用")
    
    # 显示功能介绍
    st.markdown("### 🎯 功能特色")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **📖 论文导读**
        - 自动提取论文核心内容
        - 生成结构化摘要
        - 突出关键观点和结论
        """)
        
        st.markdown("""
        **❓ 精准问答**
        - 基于论文内容智能问答
        - 支持中英文提问
        - 提供详细准确的回答
        """)
    
    with col2:
        st.markdown("""
        **📊 对比阅读**
        - 多篇论文对比分析
        - 发现研究趋势和差异
        - 生成对比报告
        """)
        
        st.markdown("""
        **💻 代码复现**
        - 提取论文中的算法
        - 生成可运行代码
        - 提供复现指导
        """)

# 页脚
st.markdown("---")
st.markdown("🤖 由 Moonshot AI 提供技术支持")
