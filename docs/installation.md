# 安装与运行

从仓库下载完整技能目录 skills/birthday-card-skill-manman，按 README 底部的安装指南放入宿主支持的位置。桌面制作环境需要允许读取用户提供的照片、写入工作目录及运行本地命令。普通聊天界面和豆包插件包的运行能力取决于接入的执行工具。

### 运行环境与手动验证

在技能目录打开终端，使用 Python 3 创建虚拟环境，安装依赖后分别构建两款本地预览：

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r scripts/requirements.txt
python scripts/build.py examples/pink/card.json output/pink
python scripts/build.py examples/blue/card.json output/blue
npx wrangler@4 pages dev output/pink --ip 127.0.0.1
```

Windows 可以用 py 创建虚拟环境，在 PowerShell 运行 .\.venv\Scripts\Activate.ps1。构建输出目录应使用新路径。用电脑浏览器打开 Wrangler 显示的网址，示例生日密码为 1201。手机测试时需要由制作人授权公开 HTTPS 部署。

手写字体 Ma Shan Zheng 采用 SIL Open Font License 1.1，详见[字体授权](../skills/birthday-card-skill-manman/assets/birthday-font-license.txt)。项目其他素材与代码未指定统一开源许可证。
