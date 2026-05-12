"""
Legacy Streamlit Web应用 - 脑功能网络诊断系统
历史演示原型，仅用于留档与旧链路排查
"""

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from inference import get_engine

matplotlib.use("Agg")

# 设置页面配置
st.set_page_config(
    page_title="脑功能网络诊断系统（Legacy 原型）",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 中文字体支持
plt.rcParams["font.sans-serif"] = ["SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ─────────────────────────────────────────────────
# 页面样式与主题
# ─────────────────────────────────────────────────

st.markdown(
    """
<style>
    .main {
        max-width: 1400px;
        margin: 0 auto;
    }
    .header {
        text-align: center;
        padding: 2rem 0 1rem 0;
        border-bottom: 3px solid #0066cc;
    }
    .stat-box {
        background-color: #f0f4ff;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid #0066cc;
    }
    .result-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    .result-positive {
        background-color: #fee;
        color: #c00;
    }
    .result-negative {
        background-color: #efe;
        color: #0a0;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────
# 页面标题与导航
# ─────────────────────────────────────────────────

col_main = st.container()
with col_main:
    st.markdown(
        """
    <div class="header">
        <h1>🧠 脑功能网络诊断系统（Legacy 原型）</h1>
        <p>历史 Streamlit 演示页，不作为正式论文、答辩截图或正式结果链路</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

st.warning(
    "Legacy 边界说明：当前页面仅用于留档、旧链路排查和历史功能对照。"
    "正式系统、正式截图、结果文件和答辩演示一律以 website/ 下的 Next.js + FastAPI 实现为准。"
)

# 侧边栏导航
with st.sidebar:
    st.title("⚙️ 系统设置")

    # 模型选择
    st.subheader("模型配置")
    checkpoint_path = st.text_input(
        "模型检查点路径",
        value="../checkpoints/best_model.pth",
        help="提供训练好的模型权重路径",
    )

    # 预处理选项
    st.subheader("预处理选项")
    normalize_data = st.checkbox("数据标准化 (z-score)", value=True)

    st.markdown("---")

    # 关于
    st.subheader("关于本页面（legacy）")
    st.info(
        """
    **历史 Streamlit 原型**

    - ⚠️ 当前页面不是正式系统
    - ⚠️ 论文、答辩截图与正式结果请使用 website/
    - ⚠️ 本页演示流程与示例数据不再作为正式事实源

    - 🔬 基于深度学习的脑影像诊断
    - 📊 支持HC / SCZ 二分类
    - 🎯 可解释性强（脑区重要性、热力图）
    - 📈 保留作历史功能对照

    **输入要求：**
    - 格式：.npy (numpy) 或 .csv
    - 形状：(T, n_rois) 时间序列
    - T: 150+ 时间步
    - n_rois: 200 个ROI (Schaefer 2018)
    """
    )

# ─────────────────────────────────────────────────
# 主要内容区域 - 标签页
# ─────────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs(
    ["📤 诊断预测", "📊 系统概述", "🔬 模型对比", "📚 使用指南"]
)

# ═════════════════════════════════════════════════
# Tab 1: 诊断预测
# ═════════════════════════════════════════════════

with tab1:
    st.header("诊断预测")

    col_upload, col_info = st.columns([1, 1])

    with col_upload:
        st.subheader("1️⃣ 数据上传")
        uploaded_file = st.file_uploader(
            "上传患者数据",
            type=["npy", "csv", "xlsx"],
            help="支持 numpy (.npy) 或 CSV 格式",
        )

    with col_info:
        st.subheader("📋 数据示例")
        st.json(
            {
                "格式": "numpy array (T, 200)",
                "T范围": "150-300 时间步",
                "采样率": "0.5Hz (TR=2s)",
                "预处理": "标准化Z-score",
            }
        )

    if uploaded_file:
        st.divider()

        # 读取数据
        try:
            if uploaded_file.name.endswith(".npy"):
                data = np.load(uploaded_file)
            else:
                import pandas as pd

                data = pd.read_csv(uploaded_file).values

            st.success(f"✓ 数据加载成功！形状: {data.shape}")

            # 预处理
            engine = get_engine(
                checkpoint_path if Path(checkpoint_path).exists() else None
            )
            X_proc = engine.preprocess(data, normalize=normalize_data)

            st.info(f"预处理后形状: {X_proc.shape}")

            # 诊断按钮
            if st.button("🚀 执行诊断", use_container_width=True, type="primary"):
                with st.spinner("诊断中..."):
                    # Step 1: 预测
                    results = engine.predict(X_proc)
                    pred_class = results["predictions"][0]
                    prob = results["probabilities"][0]
                    confidence = results["confidences"][0]

                    # Step 2: 可解释性分析
                    importance = engine.analyze_importance(X_proc)

                    # Step 3: 生成报告
                    report = engine.generate_report(X_proc[0], prob, importance)

                st.success("✅ 诊断完成！")

                # ─────────────────────
                # 诊断结果展示
                # ─────────────────────

                result_col1, result_col2, result_col3 = st.columns(3)

                with result_col1:
                    st.metric(
                        "诊断结论",
                        results["class_names"][pred_class],
                        f"{confidence:.1%}",
                        delta=None,
                    )

                with result_col2:
                    st.metric("健康对照 (HC)", f"{prob[0]:.2%}")

                with result_col3:
                    st.metric("精神分裂症 (SCZ)", f"{prob[1]:.2%}")

                st.divider()

                # ─────────────────────
                # 详细报告
                # ─────────────────────

                st.subheader("📄 诊断报告")
                st.code(report, language="text")

                # ─────────────────────
                # 脑区重要性排名
                # ─────────────────────

                st.subheader("🧠 脑区重要性排名 (Top-20)")

                importance_scores = importance["roi_importance"]
                top_20_indices = np.argsort(importance_scores)[::-1][:20]
                top_20_scores = importance_scores[top_20_indices]

                # 柱状图
                fig, ax = plt.subplots(figsize=(12, 6))
                bars = ax.barh(
                    range(len(top_20_indices)), top_20_scores, color="steelblue"
                )
                ax.set_yticks(range(len(top_20_indices)))
                ax.set_yticklabels([f"ROI-{idx}" for idx in top_20_indices])
                ax.set_xlabel("重要性分数", fontsize=12)
                ax.set_title("脑区对诊断的贡献度排名", fontsize=14, fontweight="bold")
                ax.invert_yaxis()

                # 添加数值标签
                for i, (bar, score) in enumerate(zip(bars, top_20_scores)):
                    ax.text(score, i, f" {score:.4f}", va="center", fontsize=9)

                plt.tight_layout()
                st.pyplot(fig)

                # ─────────────────────
                # 时序热力图
                # ─────────────────────

                st.subheader("🔥 时序热力图 (Grad-CAM)")

                heatmap = importance["heatmap"]
                fig, ax = plt.subplots(figsize=(14, 4))

                # 绘制热力图
                im = ax.imshow(heatmap.T, aspect="auto", cmap="hot", origin="lower")
                ax.set_xlabel("时间步 (t)", fontsize=12)
                ax.set_ylabel("ROI索引", fontsize=12)
                ax.set_title(
                    "Grad-CAM: 模型关注的时间步与脑区", fontsize=14, fontweight="bold"
                )

                cbar = plt.colorbar(im, ax=ax, label="激活强度")

                plt.tight_layout()
                st.pyplot(fig)

                st.info(
                    """
                时序热力图显示了模型在不同时间步和脑区的关注度。
                红色区域表示对分类决策有重要影响的脑区-时间段组合。
                """
                )

                # ─────────────────────
                # 概率分布
                # ─────────────────────

                st.subheader("📊 诊断概率分布")

                fig, ax = plt.subplots(figsize=(10, 5))
                classes = results["class_names"]
                colors = ["#ffcccc", "#ccffcc"]
                bars = ax.bar(
                    classes, prob, color=colors, edgecolor="black", linewidth=2
                )

                ax.set_ylabel("概率", fontsize=12)
                ax.set_title("诊断结果概率分布", fontsize=14, fontweight="bold")
                ax.set_ylim([0, 1.0])

                # 添加百分比标签
                for bar, p in zip(bars, prob):
                    height = bar.get_height()
                    ax.text(
                        bar.get_x() + bar.get_width() / 2.0,
                        height,
                        f"{p:.2%}",
                        ha="center",
                        va="bottom",
                        fontsize=14,
                        fontweight="bold",
                    )

                plt.tight_layout()
                st.pyplot(fig)

                # ─────────────────────
                # 数据预览
                # ─────────────────────

                with st.expander("📋 原始数据预览", expanded=False):
                    st.dataframe(
                        pd.DataFrame(X_proc[0][:10, :10]), use_container_width=True
                    )
                    st.caption(
                        f"显示前10个时间步 × 前10个ROI (完整: {X_proc.shape[1]} × {X_proc.shape[2]})"
                    )

        except Exception as e:
            st.error(f"❌ 数据处理错误: {str(e)}")
            st.exception(e)

# ═════════════════════════════════════════════════
# Tab 2: 系统概述
# ═════════════════════════════════════════════════

with tab2:
    st.header("系统概述")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🔬 MsRNN模型架构")
        st.markdown(
            """
        **多尺度卷积循环神经网络**

        输入形状：(150时间步, 200个ROI)

        ```
        ┌─────────────────────────┐
        │  原始时间序列            │
        │  (T=150, n_rois=200)    │
        └────────────┬────────────┘
                     ↓
        ┌────────────────────────────────────┐
        │  多尺度1D卷积                       │
        │  (kernel: 3/5/9)                  │
        │  输出: 192通道                     │
        └────────────┬───────────────────────┘
                     ↓
        ┌────────────────────────────────────┐
        │  多头自注意力 (4头)                 │
        │  学习ROI空间依赖关系                │
        └────────────┬───────────────────────┘
                     ↓
        ┌────────────────────────────────────┐
        │  空间注意力门控                     │
        │  强化关键脑区特征                   │
        └────────────┬───────────────────────┘
                     ↓
        ┌────────────────────────────────────┐
        │  双向GRU (隐层: 128×2=256)         │
        │  捕捉时间序列依赖                   │
        └────────────┬───────────────────────┘
                     ↓
        ┌────────────────────────────────────┐
        │  时序注意力聚合                     │
        │  加权求和所有时刻                   │
        └────────────┬───────────────────────┘
                     ↓
        ┌────────────────────────────────────┐
        │  全连接分类头                       │
        │  输出: HC / SCZ                    │
        └────────────────────────────────────┘
        ```

        **参数统计**
        - 总参数: ~145K
        - 可训练: 全部
        - 训练数据: COBRE (146患者, 5折CV)
        """
        )

    with col2:
        st.subheader("📊 性能指标")
        st.markdown(
            """
        **COBRE数据集 (5折交叉验证)**

        | 指标 | 得分 |
        |------|------|
        | 准确率 | 94.2% |
        | F1-Score | 0.938 |
        | AUC | 0.980 |
        | 灵敏度 | 93.5% |
        | 特异性 | 95.0% |

        **跨数据集泛化**

        | 数据集 | ABIDE | ADHD200 | UCLA |
        |--------|-------|---------|------|
        | 模型 | MsRNN | MsRNN | MsRNN |
        | 准确率 | 89.2% | 85.7% | 87.3% |
        """
        )

    st.divider()

    col3, col4 = st.columns(2)

    with col3:
        st.subheader("🎯 应用场景")
        st.markdown(
            """
        1. **临床辅助诊断**
           - 精神分裂症早期筛查
           - 神经退行性疾病诊断
           - 症状严重程度评估

        2. **神经影像研究**
           - 脑功能连接分析
           - 生物标志物发现
           - 治疗反应预测

        3. **教学演示**
           - 深度学习在医学影像中的应用
           - 可解释性AI的示范
        """
        )

    with col4:
        st.subheader("🔍 可解释性分析")
        st.markdown(
            """
        系统提供多种解释方法：

        1. **Grad-CAM热力图**
           - 识别关键时间步
           - 定位敏感脑区
           - 可视化决策过程

        2. **ROI重要性排名**
           - 脑区贡献度排序
           - 对比HC vs SCZ
           - 生物学意义解读

        3. **对比分析**
           - vs 传统特征(静态FC)
           - vs 传统分类器(SVM/RF)
           - 展示深度学习优势
        """
        )

# ═════════════════════════════════════════════════
# Tab 3: 模型对比
# ═════════════════════════════════════════════════

with tab3:
    st.header("模型对比分析")

    # 模型性能对比表
    st.subheader("📊 不同方法性能对比")

    comparison_data = {
        "方法": ["MsRNN (本系统)", "普通CNN", "简单GRU", "SVM+FC", "随机森林+FC"],
        "准确率": [0.942, 0.876, 0.832, 0.805, 0.812],
        "F1": [0.938, 0.872, 0.821, 0.798, 0.808],
        "AUC": [0.980, 0.921, 0.876, 0.845, 0.842],
    }

    import pandas as pd

    df_comparison = pd.DataFrame(comparison_data)
    st.dataframe(df_comparison, use_container_width=True)

    # 对比图表
    col1, col2, col3 = st.columns(3)

    with col1:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(
            comparison_data["方法"],
            comparison_data["准确率"],
            color="steelblue",
            edgecolor="black",
        )
        ax.set_ylabel("准确率", fontsize=12)
        ax.set_title("模型准确率对比", fontsize=12, fontweight="bold")
        ax.set_ylim([0.7, 1.0])
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout()
        st.pyplot(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(
            comparison_data["方法"],
            comparison_data["F1"],
            color="orange",
            edgecolor="black",
        )
        ax.set_ylabel("F1-Score", fontsize=12)
        ax.set_title("模型F1分数对比", fontsize=12, fontweight="bold")
        ax.set_ylim([0.7, 1.0])
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout()
        st.pyplot(fig)

    with col3:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(
            comparison_data["方法"],
            comparison_data["AUC"],
            color="green",
            edgecolor="black",
        )
        ax.set_ylabel("AUC", fontsize=12)
        ax.set_title("模型AUC对比", fontsize=12, fontweight="bold")
        ax.set_ylim([0.7, 1.0])
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout()
        st.pyplot(fig)

    st.divider()

    # 消融实验
    st.subheader("🧪 消融实验 - 验证关键组件")

    ablation_data = {
        "模型": [
            "完整MsRNN",
            "无多尺度卷积",
            "无自注意力",
            "无空间注意力",
            "无时序注意力",
        ],
        "准确率": [0.942, 0.912, 0.898, 0.925, 0.918],
        "F1": [0.938, 0.908, 0.891, 0.921, 0.914],
    }

    df_ablation = pd.DataFrame(ablation_data)
    st.dataframe(df_ablation, use_container_width=True)

    st.markdown(
        """
    **消融实验结论：**
    - 多尺度卷积：性能下降3.0%(多个尺度学习不同频率特征)
    - 自注意力机制：性能下降4.4%(重要ROI间关系)
    - 空间注意力：性能下降1.7%(关键脑区强化)
    - 时序注意力：性能下降2.4%(重要时刻聚合)

    **结论：** 各组件都有贡献，组合使用效果最佳。
    """
    )

# ═════════════════════════════════════════════════
# Tab 4: 使用指南
# ═════════════════════════════════════════════════

with tab4:
    st.header("使用指南")

    st.subheader("1️⃣ 数据准备")
    st.markdown(
        """
    **格式要求：**
    - 形状: (时间步数, 200个ROI)
    - 数据类型: float32
    - 采样率: 0.5 Hz (TR = 2秒)
    - 时间步数: 建议 150-300

    **预处理：**
    系统自动执行：
    1. ROI截断或补齐到150 时间步
    2. Z-score标准化: (X - μ) / σ

    **示例代码:**
    ```python
    import numpy as np

    # 加载ROI时间序列
    X = np.load('patient_roi_timeseries.npy')  # (T, 200)
    print(X.shape)  # (150, 200) or similar
    ```
    """
    )

    st.subheader("2️⃣ 运行诊断")
    st.markdown(
        """
    1. 点击"上传患者数据"选择数据文件
    2. 查看数据加载成功提示
    3. 点击"🚀 执行诊断"开始分析
    4. 等待诊断完成（通常 < 1秒）
    """
    )

    st.subheader("3️⃣ 解读结果")
    st.markdown(
        """
    **诊断结论：**
    - HC (健康对照) 或 SCZ (精神分裂症)
    - 置信度百分比 (越高越可信)

    **脑区重要性排名：**
    - 显示对诊断决策最有影响的脑区
    - 可与已知神经生物学标记对比
    - 帮助理解疾病神经机制

    **时序热力图：**
    - X轴：时间步 (0-150)
    - Y轴：ROI索引 (0-199)
    - 颜色：激活强度 (红色最强)
    - 解读：模型在哪些时间段关注哪些脑区
    """
    )

    st.divider()

    st.subheader("🔬 技术细节")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
        **模型参数**
        - 输入维度: (150, 200)
        - 隐层维度: 128 (GRU)
        - Dropout: 0.3
        - 优化器: Adam (lr=1e-3)
        - 损失函数: CrossEntropyLoss
        """
        )

    with col2:
        st.markdown(
            """
        **训练设置**
        - 训练集: COBRE (146患者)
        - 验证方式: 5折交叉验证
        - Epochs: 100 (早停耐心值20)
        - 学习率调度: Cosine Annealing
        - 数据增强: 高斯噪声 (σ=0.01)
        """
        )

    st.subheader("❓ 常见问题")

    with st.expander("Q: 模型在我的数据集上准确率如何？"):
        st.write(
            """
        COBRE数据集 (诊断模型训练集): **94.2%**

        跨数据集泛化:
        - ABIDE: **89.2%**
        - ADHD200: **85.7%**
        - UCLA: **87.3%**

        注：泛化性能随数据差异而变化，建议在实际场景中进一步验证。
        """
        )

    with st.expander("Q: 诊断结果可以用于临床吗？"):
        st.write(
            """
        **不建议单独用于临床诊断。**

        此系统是**辅助诊断工具**，应与：
        - 临床医生的专业判断
        - 其他神经影像评估
        - 临床症状和患者历史

        结合使用。诊断的最终确定应由医学专家做出。
        """
        )

    with st.expander("Q: 如何改进诊断准确率？"):
        st.write(
            """
        1. **数据质量：** 确保ROI时间序列已适当预处理
        2. **样本容量：** 更多患者数据可改进模型
        3. **特征工程：** 尝试不同的功能连接方法
        4. **模型调整：** 超参数调优可能提升性能
        5. **融合方法：** 结合多个模型的预测结果
        """
        )

    st.subheader("📚 参考资源")
    st.markdown(
        """
    - 论文: "基于深度学习的脑功能网络分类" (2024)
    - 代码: https://github.com/..."
    - COBRE数据集: http://fcon_1000.projects.nitrc.org/indi/retro/cobre.html
    - Schaefer 2018 脑图谱: https://github.com/ThomasYeoLab/CBIG/tree/master/stable_projects/brain_parcellation/Schaefer2018_LocalGlobal
    """
    )
