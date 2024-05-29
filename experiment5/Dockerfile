FROM python:3.7

# 设置工作目录
WORKDIR /app

# 安装 Python 依赖
# 在下一行中，按需添加你的程序所需的依赖包
RUN pip3 install -i https://pypi.tuna.tsinghua.edu.cn/simple RPi.GPIO gpiozero smbus rpi_ws281x apds9960

# 安装 QUIC 依赖
# 在下一行中，更改源文件路径为实验四中的 libmsquic.so.2 相对于 Dockerfile 所在目录的相对路径
COPY ./libmsquic.so.2 /usr/lib/

# 复制代码
COPY src/ /app/

# 运行 Python 脚本
CMD ["bash", "entrypoint.sh"]

