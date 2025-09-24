# 论文阅读辅助工具

一个基于Streamlit和Moonshot AI的智能论文阅读辅助工具，帮助用户更好地理解和分析学术论文。

## 功能特色

- 📖 **论文导读**: 自动提取论文核心内容，生成结构化摘要
- ❓ **精准问答**: 基于论文内容进行智能问答
- 📊 **对比阅读**: 多篇论文对比分析
- 💻 **代码复现**: 提取论文算法并生成可运行代码

## 安装和运行

### 1. 克隆项目
```bash
git clone <repository-url>
cd kimi-demo/v1
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 配置环境变量
复制环境变量示例文件：
```bash
cp env.example .env
```

编辑 `.env` 文件，填入你的API密钥：
```env
# Moonshot AI API 配置
MOONSHOT_API_KEY=your_moonshot_api_key_here
MOONSHOT_BASE_URL=https://api.moonshot.cn/v1

# 应用配置
APP_TITLE=论文阅读辅助工具
APP_ICON=📚
```

### 4. 运行应用
```bash
streamlit run src/app.py
```

应用将在浏览器中自动打开，默认地址为 `http://localhost:8501`

## 环境变量说明

| 变量名 | 说明 | 默认值 | 必需 |
|--------|------|--------|------|
| `MOONSHOT_API_KEY` | Moonshot AI API密钥 | - | 是 |
| `MOONSHOT_BASE_URL` | Moonshot AI API基础URL | https://api.moonshot.cn/v1 | 否 |
| `APP_TITLE` | 应用标题 | 论文阅读辅助工具 | 否 |
| `APP_ICON` | 应用图标 | 📚 | 否 |

## 使用方法

1. 在左侧侧边栏上传论文文件（支持PDF、Word文档等格式）
2. 选择要使用的功能
3. 点击相应按钮开始分析

## 技术栈

- **前端**: Streamlit
- **AI服务**: Moonshot AI (Kimi)
- **文件处理**: OpenAI API
- **后端**: Python

## 注意事项

- 确保网络连接正常，以便访问Moonshot AI API
- 上传的文件会临时保存到本地，使用完毕后自动清理
- 建议上传的论文文件不要过大，以确保处理速度
- 请妥善保管你的API密钥，不要将其提交到版本控制系统

## 开源协议

本项目采用 MIT 协议开源，详见 LICENSE 文件。

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目！

## 许可证

MIT License
