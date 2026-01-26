FROM registry.cn-hangzhou.aliyuncs.com/atom-prod/python3.11:v3
WORKDIR /Dynames.Enterprise.Workflow
COPY ./ /Dynames.Enterprise.Workflow


ADD requirements.txt ./ 
RUN pip3 install -r ./requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
ENTRYPOINT ["python","/Dynames.Enterprise.Workflow/app_main.py"]
