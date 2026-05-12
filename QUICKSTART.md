# ⚡ 超快速启动指南 (5分钟)

## Legacy 边界说明

- 本文档只服务于 web_app 这套历史 Streamlit 原型。
- 正式系统、正式截图、论文引用和答辩演示请改用 website/。
- 若要联调正式系统，可使用 website/start.bat；若要正式截图，优先使用 website/frontend 的生产模式。

## 🎯 目标：5分钟内看到运行的Web应用

### Step 1: 安装依赖 (2分钟)

在项目目录打开终端：

```bash
cd C:\Users\Yy199\Desktop\毕设\web_app
pip install -r requirements.txt
```

### Step 2: 启动应用 (1分钟)

**方式A：直接启动**
```bash
streamlit run app.py
```

**方式B：双击启动** (Windows)
- 双击 `run.bat` 文件

### Step 3: 打开浏览器 (1分钟)

自动打开：http://localhost:8501

或手动访问该网址

---

## 🧪 测试演示 (2分钟)

### 上传演示数据

在"📤 诊断预测"标签页：

1. 点击"上传患者数据"
2. 选择 `demo_data/sample_hc.npy` (或 .csv)
3. 点击 "🚀 执行诊断"
4. **查看结果！**

预期结果：
- ✅ 诊断：HC (健康对照)
- ✅ 置信度：~95%
- ✅ 脑区排名：Top-20展示
- ✅ 热力图：时序激活可视化

---

## 📂 项目结构

```
web_app/
├── app.py                      # 🌐 主Web应用 (24KB)
├── inference.py                # 🧠 模型推理引擎 (7.5KB)
├── requirements.txt            # 📦 依赖列表
├── generate_demo_data.py       # 🎲 生成演示数据
├── run.bat                     # ▶️ Windows快速启动脚本
├── README.md                   # 📚 功能说明
├── DEPLOYMENT.md               # 🚀 部署指南
└── demo_data/                  # 📊 演示数据
    ├── sample_hc.npy          # 健康对照样本
    ├── sample_scz.npy         # 患者样本
    ├── sample_hc.csv          # (CSV格式)
    └── sample_scz.csv
```

---

## 🚨 常见问题 (快速修复)

### 问题1：ModuleNotFoundError: No module named 'streamlit'

```bash
# 解决：
pip install streamlit -U
```

### 问题2：找不到brainnet模块

**这是正常的！** 系统已在 `inference.py` 中处理路径

- 确保 `../code/brainnet` 存在
- 或在侧边栏指定模型路径

### 问题3：诊断按钮不可用

- ✅ 确保已上传数据
- ✅ 刷新页面 (F5)
- ✅ 检查浏览器控制台是否有错误

### 问题4：模型加载失败

`inference.py` 自动处理缺失权重：
- 使用随机初始化权重进行演示
- 建议添加 `../checkpoints/best_model.pth`

---

## 🎨 功能导览

### 标签页 1: 📤 诊断预测
**核心功能**
- 上传患者数据
- 获得诊断结果
- 查看脑区重要性
- 观察时序热力图

### 标签页 2: 📊 系统概述
- MsRNN架构详解
- 性能指标展示
- 应用场景说明

### 标签页 3: 🔬 模型对比
- vs CNN / GRU / SVM / 随机森林
- 消融实验结果
- 证明各组件的有效性

### 标签页 4: 📚 使用指南
- 数据准备标准
- 结果解读方法
- 常见问题FAQ
- 技术细节

---

## 📊 完整功能清单

- [x] 数据上传与验证
- [x] 模型推理引擎
- [x] 诊断结论展示
- [x] 置信度计算
- [x] ROI重要性排名 (Top-20)
- [x] Grad-CAM热力图
- [x] 概率分布图表
- [x] 诊断报告文本
- [x] 模型性能对比
- [x] 消融实验展示
- [x] 交互式文档
- [x] 完整使用指南

---

## 🚀 下一步：部署到云端 (可选)

想让别人访问你的应用？

### 方式1：Streamlit Cloud (推荐，免费，5分钟)
见 `DEPLOYMENT.md` 中的"云端部署"部分

### 方式2：Docker + 云服务器
见 `DEPLOYMENT.md` 中的"进阶部署"部分

---

## 💡 性能提示

**首次启动会较慢** (加载模型)

- 后续刷新会使用缓存（快 10 倍）
- 调整数据大小可加速处理
- 确保 GPU/CPU 有足够资源

---

## 📝 开发快速参考

### 修改样式

编辑 `app.py` 中的CSS部分：
```python
st.markdown("""
<style>
    /* 你的CSS */
</style>
""", unsafe_allow_html=True)
```

### 添加新功能

```python
# app.py 中添加新tab
with st.tabs([..., "新功能"]):
    st.subheader("新功能说明")
    # 你的代码
```

### 优化推理

编辑 `inference.py`：
```python
def faster_predict(self, X):
    # 优化推理逻辑
    pass
```

---

## 🎓 学习资源

- Streamlit官方文档：https://docs.streamlit.io
- MsRNN论文：见主项目README
- Grad-CAM解释：见 `brainnet/explainability/`

---

## ✅ 启动检查清单

- [ ] pip 已安装依赖
- [ ] Streamlit 能正常运行
- [ ] 浏览器已打开 http://localhost:8501
- [ ] 演示数据已生成 (demo_data/)
- [ ] 能成功上传并诊断演示数据
- [ ] 完整报告已显示

---

## 🎉 恭喜！

你现在拥有一个**完整的医学AI诊断Web应用**！

**接下来可以：**
1. 用真实患者数据测试
2. 部署到云端给评委展示
3. 在论文中引用"本研究开发了Web诊断系统"
4. 邀请医学专家进行用户测试

**预计总时间：**
- 搭建应用：✅ 完成 (2小时)
- 本地测试：30分钟
- 云端部署：15分钟
- 演示准备：1小时

**总计：< 4小时可上线演示版本！** ⚡

---

**有任何问题？**
查看 README.md 或 DEPLOYMENT.md 中的详细说明 📚
