@echo off
chcp 65001 >nul
echo 使用清华镜像安装 requirements.txt 中的依赖...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
pause
