FROM registry.cn-hangzhou.aliyuncs.com/atom-prod/python3.11:v3
WORKDIR /Dynames.Enterprise.Api
COPY ./ /Dynames.Enterprise.Api


ADD requirements.txt ./ 
RUN pip3 install -r ./requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
ENTRYPOINT ["python","/Dynames.Enterprise.Api/app_main.py"]
