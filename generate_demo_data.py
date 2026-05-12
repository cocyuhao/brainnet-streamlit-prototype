"""
生成测试数据用于演示
"""
import numpy as np
from pathlib import Path

def generate_demo_data():
    """生成用于演示的合成患者数据"""
    np.random.seed(42)
    
    # 生成两类数据
    # HC (健康对照) - 类别0
    hc_data = np.random.normal(0, 1.0, (150, 200)).astype(np.float32)
    
    # SCZ (精神分裂症) - 类别1 - 具有不同的信号特征
    scz_base = np.random.normal(0.3, 1.2, (150, 200)).astype(np.float32)
    # 添加一些结构特征
    scz_data = scz_base + 0.2 * np.sin(np.linspace(0, 2*np.pi, 150))[:, np.newaxis]
    
    # 保存为.npy格式
    demo_dir = Path(__file__).parent / "demo_data"
    demo_dir.mkdir(exist_ok=True)
    
    np.save(demo_dir / "sample_hc.npy", hc_data)
    np.save(demo_dir / "sample_scz.npy", scz_data)
    
    # 也保存为CSV格式
    import pandas as pd
    pd.DataFrame(hc_data).to_csv(demo_dir / "sample_hc.csv", index=False)
    pd.DataFrame(scz_data).to_csv(demo_dir / "sample_scz.csv", index=False)
    
    print(f"✓ 演示数据已生成:")
    print(f"  - {demo_dir / 'sample_hc.npy'}")
    print(f"  - {demo_dir / 'sample_scz.npy'}")
    print(f"  - {demo_dir / 'sample_hc.csv'}")
    print(f"  - {demo_dir / 'sample_scz.csv'}")
    print(f"\n可在Web界面中上传这些文件进行测试")

if __name__ == "__main__":
    generate_demo_data()
