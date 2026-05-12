# 🚀 Web应用部署指南

## Legacy 边界说明

- 本部署文档只对应 web_app 历史 Streamlit 原型。
- 正式系统部署、正式演示和正式截图不应继续基于本目录执行；当前 authoritative system 是 website/。
- 下述步骤保留作历史参考，避免未来误把 legacy 原型重新发布为正式系统。

## 快速本地启动

### Windows用户
双击 `run.bat` 文件自动启动

或在终端执行：
```bash
streamlit run app.py
```

### macOS/Linux用户
```bash
streamlit run app.py
```

然后打开浏览器访问：http://localhost:8501

---

## 云端部署 (Streamlit Cloud)

最快的上线方式（**完全免费**）

### 步骤1：上传代码到GitHub

```bash
# 初始化git仓库
cd web_app
git init
git add .
git commit -m "Initial commit: Brain Network Diagnosis System"

# 创建GitHub账户并新建仓库 brain-network-diagnosis
# 然后推送代码
git remote add origin https://github.com/YOUR_USERNAME/brain-network-diagnosis.git
git branch -M main
git push -u origin main
```

### 步骤2：在Streamlit Cloud部署

1. 登陆 https://streamlit.io/cloud
2. 点击"New App"
3. 选择你的GitHub仓库和分支
4. 指定运行文件：`web_app/app.py`
5. 点击"Deploy"

**费用：** 完全免费！

**URL示例：** `https://[username]-brain-network-diagnosis.streamlit.app`

---

## 进阶部署：Docker + 云服务器

### Dockerfile

在 `web_app/` 目录创建 `Dockerfile`：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install -r requirements.txt

# 复制应用文件
COPY . .

# Streamlit配置
RUN mkdir -p ~/.streamlit && \
    echo "\
[server]\n\
headless = true\n\
port = 8501\n\
" > ~/.streamlit/config.toml

# 暴露端口
EXPOSE 8501

# 运行应用
CMD ["streamlit", "run", "app.py"]
```

### 构建并运行

```bash
# 构建镜像
docker build -t brain-diagnosis:latest .

# 本地运行
docker run -p 8501:8501 brain-diagnosis:latest

# 访问：http://localhost:8501
```

### 部署到云服务器

**选项1：Heroku (已停止免费服务)**

**选项2：AWS EC2**
```bash
# 在EC2实例上
git clone https://github.com/yourname/brain-network-diagnosis.git
cd brain-network-diagnosis/web_app
pip install -r requirements.txt
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

**选项3：Google Cloud Run**
```bash
gcloud run deploy brain-diagnosis \
  --source . \
  --platform managed \
  --memory 1Gi \
  --port 8501
```

**选项4：阿里云 / 腾讯云**
- 创建Linux云服务器
- SSH连接后运行上述AWS步骤

---

## 性能优化建议

### 1. 模型缓存加速

编辑 `inference.py` 中的 `get_engine()`：

```python
@st.cache_resource  # Streamlit缓存装饰器
def get_engine(checkpoint_path: str = None) -> DiagnosisEngine:
    global _engine
    if _engine is None:
        _engine = DiagnosisEngine(checkpoint_path)
    return _engine
```

### 2. 减少模型大小

使用轻量化模型版本：

```python
# inference.py 中改为
from brainnet.models import LightMsRNNModel
self.model = LightMsRNNModel(...)  # 70% 参数减少
```

### 3. 异步处理

对于大规模并发，可使用FastAPI后端：

```python
# backend.py (FastAPI)
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from inference import get_engine

app = FastAPI()

@app.post("/predict")
async def predict(data: bytes):
    engine = get_engine()
    X = np.frombuffer(data, dtype=np.float32).reshape(-1, 200)
    results = engine.predict(X)
    return JSONResponse(results)
```

然后Streamlit通过HTTP调用后端。

---

## 常见问题排查

### Q1: ImportError: No module named 'brainnet'

**原因：** Python路径不包含 `code` 目录

**解决：**
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "code"))
```

### Q2: CUDA out of memory

**原因：** GPU显存不足

**解决：**
```python
# inference.py 中强制使用CPU
self.device = torch.device('cpu')
```

### Q3: 模型权重加载失败

**原因：** checkpoint路径不存在或格式错误

**解决：**
- 检查路径是否正确：`../checkpoints/best_model.pth`
- 权重文件必须由PyTorch保存
- 型号配置必须匹配

### Q4: 数据上传失败

**原因：** 数据形状不符合要求

**解决：**
```python
# 数据必须是 (T, 200) 的numpy数组
# 或 (N, 150, 200) 的批量数据
assert X.shape[-1] == 200, "ROI数量必须是200"
assert X.ndim == 2 or X.ndim == 3, "维度必须是2或3"
```

---

## 监控与日志

### 本地日志
```bash
# 查看Streamlit详细日志
streamlit run app.py --logger.level=debug
```

### 云端监控

**Streamlit Cloud：**
- 登陆 https://share.streamlit.io
- 选择app查看日志和统计

**Docker：**
```bash
docker logs -f container_id
```

---

## 成本估算

| 部署方式 | 启动成本 | 月运营成本 | 流量限制 |
|---------|--------|---------|--------|
| Streamlit Cloud | 免费 | 免费 | 1GB RAM |
| AWS EC2 (t3.small) | 免费额度 | ~$10 | 取决于instance |
| Google Cloud Run | 免费 | ~$5 | 2M请求/月免费 |
| Docker (自建) | 免费 | 服务器成本 | 无限 |

---

## 最快上线方案（推荐）

⏱️ **时间：10分钟**

1. GitHub创建账户（5分钟）
2. 代码push到GitHub（3分钟）
3. Streamlit Cloud部署（2分钟）

**完成！网址：** `https://yourapp.streamlit.app`

可立即演示给评委和医学专家！

---

## 下一步

1. ✅ 本地测试应用
2. ✅ 准备真实患者数据集
3. ✅ 部署到云端
4. ✅ 在论文中引用Web系统
5. ✅ 展示给学位评委

**预计完成时间：** 2-3天 ⏰
