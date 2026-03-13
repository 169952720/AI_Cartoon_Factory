import streamlit as st
import time


def render_script_generator(ai_system):
    """渲染剧本生成向导"""
    st.markdown('<h2 class="sub-title">📝 剧本生成向导</h2>', unsafe_allow_html=True)
    
    # 步骤选择器
    step = st.session_state.get('script_step', 1)
    
    # 步骤导航
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if step >= 1:
            st.success("✅ 选择短剧类型")
        else:
            st.caption("⚪ 选择短剧类型")
    with col2:
        if step >= 2:
            st.success("✅ 设置剧情六要素")
        else:
            st.caption("⚪ 设置剧情六要素")
    with col3:
        if step >= 3:
            st.success("✅ AI指令生成")
        else:
            st.caption("⚪ AI指令生成")
    with col4:
        if step >= 4:
            st.success("✅ 剧本预览与优化")
        else:
            st.caption("⚪ 剧本预览与优化")
    
    st.divider()
    
    # 步骤1: 选择短剧类型
    if step == 1:
        st.markdown("### 📋 第一步：选择短剧类型")
        
        # 短剧类型选择 - 抖音热门类型
        genres = [
            {"name": "校园奇幻", "icon": "🏫", "popularity": "🔥热门"},
            {"name": "古装穿越", "icon": "👑", "popularity": "🔥热门"},
            {"name": "科幻悬疑", "icon": "🚀", "popularity": "⭐推荐"},
            {"name": "都市情感", "icon": "❤️", "popularity": "🔥热门"},
            {"name": "悬疑推理", "icon": "🔍", "popularity": "⭐推荐"},
            {"name": "喜剧搞笑", "icon": "😂", "popularity": "🔥热门"}
        ]
        
        cols = st.columns(3)
        selected_genre = None
        
        for i, genre in enumerate(genres):
            with cols[i % 3]:
                button_label = f"{genre['icon']} {genre['name']}"
                if genre.get('popularity'):
                    button_label += f" {genre['popularity']}"
                if st.button(button_label, width='stretch'):
                    selected_genre = genre['name']
        
        # 风格选择
        st.markdown("### 🎨 风格选择")
        style = st.radio("选择风格", ["动画风格", "实景效果"], horizontal=True)
        
        # 平台偏好设置
        st.markdown("### 📊 平台偏好")
        platform = st.selectbox("目标平台", ["抖音", "快手", "B站", "小红书"])
        
        # 目标受众
        st.markdown("### 👥 目标受众")
        age_group = st.selectbox("年龄段", ["18-25岁", "26-35岁", "36-45岁", "全年龄段"])
        
        # 下一步按钮
        if selected_genre:
            if st.button("下一步", type="primary", width='stretch'):
                st.session_state['script_genre'] = selected_genre
                st.session_state['script_style'] = style
                st.session_state['script_platform'] = platform
                st.session_state['script_age_group'] = age_group
                st.session_state['script_step'] = 2
                st.rerun()
    
    # 步骤2: 设置剧情六要素
    elif step == 2:
        st.markdown("### 📖 第二步：设置剧情六要素")
        
        with st.form("drama_elements_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                time_setting = st.text_input("时间", placeholder="如：现代/古代/未来")
                location = st.text_input("地点", placeholder="如：校园/皇宫/太空站")
                character = st.text_area("人物", placeholder="主角设定，如：25岁历史系研究生，穿越成将军府庶女", height=100)
            
            with col2:
                cause = st.text_area("起因", placeholder="故事的开始，如：意外获得特殊能力", height=80)
                process = st.text_area("经过", placeholder="故事的发展，如：利用能力解决问题", height=80)
                result = st.text_area("结果", placeholder="故事的结局，如：发现更大的秘密", height=80)
            
            # 额外设置
            st.markdown("### ⚙️ 额外设置")
            col1, col2 = st.columns(2)
            with col1:
                age = st.number_input("主角年龄", min_value=5, max_value=100, value=18)
            with col2:
                gender = st.selectbox("主角性别", ["男", "女", "其他"])
            
            # 下一步按钮
            submitted = st.form_submit_button("下一步", type="primary")
            if submitted:
                st.session_state['drama_elements'] = {
                    'time': time_setting,
                    'location': location,
                    'character': character,
                    'cause': cause,
                    'process': process,
                    'result': result,
                    'age': age,
                    'gender': gender
                }
                st.session_state['script_step'] = 3
                st.rerun()
    
    # 步骤3: AI指令模板
    elif step == 3:
        st.markdown("### 🤖 第三步：AI指令生成")
        
        # 生成AI提示词
        genre = st.session_state.get('script_genre', '校园奇幻')
        elements = st.session_state.get('drama_elements', {})
        platform = st.session_state.get('script_platform', '抖音')
        age_group = st.session_state.get('script_age_group', '18-25岁')
        
        # 检查是否有抖音视频分析结果
        douyin_analysis = st.session_state.get('douyin_analysis', None)
        
        # 根据平台和受众生成针对性提示词
        platform_preferences = {
            '抖音': '短视频快节奏，开头3秒吸引注意力，强悬念钩子，适合手机竖屏观看',
            '快手': '接地气，贴近生活，有情感共鸣，互动性强',
            'B站': '剧情丰富，细节精致，适合横屏观看，有深度',
            '小红书': '视觉精美，情感细腻，适合女性受众，有生活感'
        }
        
        age_preferences = {
            '18-25岁': 'AI与人类情感互动，青春活力，潮流元素，科技感',
            '26-35岁': '职场生活，情感共鸣，现实题材，成长故事',
            '36-45岁': '家庭生活，社会现实，情感深度，人生感悟',
            '全年龄段': '普适性强，合家欢，积极向上，价值观正确'
        }
        
        # 基础提示词
        base_prompt = f"请帮我写一个适合{platform}平台的[{genre}]短剧本，目标受众是{age_group}。主角是一个[{elements.get('age', 18)}]岁左右的[{elements.get('gender', '女')}]人，[{elements.get('cause', '意外发现特殊能力')}]。故事发生在[{elements.get('location', '现代校园')}]，她[{elements.get('process', '利用这个能力解决问题')}]。剧本要{platform_preferences.get(platform, '')}，{age_preferences.get(age_group, '')}，充满创意和反转，结尾要留下悬念，故事时长[1-3分钟]，适合短视频平台播放"
        
        # 如果有抖音分析结果，增强提示词
        if douyin_analysis:
            st.markdown("### 🎯 应用抖音视频模式")
            st.success("已应用抖音视频的成功要素到剧本生成")
            
            # 提取抖音视频的成功要素
            success_factors = douyin_analysis.get('成功要素', [])
            content_structure = douyin_analysis.get('内容结构', [])
            
            # 增强提示词
            prompt = f"{base_prompt}。请参考以下成功要素：{', '.join(success_factors)}。内容结构建议：开场要有强钩子，中间分步骤详细讲解，结尾要有总结和号召。请按照抖音爆款视频的节奏和结构来创作剧本。"
        else:
            prompt = base_prompt
        
        # 显示提示词模板
        st.markdown("### 📝 智能提示词模板")
        st.code(prompt, language="markdown")
        
        # AI模型选择
        st.markdown("### 🤖 AI模型选择")
        ai_model = st.selectbox("选择AI模型", ["GPT-4.5", "豆包", "Kimi", "Claude"])
        
        # 生成按钮
        if st.button("🚀 生成剧本", type="primary", width='stretch'):
            # 模拟生成过程
            with st.spinner("正在生成剧本..."):
                time.sleep(2)
                # 模拟剧本内容
                script_content = """# 《猫语者：校园奇谭》

## 第一场：图书馆奇遇
**时间：** 傍晚 18:30
**地点：** 学校图书馆古籍区
**人物：** 林小雨（18岁，普通高中生）、神秘黑猫

**林小雨：**（低声自语）这本书怎么全是奇怪的符号...
**黑猫：**（突然出现）那是古代猫族的文字，人类。
**林小雨：**（震惊）谁在说话？！
**黑猫：**（优雅地舔了舔爪子）是我，你的新朋友。

## 第二场：秘密揭露
**时间：** 次日早晨
**地点：** 学校操场
**人物：** 林小雨、黑猫、同学小明

**林小雨：**（偷偷和黑猫说话）你真的是猫族使者？
**黑猫：**（点头）是的，我来寻找能够理解我们的人类。
**小明：**（疑惑）小雨，你在和谁说话？
**林小雨：**（尴尬）没...没什么。"""
                st.session_state['script_content'] = script_content
                st.session_state['script_title'] = "《猫语者：校园奇谭》"
                st.session_state['script_step'] = 4
                st.rerun()
    
    # 步骤4: 剧本预览与编辑
    elif step == 4:
        st.markdown("### 📄 第四步：剧本预览与优化")
        
        # 剧本元数据
        st.markdown("### 📋 剧本信息")
        script_title = st.text_input("剧名", value=st.session_state.get('script_title', '新剧本'))
        col1, col2 = st.columns(2)
        with col1:
            episodes = st.number_input("集数", min_value=1, max_value=20, value=1)
        with col2:
            duration = st.number_input("单集时长（分钟）", min_value=1, max_value=5, value=1.5, step=0.5)
        
        # 剧本内容编辑
        st.markdown("### 📝 剧本内容")
        script_content = st.text_area("剧本内容", value=st.session_state.get('script_content', ''), height=400)
        
        # 优化建议
        st.markdown("### 💡 优化建议")
        platform = st.session_state.get('script_platform', '抖音')
        
        if platform == '抖音':
            st.markdown("""
            - ✅ **3秒法则**：开头3秒必须吸引观众注意力
            - ✅ **强悬念钩子**：每集结尾添加悬念，引导用户看下一集
            - ✅ **快节奏剪辑**：对话和场景转换要快，适配短视频节奏
            - ✅ **竖屏优化**：考虑手机竖屏观看体验，调整构图
            - ✅ **情感共鸣**：加入能引发用户共鸣的元素
            - ✅ **互动设计**：预留用户评论和互动的空间
            - 🔧 点击"AI优化"按钮自动改进剧本结构
            """)
        elif platform == '快手':
            st.markdown("""
            - ✅ **接地气**：内容贴近生活，有真实感
            - ✅ **情感共鸣**：讲述普通人的故事，引发共鸣
            - ✅ **互动性强**：设计用户参与的环节
            - ✅ **节奏感强**：音乐和画面配合紧凑
            - 🔧 点击"AI优化"按钮自动改进剧本结构
            """)
        elif platform == 'B站':
            st.markdown("""
            - ✅ **剧情丰富**：内容要有深度和层次感
            - ✅ **细节精致**：注重画面和音效的细节
            - ✅ **适合横屏**：优化横屏观看体验
            - ✅ **价值观正确**：传递积极向上的价值观
            - 🔧 点击"AI优化"按钮自动改进剧本结构
            """)
        else: # 小红书
            st.markdown("""
            - ✅ **视觉精美**：画面要有美感，适合截图分享
            - ✅ **情感细腻**：注重情感表达和细节描写
            - ✅ **女性友好**：内容适合女性受众
            - ✅ **生活感强**：贴近日常生活，有实用价值
            - 🔧 点击"AI优化"按钮自动改进剧本结构
            """)
        
        # 操作按钮
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("✨ AI优化剧本", width='stretch'):
                st.success("剧本优化完成！")
        with col2:
            if st.button("📋 复制剧本", width='stretch'):
                st.success("剧本已复制到剪贴板！")
        with col3:
            if st.button("💾 保存剧本", width='stretch'):
                st.success("剧本保存成功！")
        
        # 完成按钮
        if st.button("🎬 开始漫剧生成", type="primary", width='stretch'):
            st.session_state.current_page = "generator"
            st.rerun()
