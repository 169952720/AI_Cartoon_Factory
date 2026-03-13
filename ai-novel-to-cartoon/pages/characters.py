import streamlit as st


def render_characters(ai_system):
    """渲染角色数据库"""
    if st.session_state.get('show_creator', False):
        render_character_creator(ai_system)
        return
    
    # 搜索和筛选
    col1, col2, col3 = st.columns([3, 2, 1])
    
    with col1:
        search_query = st.text_input(
            "🔍 搜索角色",
            placeholder="输入角色名、特征、标签...",
            key="character_search"
        )
    
    with col2:
        filter_type = st.selectbox(
            "筛选类型",
            ["全部", "英雄", "反派", "配角", "导师", "模板"],
            key="character_filter"
        )
    
    with col3:
        st.write("")
        st.write("")
        if st.button("🆕 新建角色", type="primary", width='stretch'):
            st.session_state.show_creator = True
            st.rerun()
    
    st.divider()
    
    # 热门角色
    st.markdown('<h3 class="sub-title">🔥 热门角色</h3>', unsafe_allow_html=True)
    
    # 热门角色数据
    popular_characters = [
        {
            "id": "popular_1",
            "name": "林婉儿",
            "title": "魔法学徒",
            "type": "hero",
            "age": 18,
            "gender": "女",
            "traits": ["勇敢", "智慧", "善良"],
            "description": "来自魔法学院的年轻学徒，拥有强大的魔法天赋。",
            "popularity": 95,
            "created_at": "2024-01-15"
        },
        {
            "id": "popular_2",
            "name": "黑暗领主",
            "title": "深渊之主",
            "type": "villain",
            "age": 350,
            "gender": "男",
            "traits": ["强大", "狡猾", "野心"],
            "description": "统治黑暗深渊的邪恶领主，企图征服整个世界。",
            "popularity": 88,
            "created_at": "2024-01-10"
        },
        {
            "id": "popular_3",
            "name": "老法师",
            "title": "智慧导师",
            "type": "mentor",
            "age": 85,
            "gender": "男",
            "traits": ["智慧", "耐心", "神秘"],
            "description": "魔法学院的首席法师，拥有渊博的魔法知识。",
            "popularity": 82,
            "created_at": "2024-01-05"
        },
        {
            "id": "popular_4",
            "name": "小精灵",
            "title": "森林守护者",
            "type": "ally",
            "age": 120,
            "gender": "女",
            "traits": ["活泼", "忠诚", "自然"],
            "description": "森林的守护精灵，能够与自然万物沟通。",
            "popularity": 79,
            "created_at": "2024-01-01"
        },
        {
            "id": "popular_5",
            "name": "骑士团长",
            "title": "正义守护者",
            "type": "hero",
            "age": 35,
            "gender": "男",
            "traits": ["勇敢", "忠诚", "正义"],
            "description": "王国的骑士团长，发誓保护王国和人民。",
            "popularity": 75,
            "created_at": "2024-01-12"
        },
        {
            "id": "popular_6",
            "name": "商人",
            "title": "财富使者",
            "type": "ally",
            "age": 45,
            "gender": "男",
            "traits": ["精明", "幽默", "慷慨"],
            "description": "游走于各个王国的商人，见多识广。",
            "popularity": 68,
            "created_at": "2024-01-08"
        }
    ]
    
    # 显示热门角色
    cols = st.columns(3)
    
    for idx, char in enumerate(popular_characters[:6]):
        with cols[idx % 3]:
            with st.container():
                st.markdown(f"""
                <div class="character-card" style="border-left: 4px solid #FFD43B;">
                    <div class="character-name">{char['name']} <span style="color: #FFD43B; font-size: 0.9rem;">🔥</span></div>
                    <div class="character-title">{char['title']}</div>
                    <div style="margin: 10px 0;">
                        <strong>年龄:</strong> {char['age']}岁<br>
                        <strong>性别:</strong> {char['gender']}<br>
                        <strong>热度:</strong> {char['popularity']}%
                    </div>
                    <div style="margin: 10px 0;">
                        {''.join([f'<span class="tag tag-primary">{t}</span>' for t in char["traits"][:3]])}
                    </div>
                    <div style="margin-top: 10px; font-size: 0.9rem; color: #666;">
                        {char['description'][:80]}...
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("使用此角色", key=f"use_{char['id']}", width='stretch'):
                    st.session_state.selected_character = char['id']
                    st.session_state.current_page = "generator"
                    st.rerun()
    
    st.divider()
    
    # 角色网格
    st.markdown('<h3 class="sub-title">👤 角色列表</h3>', unsafe_allow_html=True)
    
    # 模拟角色数据
    characters = [
        {
            "id": 1,
            "name": "林婉儿",
            "title": "魔法学徒",
            "type": "hero",
            "age": 18,
            "gender": "女",
            "traits": ["勇敢", "智慧", "善良"],
            "description": "来自魔法学院的年轻学徒，拥有强大的魔法天赋。",
            "created_at": "2024-01-15"
        },
        {
            "id": 2,
            "name": "黑暗领主",
            "title": "深渊之主",
            "type": "villain",
            "age": 350,
            "gender": "男",
            "traits": ["强大", "狡猾", "野心"],
            "description": "统治黑暗深渊的邪恶领主，企图征服整个世界。",
            "created_at": "2024-01-10"
        },
        {
            "id": 3,
            "name": "老法师",
            "title": "智慧导师",
            "type": "mentor",
            "age": 85,
            "gender": "男",
            "traits": ["智慧", "耐心", "神秘"],
            "description": "魔法学院的首席法师，拥有渊博的魔法知识。",
            "created_at": "2024-01-05"
        },
        {
            "id": 4,
            "name": "小精灵",
            "title": "森林守护者",
            "type": "ally",
            "age": 120,
            "gender": "女",
            "traits": ["活泼", "忠诚", "自然"],
            "description": "森林的守护精灵，能够与自然万物沟通。",
            "created_at": "2024-01-01"
        }
    ]
    
    # 应用筛选
    if filter_type != "全部":
        type_map = {"英雄": "hero", "反派": "villain", "配角": "ally", "导师": "mentor", "模板": "template"}
        characters = [c for c in characters if c["type"] == type_map.get(filter_type, "")]
    
    # 应用搜索
    if search_query:
        search_lower = search_query.lower()
        characters = [c for c in characters if 
                     search_lower in c["name"].lower() or 
                     search_lower in c["title"].lower() or 
                     any(search_lower in trait.lower() for trait in c["traits"])]
    
    # 显示角色
    if characters:
        # 网格布局
        cols = st.columns(3)
        
        for idx, char in enumerate(characters):
            with cols[idx % 3]:
                with st.container():
                    st.markdown(f"""
                    <div class="character-card" onclick="this.style.borderColor='#4B8BBE';">
                        <div class="character-name">{char['name']}</div>
                        <div class="character-title">{char['title']}</div>
                        <div style="margin: 10px 0;">
                            <strong>年龄:</strong> {char['age']}岁<br>
                            <strong>性别:</strong> {char['gender']}<br>
                            <strong>类型:</strong> {filter_type if filter_type != '全部' else '角色'}
                        </div>
                        <div style="margin: 10px 0;">
                            {''.join([f'<span class="tag tag-primary">{t}</span>' for t in char["traits"][:3]])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("查看", key=f"view_{char['id']}", width='stretch'):
                            st.session_state.selected_character = char['id']
                            st.rerun()
                    
                    with col2:
                        if st.button("编辑", key=f"edit_{char['id']}", width='stretch'):
                            st.session_state.selected_character = char['id']
                            st.session_state.show_creator = True
                            st.rerun()
    else:
        st.info("没有找到匹配的角色")
        if st.button("创建第一个角色"):
            st.session_state.show_creator = True
            st.rerun()


def render_character_creator(ai_system):
    """渲染角色创建器"""
    st.markdown('<h2 class="sub-title">� 创建角色</h2>', unsafe_allow_html=True)
    
    with st.form("character_creator_form"):
        # 基本信息
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("角色名称*", value="", placeholder="请输入角色名称")
            title = st.text_input("称号/头衔", value="", placeholder="如：魔法学徒、勇者等")
            archetype = st.selectbox(
                "角色原型*",
                ["英雄 (主角)", "反派 (敌人)", "导师 (老师)", "盟友 (伙伴)",
                 "变形者 (神秘)", "捣蛋鬼 (喜剧)", "信使 (推动剧情)", "守卫 (障碍)"],
                index=0
            )
        
        with col2:
            age = st.slider("年龄", 1, 100, 18, help="角色的年龄")
            gender = st.selectbox("性别", ["男", "女", "其他", "未知"])
            tags = st.text_input("标签", value="", placeholder="用逗号分隔，如：魔法,主角,勇敢")
        
        st.divider()
        
        # 角色特征
        st.markdown("### 🎭 角色特征")
        
        traits = ["勇敢", "智慧", "善良", "狡猾", "忠诚", "野心", "开朗", "严肃", "神秘", "叛逆",
                 "幽默", "冷静", "热情", "谨慎", "冲动", "无私", "自私", "乐观", "悲观"]
        
        selected_traits = st.multiselect(
            "选择特征 (可多选)",
            traits,
            default=["勇敢", "智慧"],
            help="选择角色的性格特征"
        )
        
        # 外貌设定
        st.markdown("### 👀 外貌设定")
        
        col1, col2 = st.columns(2)
        
        with col1:
            height = st.slider("身高 (cm)", 100, 250, 165)
            weight = st.slider("体重 (kg)", 20, 200, 50)
            hair_color = st.selectbox("发色", ["黑色", "棕色", "金色", "红色", "银色", "蓝色", "绿色", "紫色"])
        
        with col2:
            eye_color = st.selectbox("瞳色", ["黑色", "棕色", "蓝色", "绿色", "灰色", "琥珀色", "紫色", "红色"])
            skin_tone = st.selectbox("肤色", ["苍白", "白皙", "自然", "小麦色", "古铜色", "深色"])
            build = st.selectbox("体型", ["瘦弱", "苗条", "标准", "健壮", "肥胖"])
        
        distinctive_features = st.text_area("显著特征", placeholder="如：脸上的伤疤、特殊的纹身、独特的发型等")
        
        st.divider()
        
        # 背景故事
        st.markdown("### 📖 背景故事")
        
        birthplace = st.text_input("出生地", placeholder="如：神秘森林、魔法学院、王都等")
        upbringing = st.selectbox("成长环境", ["贵族", "平民", "孤儿", "流浪者", "学者", "战士", "魔法世家", "商人"])
        occupation = st.text_input("职业", placeholder="如：魔法学徒、战士、商人、学者等")
        backstory = st.text_area("背景故事", placeholder="简要描述角色的背景和经历...", height=100)
        
        st.divider()
        
        # 能力设定
        st.markdown("### 💪 能力设定")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**身体素质**")
            strength = st.slider("力量", 0, 100, 60)
            agility = st.slider("敏捷", 0, 100, 70)
            endurance = st.slider("耐力", 0, 100, 50)
        
        with col2:
            st.markdown("**心智能力**")
            intelligence = st.slider("智力", 0, 100, 85)
            wisdom = st.slider("智慧", 0, 100, 75)
            perception = st.slider("感知", 0, 100, 80)
        
        with col3:
            st.markdown("**社交能力**")
            charisma = st.slider("魅力", 0, 100, 70)
            leadership = st.slider("领导力", 0, 100, 60)
            persuasion = st.slider("说服力", 0, 100, 65)
        
        special_abilities = st.text_area("特殊能力", placeholder="每个能力用逗号分隔\n如：火焰魔法,治疗术,隐身能力")
        weaknesses = st.text_area("弱点", placeholder="每个弱点用逗号分隔\n如：怕水,恐高,信任问题")
        
        st.divider()
        
        # 图片上传
        st.markdown("### 🖼️ 角色图片")
        
        uploaded_file = st.file_uploader(
            "上传角色图片 (可选)",
            type=['png', 'jpg', 'jpeg', 'gif'],
            help="支持 PNG, JPG, JPEG, GIF 格式"
        )
        
        if uploaded_file is not None:
            from PIL import Image
            image = Image.open(uploaded_file)
            col1, col2 = st.columns(2)
            with col1:
                st.image(image, caption="图片预览", width='stretch')
            with col2:
                st.info(f"""
                **文件信息:**
                - 文件名: {uploaded_file.name}
                - 文件大小: {uploaded_file.size / 1024:.1f} KB
                - 图片尺寸: {image.size[0]} x {image.size[1]}
                """)
        
        st.divider()
        
        # 提交按钮
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            submitted = st.form_submit_button(
                "🚀 创建角色",
                type="primary",
                width='stretch'
            )
        
        if submitted:
            if not name:
                st.error("请填写角色名称！")
            elif not archetype:
                st.error("请选择角色原型！")
            else:
                with st.spinner("正在创建角色..."):
                    import time
                    # 模拟创建过程
                    progress_bar = st.progress(0)
                    
                    for i in range(100):
                        time.sleep(0.02)
                        progress_bar.progress(i + 1)
                    
                    # 构建角色数据
                    character_data = {
                        "name": name,
                        "title": title,
                        "archetype": archetype,
                        "age": age,
                        "gender": gender,
                        "traits": selected_traits,
                        "tags": [tag.strip() for tag in tags.split(',') if tag.strip()],
                        "appearance": {
                            "height": height,
                            "weight": weight,
                            "hair_color": hair_color,
                            "eye_color": eye_color,
                            "skin_tone": skin_tone,
                            "build": build,
                            "distinctive_features": [f.strip() for f in distinctive_features.split('\n') if f.strip()]
                        },
                        "background": {
                            "birthplace": birthplace,
                            "upbringing": upbringing,
                            "occupation": occupation,
                            "backstory": backstory
                        },
                        "abilities": {
                            "physical": {"strength": strength, "agility": agility, "endurance": endurance},
                            "mental": {"intelligence": intelligence, "wisdom": wisdom, "perception": perception},
                            "social": {"charisma": charisma, "leadership": leadership, "persuasion": persuasion},
                            "special_abilities": [a.strip() for a in special_abilities.split(',') if a.strip()],
                            "weaknesses": [w.strip() for w in weaknesses.split(',') if w.strip()]
                        },
                        "description": f"{name}是一名{title}，{backstory if backstory else '暂无详细描述。'}"
                    }
                    
                    # 保存角色
                    success, message = ai_system.data_manager.save_character(character_data)
                    
                    if success:
                        st.success(f"✅ 角色 '{name}' 创建成功！")
                        
                        # 显示创建的角色信息
                        with st.expander("查看角色详情", expanded=True):
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.markdown(f"""
                                ### 👤 {name}
                                **{title}**
                                
                                #### 🎭 基本信息
                                - **原型**: {archetype}
                                - **年龄**: {age}岁
                                - **性别**: {gender}
                                - **标签**: {', '.join(character_data['tags']) if character_data['tags'] else '无'}
                                
                                #### 👀 外貌特征
                                - **身高**: {height}cm
                                - **体重**: {weight}kg
                                - **发色**: {hair_color}
                                - **瞳色**: {eye_color}
                                - **肤色**: {skin_tone}
                                - **体型**: {build}
                                """)
                            
                            with col2:
                                st.markdown(f"""
                                #### 📖 背景故事
                                - **出生地**: {birthplace}
                                - **成长环境**: {upbringing}
                                - **职业**: {occupation}
                                
                                #### 💪 能力评分
                                - **力量**: {strength}/100
                                - **敏捷**: {agility}/100
                                - **耐力**: {endurance}/100
                                - **智力**: {intelligence}/100
                                - **智慧**: {wisdom}/100
                                - **感知**: {perception}/100
                                - **魅力**: {charisma}/100
                                - **领导力**: {leadership}/100
                                - **说服力**: {persuasion}/100
                                
                                #### 🎯 特征标签
                                {', '.join(selected_traits)}
                                """)
                        
                        # 后续操作
                        st.divider()
                        st.markdown("### 📋 下一步操作")
                        
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            if st.button("继续创建", width='stretch'):
                                st.session_state.show_creator = True
                                st.rerun()
                        
                        with col2:
                            if st.button("查看角色", width='stretch'):
                                st.session_state.show_creator = False
                                st.rerun()
                        
                        with col3:
                            if st.button("生成漫剧", width='stretch'):
                                st.session_state.current_page = "generator"
                                st.rerun()
                        
                        with col4:
                            if st.button("返回列表", width='stretch'):
                                st.session_state.show_creator = False
                                st.rerun()
                    else:
                        st.error(f"创建失败: {message}")
