"""
模型推理接口
封装MsRNN推理 + 可解释性分析
"""
import sys
from pathlib import Path
import numpy as np
import torch
from typing import Tuple, Dict

# 添加brainnet模块路径
BRAINNET_PATH = Path(__file__).parent.parent / "code"
sys.path.insert(0, str(BRAINNET_PATH))

from brainnet.models import MsRNNModel
from brainnet.config import MODEL_CONFIG, DATA_CONFIG
from brainnet.features import BrainDataPreprocessor, StaticFCBuilder
from brainnet.explainability import LeaveOneROIOut, GradCAM
from brainnet.utils import get_device


class DiagnosisEngine:
    """医学诊断引擎"""
    
    def __init__(self, checkpoint_path: str = None):
        """
        Parameters
        ----------
        checkpoint_path : str
            已训练模型检查点路径
        """
        self.device = get_device()
        self.model_config = MODEL_CONFIG.copy()
        self.model_config["input_dim"] = 200
        self.model_config["time_steps"] = 150
        self.model_config["num_classes"] = 2
        
        self.class_names = {
            0: "健康对照 (HC)",
            1: "精神分裂症 (SCZ)"
        }
        
        # 初始化模型
        self.model = MsRNNModel(
            input_dim=self.model_config["input_dim"],
            time_steps=self.model_config["time_steps"],
            conv_kernels=self.model_config["conv_kernels"],
            conv_channels=self.model_config["conv_channels"],
            gru_hidden=self.model_config["gru_hidden"],
            gru_layers=self.model_config["gru_layers"],
            n_heads=self.model_config["n_heads"],
            num_classes=self.model_config["num_classes"],
            dropout=self.model_config["dropout"]
        ).to(self.device)
        
        self.model.eval()
        
        # 加载预训练权重（如果提供）
        if checkpoint_path:
            try:
                ckpt = torch.load(checkpoint_path, map_location=self.device)
                # 兼容不同保存格式的 key
                state_dict = (
                    ckpt.get('model_state_dict')
                    or ckpt.get('model_state')
                    or ckpt
                )
                self.model.load_state_dict(state_dict, strict=False)
                print(f"[OK] 模型已加载: {checkpoint_path}")
            except Exception as e:
                print(f"[WARN] 模型加载失败: {e}，将使用初始化权重进行演示")
        
        # 初始化工具
        self.preprocessor = BrainDataPreprocessor(tr=2.0)
        self.fc_builder = StaticFCBuilder(method="pearson")
        self.gradcam = GradCAM(self.model, target_layer_name="gru")
        self.lorf = None  # 需要在predict时初始化
        
    def preprocess(self, X: np.ndarray, normalize: bool = True) -> np.ndarray:
        """
        预处理时间序列数据
        
        Parameters
        ----------
        X : np.ndarray
            输入形状 (N, T, n_rois) 或 (T, n_rois)
        normalize : bool
            是否进行标准化
            
        Returns
        -------
        X_proc : np.ndarray
            预处理后的数据
        """
        # 确保3维
        if X.ndim == 2:
            X = X[np.newaxis, ...]  # (T, n_rois) -> (1, T, n_rois)
        
        # 截断或补齐到150时间步
        T = X.shape[1]
        target_T = 150
        if T > target_T:
            X = X[:, :target_T, :]
        elif T < target_T:
            pad = np.zeros((X.shape[0], target_T - T, X.shape[2]), dtype=np.float32)
            X = np.concatenate([X, pad], axis=1)
        
        # 标准化
        if normalize:
            mean = X.mean(axis=1, keepdims=True)
            std = X.std(axis=1, keepdims=True) + 1e-8
            X = (X - mean) / std
        
        return X.astype(np.float32)
    
    def predict(self, X: np.ndarray) -> Dict:
        """
        执行诊断预测
        
        Parameters
        ----------
        X : np.ndarray
            预处理后的数据 (N, 150, 200)
            
        Returns
        -------
        results : dict
            诊断结果
            {
                'predictions': [class_idx, ...],
                'probabilities': [[p0, p1], ...],
                'class_names': ['HC', 'SCZ'],
                'confidences': [conf, ...]
            }
        """
        X_tensor = torch.from_numpy(X).float().to(self.device)
        
        with torch.no_grad():
            logits = self.model(X_tensor)
            probs = torch.softmax(logits, dim=1)
            preds = probs.argmax(dim=1)
        
        probs_np = probs.cpu().numpy()
        preds_np = preds.cpu().numpy()
        
        confidences = np.max(probs_np, axis=1)
        
        return {
            'predictions': preds_np,
            'probabilities': probs_np,
            'class_names': [self.class_names[i] for i in range(len(self.class_names))],
            'confidences': confidences
        }
    
    def analyze_importance(self, X: np.ndarray, y: np.ndarray = None) -> Dict:
        """
        分析脑区重要性（使用Grad-CAM）
        
        Parameters
        ----------
        X : np.ndarray
            输入数据 (N, T, n_rois)
        y : np.ndarray, optional
            标签
            
        Returns
        -------
        importance_dict : dict
            {
                'roi_importance': (n_rois,),  # 每个ROI的重要性
                'top_rois': list,  # 排序后的ROI索引
                'heatmaps': list,  # 时序热力图
            }
        """
        X_tensor = torch.from_numpy(X).float().to(self.device)
        
        # Grad-CAM：ROI敏感性
        roi_sensitivity = self.gradcam.roi_sensitivity(X_tensor, 
                                                       torch.zeros(len(X), dtype=torch.long).to(self.device))
        
        # 时序热力图（第一个样本）
        heatmap = self.gradcam.compute(X_tensor[:1], target_class=0)
        
        top_rois = np.argsort(roi_sensitivity)[::-1][:20]  # Top 20
        
        return {
            'roi_importance': roi_sensitivity,
            'top_rois': top_rois,
            'heatmap': heatmap.squeeze().cpu().numpy() if hasattr(heatmap, 'cpu') else np.array(heatmap).squeeze(),
        }
    
    def generate_report(self, X: np.ndarray, 
                       prob: np.ndarray,
                       importance: Dict) -> str:
        """
        生成诊断文本报告
        """
        pred_class = np.argmax(prob)
        confidence = np.max(prob)
        
        report = f"""
========== 脑功能网络诊断报告 ==========

【诊断结论】
预测类别: {self.class_names[pred_class]}
置信度: {confidence:.2%}

【概率分布】
"""
        for i, name in enumerate(self.class_names.values()):
            report += f"  {name}: {prob[i]:.4f}\n"
        
        report += f"""
【数据统计】
输入时间步: {X.shape[1]}
ROI数量: {X.shape[2]}

【重要脑区 (Top-10)】
"""
        for rank, roi_idx in enumerate(importance['top_rois'][:10], 1):
            report += f"  #{rank}: ROI-{roi_idx} (重要性: {importance['roi_importance'][roi_idx]:.4f})\n"
        
        report += "\n===================================\n"
        
        return report


# 全局模型实例（缓存）
_engine = None

def get_engine(checkpoint_path: str = None) -> DiagnosisEngine:
    """获取全局诊断引擎实例"""
    global _engine
    if _engine is None:
        _engine = DiagnosisEngine(checkpoint_path)
    return _engine
