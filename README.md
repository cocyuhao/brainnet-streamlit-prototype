# BrainNet Streamlit Prototype

Legacy Streamlit prototype for the brain functional network diagnosis system.

## Interview Highlights

- Streamlit rapid prototype
- Data upload, inference, visualization, and report display
- Includes deployment notes, diagnostics scripts, and project summary

## Local Run

```powershell
pip install -r requirements.txt
streamlit run app.py
```

## Verification

```powershell
python -m py_compile app.py inference.py diagnose.py
```

---

## Original Project Notes

# 脑功能网络诊断Web应用 🧠

## Legacy 边界说明

- web_app 是历史 Streamlit 原型，仅用于留档、旧链路排查和功能对照。
- 正式系统是 website/ 下的 Next.js + FastAPI 实现；论文、答辩截图、正式结果和演示链路一律以 website/ 为准。
- 本目录中的性能数字、演示流程、部署说明和 demo_data 不再作为正式事实源。
- 如需正式启动链路，请使用 website/start.bat，或分别启动 website/backend 与 website/frontend。

一个基于 Streamlit 的历史演示原型，保留在仓库中用于旧系统对照与回溯，不再作为正式展示入口。

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行应用

```bash
streamlit run app.py
```

访问：http://localhost:8501

## 📊 功能特性

### 诊断预测
- 📤 上传fMRI时间序列数据
- 🚀 一键执行MsRNN诊断
- 📊 获得诊断结论 + 置信度

### 结果展示
- 🧠 **脑区重要性排名** - Top-20关键脑区
- 🔥 **Grad-CAM热力图** - 时序激活可视化
- 📈 **概率分布图** - HC vs SCZ分类概率
- 📋 **详细报告** - 完整诊断文本报告

### 系统信息
- 📊 **系统概述** - MsRNN架构与性能指标
- 🔬 **模型对比** - vs CNN/GRU/SVM/随机森林
- 🧪 **消融实验** - 验证关键组件有效性

### 使用指南
- 📚 数据准备标准
- 🔍 结果解读方法
- ❓ 常见问题解答

## 📋 系统要求

**硬件：**
- CPU: 4+ 核心
- RAM: 8GB+
- 显存: GPU可选 (CPU推理支持)

**软件：**
- Python 3.8+
- PyTorch (CPU/GPU)

## 🎯 使用流程

1. **数据准备**
   ```python
   # 支持格式: .npy (numpy) 或 .csv
   # 形状: (T, 200) 其中 T >= 150
   # 保存为支持的格式
   ```

2. **上传与诊断**
   - 在Web界面上传文件
   - 点击"执行诊断"按钮
   - 等待结果显示 (< 1秒)

3. **解读结果**
   - 查看诊断结论（HC/SCZ + 置信度）
   - 分析重要脑区排名
   - 观察时序热力图
   - 对比模型性能

## 📁 项目结构

```
web_app/
├── app.py              # Streamlit主应用
├── inference.py        # 模型推理引擎
├── requirements.txt    # 依赖列表
└── README.md          # 本文件
```

## 🔧 配置参数

在侧边栏可调整：

- **checkpoint_path**: 模型权重文件路径
  - 默认: `../checkpoints/best_model.pth`
  - 若不存在，使用随机初始权重

- **normalize_data**: 是否进行Z-score标准化
  - 默认: True（推荐）

## 🧠 MsRNN 模型详情

**架构：**
```
输入 (150, 200)
  ↓
多尺度1D卷积 (kernel: 3/5/9)
  ↓
多头自注意力 (4头)
  ↓
空间注意力门控
  ↓
双向GRU (隐层: 256)
  ↓
时序注意力聚合
  ↓
分类头
  ↓
输出: HC / SCZ (概率)
```

**训练数据：**
- COBRE数据集 (146患者)
- 5折交叉验证
- 准确率: 94.2%

## 📊 模型性能

| 指标 | 值 |
|------|-----|
| 准确率 | 94.2% |
| F1-Score | 0.938 |
| AUC | 0.980 |
| 灵敏度 | 93.5% |
| 特异性 | 95.0% |

**跨数据集泛化：**
- ABIDE: 89.2%
- ADHD200: 85.7%
- UCLA: 87.3%

## 🔍 可解释性分析

系统提供多种解释方法：

1. **Grad-CAM热力图**
   - 显示模型关注的时间步
   - 定位敏感脑区
   - 可视化决策过程

2. **ROI重要性排名**
   - 脑区对分类的贡献度
   - 生物学解释
   - 与神经生物学标记对应

3. **对比分析**
   - MsRNN vs 传统方法
   - 性能优势展示

## ⚠️ 使用注意

**关键声明：**
- ⚠️ 此系统为**辅助诊断**工具
- ⚠️ **不能**单独用于临床诊断
- ⚠️ 结果应与医学专家判断结合
- ⚠️ 确保输入数据已正确预处理

## 📞 技术支持

若有问题或建议，请：
1. 检查README中的常见问题
2. 验证数据格式是否正确
3. 确认模型权重文件存在

## 📚 相关资源

- 论文: "基于深度学习的脑功能网络分类方法研究"
- GitHub: [项目代码仓库]
- 数据集: [COBRE](http://fcon_1000.projects.nitrc.org/indi/retro/cobre.html)
- 脑图谱: [Schaefer 2018](https://github.com/ThomasYeoLab/CBIG)

## 📄 许可证

MIT License

---

**开发者:** [Your Name]
**最后更新:** 2024年3月
**版本:** 1.0.0

