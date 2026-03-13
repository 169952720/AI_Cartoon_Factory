# AI漫剧自动生成系统

## 📋 项目简介
这是一个基于AI技术的自动漫剧生成系统，能够将小说自动转换为视频漫剧。系统集成了小说搜索、剧情分析、角色设计、场景生成、视频合成等功能。

## ✨ 主要功能
- 🔍 自动搜索小说内容
- 📖 智能分析剧情和角色
- 🎨 AI生成角色设计图
- 🎬 AI生成分镜剧本
- 🖼️ AI生成场景图片
- 🎥 AI生成动态视频
- 🎤 AI生成角色配音
- 🎞️ 自动合成完整漫剧
- 🌐 Web用户界面
- 🖥️ 命令行接口

## 🚀 快速开始

### 方式一：简洁版（推荐）
```bash
# 1. 克隆或创建项目
git clone <your-repo-url>
cd ai-novel-to-cartoon

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env
# 编辑.env文件，填入您的API密钥
```

### 方式二：详细版
```bash
# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
Windows: venv\Scripts\activate
Linux/Mac: source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 配置API密钥
1. 复制环境变量文件：
   ```bash
   cp .env.example .env
   ```

2. 编辑 `.env` 文件，填入您的API密钥：
   - 火山引擎API密钥
   - 即梦AI配置
   - 百度搜索API（可选）

### 3. 运行系统

#### 命令行模式
```bash
python main.py "斗破苍穹"
```

#### Web界面模式
```bash
python web_ui.py
```

## 📁 项目结构
```
ai-novel-to-cartoon/
├── config/                  # 配置文件
├── src/                    # 源代码
│   ├── novel_searcher/     # 小说搜索
│   │   ├── baidu_searcher.py
│   │   ├── novel_api.py
│   │   └── web_crawler.py
│   ├── script_generator/   # 剧本生成
│   │   ├── doubao_client.py
│   │   ├── prompt_engineer.py
│   │   ├── script_formatter.py
│   │   ├── script_generator.py
│   │   └── story_analyzer.py
│   ├── visual_generator/   # 视觉生成
│   │   ├── jimeng_client.py
│   │   ├── scene_generator.py
│   │   ├── video_animator.py
│   │   ├── character_designer.py
│   │   └── visual_enhancer.py
│   ├── audio_generator/    # 音频生成
│   │   ├── tts_client.py
│   │   ├── audio_mixer.py
│   │   ├── voice_designer.py
│   │   └── sound_effect_generator.py
│   ├── remix_optimizer/    # 二创优化 ✨
│   │   ├── copyright_checker.py      # 版权检测
│   │   ├── quality_controller.py     # 质量控制
│   │   ├── thinking_engine.py        # AI思考引擎
│   │   └── originality_enhancer.py   # 原创性增强器
│   └── utils/              # 工具函数
│       ├── file_manager.py
│       └── progress_tracker.py
├── output/                 # 输出文件
│   ├── outlines/          # 故事大纲
│   ├── plans/             # 分镜计划
│   └── shots/             # 镜头序列
├── assets/                # 资源文件
├── main.py                # 主程序
├── requirements.txt       # 依赖包
├── .env.example           # 环境变量示例
└── README.md              # 使用说明
```

## 🔧 技术栈
- Python 3.8+
- 火山引擎SDK
- MoviePy
- Pillow
- OpenCV
- Gradio
- Streamlit

## 📝 使用说明
1. **小说搜索**：输入小说名称或URL
2. **剧情分析**：系统自动分析小说内容
3. **角色设计**：AI生成角色形象
4. **场景生成**：AI生成场景图片
5. **视频合成**：自动合成漫剧视频
6. **音频处理**：生成角色配音和背景音乐

## ⚠️ 注意事项
- 需要配置有效的火山引擎API密钥
- 生成过程可能需要较长时间
- 请确保有足够的存储空间
- 建议在性能较好的机器上运行

## 📄 许可证
MIT
