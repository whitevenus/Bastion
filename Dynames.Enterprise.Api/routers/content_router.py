import asyncio

from fastapi import APIRouter
from fastapi.params import Query

from models.input.content_input import ContentInput,WecomMediaInput

BASE_DIR = "./"
router = APIRouter()
from services.content_service import ContentService
from services.wecom_service import WeComMediaManagerSA
from services.wxsubscribe_service import WeChatMessageAPI
from services.coupon_service import CouponService
from fastapi import Request
from loguru import logger  
from fastapi import FastAPI, UploadFile, File, Form
from pathlib import Path
import os, shutil, tempfile
contentService = ContentService()
couponService = CouponService()
mgr = WeComMediaManagerSA()
wxSubscribeService = WeChatMessageAPI(appid="wxbd4b1924bbc9595a")

app = FastAPI()
@router.api_route(
    "/dynames/v1/content/getContentOptionList",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getContentOptionListRouter(request: Request,channel: int = None):

    logger.info(f"get request:/dynames/v1/content/getContentOptionList")
    tenantId = request.state.tenantId
    resp = contentService.get_content_option_list(tenantId,channel)
    return resp

@router.api_route(
    "/dynames/v1/content/getContentList",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getContentListRouter(tenantId, channelId: str =None, contentName=None, curPage: int =1, pageSize: int=10):

    logger.info(f"get request:/dynames/v1/content/getContentListRouter")
    resp = contentService.get_content_list(
        tenantId=tenantId,
        channelId=channelId,
        contentName=contentName,
        curPage=int(curPage),
        pageSize=int(pageSize)
    )
    return resp


@router.api_route(
    "/dynames/v1/content/getWecomMediaList",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getWecomMediaListRouter(curPage=1, pageSize=10):

    logger.info(f"get request:/dynames/v1/content/list_media")
    resp = mgr.list_media(page=int(curPage), page_size=int(pageSize))
    return resp


@router.api_route(
    "/dynames/v1/content/getCouponOptions",
    methods=["OPTIONS", "GET"],
    tags=["coupon"],
)
async def getCouponListRouter(request:Request):
    logger.info(f"get request:/dynames/v1/coupon/getCouponOptionList")
    tenantId = request.state.tenantId
    resp = couponService.get_coupon_option_list(tenantId)
    return resp


@router.api_route(
    "/dynames/v1/content/getWecomMediaOptions",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getWecomMediaOptions(request: Request):
    tenantId = request.state.tenantId
    url_type = request.query_params.get("jumpType", "1")  # 默认值为 "1"
    logger.info(f"get request:/dynames/v1/content/getWecomMediaOptions")
    resp = mgr.list_media_options(url_type)
    return resp

async def getWecomMediaListRouteroptions():

 
    resp = mgr.list_media_options()
    return resp


@router.api_route(
    "/dynames/v1/content/getContentById",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getContentByIdRouter(tenantId, contentId, channelId):

    logger.info(f"get request:/dynames/v1/content/getContentByIdRouter")
    resp = contentService.get_content_detail(tenantId=tenantId, contentId=contentId)
    return resp


@router.api_route(
    "/dynames/v1/content/getEmailTemplateOptions",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getEmailTemplateOptionsRouter(tenantId):

    logger.info(f"get request:/dynames/v1/content/getEmailTemplateOptionsRouter")
    resp = contentService.get_email_template_options(tenantId)
    return resp



@router.api_route(
    "/dynames/v1/content/getWechatTemplateOptions",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getWechatTemplateOptionsRouter(tenantId: str = Query(..., description="租户ID")):

    logger.info(f"get request:/dynames/v1/content/getWechatTemplateOptions")
    resp = wxSubscribeService.list_message_templates(0, 50,tenantId)
   
    return resp

@router.api_route(
    "/dynames/v1/content/getCouponOptionTypes",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getCouponListRouter(request:Request):
    logger.info(f"get request:/dynames/v1/coupon/getCouponOptionList")
    tenantId = request.state.tenantId
    resp = couponService.get_coupon_option_list(tenantId)
    return resp

@router.api_route(
    "/dynames/v1/content/createContent",
    methods=["OPTIONS", "POST"],
    tags=["content"],
)
async def createContentRouter(data: ContentInput):

    logger.info(f"get request:/dynames/v1/content/createContentRouter")
    # content_dict = data.model_dump()
    resp = contentService.create_content(
        tenantId=data.tenantId,
        contentName=data.contentName,
        contentId=data.contentId,
        content=data.content,
        link=data.link,
        channelId=data.channelId,
        loginId=data.loginId,
        fileId=data.fileId,
        templateId =data.templateId,
        contentValue=data.contentValue,
        miniAvatar=data.miniAvatar,
        linkImage=data.linkImage,
        jumpType=data.jumpType
    )

    return resp


@router.api_route(
    "/dynames/v1/content/updContent",
    methods=["OPTIONS", "POST"],
    tags=["content"],
)
async def updContentRouter(data: ContentInput):

    logger.info(f"get request:/dynames/v1/content/updContentRouter")
   
    resp = contentService.update_content(
        tenantId=data.tenantId,
        contentName=data.contentName,
        contentId=data.contentId,
        content=data.content,
        link=data.link,
        channelId=data.channelId,
        loginId=data.loginId,
        fileId=data.fileId,
        templateId =data.templateId,
        contentValue=data.contentValue,
        miniAvatar=data.miniAvatar,
        linkImage=data.linkImage,
        jumpType=data.jumpType
    )
    return resp


@router.api_route(
    "/dynames/v1/content/delContent",
    methods=["OPTIONS", "POST"],
    tags=["content"],
)
async def delContentRouter(data: ContentInput):
    logger.info(f"get request:/dynames/v1/content/delContentRouter")
   
    resp = contentService.del_content(
        tenantId=data.tenantId,
        contentId=data.contentId,
        loginId=data.loginId
    )
    return resp



@router.api_route(
    "/dynames/v1/content/updWecomMedia",
    methods=["OPTIONS", "POST"],
    tags=["content"],
)
async def upload_to_wecom(
    file: UploadFile = File(...),
    media_type: str = Form("image")          # 前端可改传 video/voice/file
):
    # 1. 保存到临时文件，保证 _upload 仍然拿到路径
    fd, tmp_name = tempfile.mkstemp(suffix=Path(file.filename).suffix)
    with os.fdopen(fd, "wb") as tmp_f:
        shutil.copyfileobj(file.file, tmp_f)
    try:
        oss_url = mgr.upload_media(tmp_name, media_type)
    finally:
        os.remove(tmp_name)                  # 清理临时文件

    return oss_url

    
@router.api_route(
    "/dynames/v1/content/addWecomMedia",
    methods=["OPTIONS", "POST"],
    tags=["content"],
)
async def add_wecom_media(
    wecomMedia: WecomMediaInput,
):
  if wecomMedia.url_type == "None":
      raise ValueError("url_type cannot be None")
  return  mgr.add_wecom_media( wecomMedia )

@router.api_route(
    "/dynames/v1/content/template",
    methods=["OPTIONS", "GET"],
    tags=["content"],
)
async def getOfficialAccountTemplateRouter():
    logger.info(f"get request:/dynames/v1/content/template")
    resp = contentService.get_official_account_template()
    return resp

if __name__ == '__main__':
    # result=asyncio.run(getWecomMediaListRouter(1,10))
    # print(result)
    # result_options=asyncio.run(getWecomMediaListRouteroptions())
    # print(result_options)
    # oss_url=asyncio.run(upload_to_wecom(filename="D:/subway.png",meida_type="image"))
    # print(oss_url)
    data=ContentInput(
    tenantId= "tenant_789",
    contentId="2505291709948880",
    channelId="7")
    # result_create=asyncio.run(createContentRouter(data))
    # print(result_create)
    result_del=asyncio.run(delContentRouter(data))
    print(result_del)