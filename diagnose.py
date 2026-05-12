"""
自动诊断脚本 - 检查环境和依赖是否完整
"""
import sys
from pathlib import Path
import subprocess

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    ok = version.major == 3 and version.minor >= 8
    status = "✅" if ok else "❌"
    print(f"{status} Python 版本: {version.major}.{version.minor}.{version.micro} "
          f"({'正常' if ok else '需要 3.8+'})")
    return ok

def check_module(module_name, pip_name=None):
    """检查模块是否安装"""
    try:
        __import__(module_name)
        print(f"✅ {module_name}")
        return True
    except ImportError:
        print(f"❌ {module_name} (缺失)")
        if pip_name:
            print(f"   安装: pip install {pip_name}")
        return False

def check_dependencies():
    """检查所有依赖"""
    print("\n检查依赖模块...")
    deps = {
        'streamlit': 'streamlit',
        'torch': 'torch',
        'numpy': 'numpy',
        'scipy': 'scipy',
        'sklearn': 'scikit-learn',
        'matplotlib': 'matplotlib',
        'pandas': 'pandas',
    }
    
    results = []
    for module, pip_name in deps.items():
        results.append(check_module(module, pip_name))
    
    return all(results)

def check_brainnet():
    """检查brainnet模块"""
    print("\n检查 brainnet 包...")
    brainnet_path = Path(__file__).parent.parent / "code" / "brainnet"
    
    if brainnet_path.exists():
        print(f"✅ brainnet 路径: {brainnet_path}")
        
        required_files = [
            "config.py",
            "dataset.py",
            "evaluate.py",
            "train.py",
            "utils.py",
            "models/__init__.py",
            "features/__init__.py",
            "explainability/__init__.py",
        ]
        
        all_exist = True
        for f in required_files:
            fpath = brainnet_path / f
            if fpath.exists():
                print(f"   ✅ {f}")
            else:
                print(f"   ❌ {f} (缺失)")
                all_exist = False
        
        return all_exist
    else:
        print(f"❌ brainnet 包不存在: {brainnet_path}")
        return False

def check_checkpoints():
    """检查模型文件"""
    print("\n检查模型文件...")
    ckpt_path = Path(__file__).parent.parent / "checkpoints" / "best_model.pth"
    
    if ckpt_path.exists():
        size_mb = ckpt_path.stat().st_size / 1024 / 1024
        print(f"✅ 模型文件存在: {ckpt_path} ({size_mb:.1f}MB)")
        return True
    else:
        print(f"⚠️  模型文件不存在: {ckpt_path}")
        print("   应用会使用随机初始权重（用于演示）")
        return False

def check_web_app_files():
    """检查Web应用文件"""
    print("\n检查Web应用文件...")
    web_dir = Path(__file__).parent
    
    required_files = [
        "app.py",
        "inference.py",
        "requirements.txt",
        "generate_demo_data.py",
    ]
    
    all_exist = True
    for f in required_files:
        fpath = web_dir / f
        if fpath.exists():
            size_kb = fpath.stat().st_size / 1024
            print(f"✅ {f} ({size_kb:.1f}KB)")
        else:
            print(f"❌ {f} (缺失)")
            all_exist = False
    
    return all_exist

def check_demo_data():
    """检查演示数据"""
    print("\n检查演示数据...")
    demo_dir = Path(__file__).parent / "demo_data"
    
    if demo_dir.exists():
        files = list(demo_dir.glob("*"))
        print(f"✅ 演示数据目录存在 ({len(files)} 文件)")
        for f in files:
            size_kb = f.stat().st_size / 1024
            print(f"   ✅ {f.name} ({size_kb:.1f}KB)")
        return True
    else:
        print(f"⚠️  演示数据目录不存在: {demo_dir}")
        print("   运行 python generate_demo_data.py 生成")
        return False

def diagnose():
    """执行完整诊断"""
    print("=" * 60)
    print("  脑功能网络诊断系统 - 环境诊断工具")
    print("=" * 60)
    
    # Step 1: Python版本
    python_ok = check_python_version()
    
    # Step 2: 依赖模块
    deps_ok = check_dependencies()
    
    # Step 3: brainnet包
    brainnet_ok = check_brainnet()
    
    # Step 4: 模型文件
    ckpt_ok = check_checkpoints()
    
    # Step 5: Web应用文件
    web_ok = check_web_app_files()
    
    # Step 6: 演示数据
    demo_ok = check_demo_data()
    
    # 总结
    print("\n" + "=" * 60)
    print("  诊断总结")
    print("=" * 60)
    
    all_ok = python_ok and deps_ok and web_ok
    
    if all_ok:
        print("✅ 所有检查通过！")
        print("\n✨ 现在可以运行应用：")
        print("   streamlit run app.py")
        print("\n然后打开浏览器访问：")
        print("   http://localhost:8501")
    else:
        print("❌ 存在缺失项，请按上方提示安装")
        if not deps_ok:
            print("\n快速修复所有依赖：")
            print("   pip install -r requirements.txt")
    
    print("\n" + "=" * 60)
    
    return all_ok

if __name__ == "__main__":
    success = diagnose()
    sys.exit(0 if success else 1)
