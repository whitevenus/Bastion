from datetime import datetime, timezone

import pandas as pd
from typing import List
import io
from fastapi.responses import JSONResponse

from models.entity.unsubscribe_entity import UnSubscribeEntity
from services.unsubcribe_service import unSubcribeService
from models.input.unsubsrcibe_input import AddUnSubscribeInput,UnSubscribeErrorInput,DelUnSubscribeInput,UpdateUnSubscribeInput
from models.response import RespData
from fastapi import APIRouter,Response,Request,HTTPException,File,UploadFile
from loguru import logger  

from lib.utils.utils import read_content


unsubscribe_service = unSubcribeService()

router = APIRouter()
@router.api_route("/dynames/v1/unSubscribe/getUnSubscribeList", methods=["OPTIONS", "GET", "POST"],tags=["UnSubscribe"])
async def getUnsubscribeListRouter(request:Request,curPage:int,pageSize:int,unSubscribeValue=None,valueType=None,createUser=None,orderBy=None):
        tenant_id = request.state.tenantId
        # user_id = request.state.userId

        paged_unsubscribe = unsubscribe_service.get_unsubscribe_list(tenant_id,curPage,pageSize,unSubscribeValue,valueType,createUser,orderBy)
        return paged_unsubscribe


@router.api_route("/dynames/v1/unSubscribe/createUnSubscribe", methods=["OPTIONS", "POST"],tags=["UnSubscribe"])
async def createUnSubscribeRouter(request:Request,addInput:AddUnSubscribeInput):
        logger.info(addInput.dict())
        tenant_id = request.state.tenantId
        user_id = request.state.userId
        # 同步到ck表中，需要通过手机号去查询member_id
        success, message = unSubcribeService().add_unsubscribe_ck(addInput.unSubscribeValue,addInput.block_type)
        # success = True
        if success:
                res = unsubscribe_service.add_item(tenant_id,user_id,addInput)
        else:
                return message
        return res

@router.api_route("/dynames/v1/unSubscribe/batchImportFromExcel", methods=["OPTIONS", "POST"], tags=["UnSubscribe"])
async def batch_import_unsubscribe_from_excel(
        request: Request,
        file: UploadFile = File(...)
):
        """
        从Excel批量导入退订信息
        """
        return await unSubcribeService().create_batch_unsubscribe(request, file)

@router.api_route("/dynames/v1/unSubscribe/delImportFromExcel", methods=["OPTIONS", "POST"], tags=["UnSubscribe"])
async def delete_import_unsubscribe_from_excel(
        request: Request,
        file: UploadFile = File(...)
):
        """
        从Excel批量删除退订信息
        """
        return await unSubcribeService().delete_batch_unsubscribe(request, file)

@router.api_route("/dynames/v1/unSubscribe/updateUnSubscribe", methods=["OPTIONS", "POST"], tags=["UnSubscribe"])
async def updateUnSubscribeRouter(request: Request, updateInput: UpdateUnSubscribeInput):
        """
        更新退订信息的路由
        """
        logger.info(updateInput.dict())
        tenant_id = request.state.tenantId
        user_id = request.state.userId
        
        success, message = unSubcribeService().update_unsubscribe_ck(
                        updateInput.unSubscribeValue, 
                        updateInput.block_type, 
                )
        if not success:
                logger.warning(f"CK表更新失败: {message}")
                return message
        res = unSubcribeService().update_item(tenant_id, user_id, updateInput)
        return res


@router.api_route("/dynames/v1/unSubscribe/delUnSubscribe",methods=["OPTIONS","GET", "POST"],tags=["UnSubscribe"])
async def delUnSubscribeRouter(request:Request,id_input:DelUnSubscribeInput):
        tenant_id = request.state.tenantId
        user_id = request.state.userId
        res = unsubscribe_service.delete_item(tenant_id,user_id,id_input.id)
        return res


@router.api_route("/dynames/v1/unSubscribe/uploadUnSubscribeFile",methods=["OPTIONS", "POST"],tags=["UnSubscribe"])
async def uploadUnSubscribeFileRouter(request:Request,file: UploadFile = File(...)):
        filename = file.filename
        content = await file.read()
        res = unsubscribe_service.upload_file_count(content,filename)
        logger.info(f"uploadUnSubscribeFileRouter:{res}")
        return res

@router.api_route("/dynames/v1/unSubscribe/createBatchUnSubscribe",methods=["OPTIONS", "POST"],tags=["UnSubscribe"])
async def uploadUnSubscribeRouter(request:Request,file: UploadFile = File(...)):
        tenant_id = request.state.tenantId
        user_id = request.state.userId
        contents = await file.read()
        filename = file.filename
        res = unsubscribe_service.upload_file_add(tenant_id,user_id,contents,filename)
        return res


@router.api_route("/dynames/v1/unSubscribe/getErrorByExcel",methods=["OPTIONS", "POST","GET"],tags=["UnSubscribe"])
async def downloadUnSubscribeErrorRouter(request:Request,error_input:UnSubscribeErrorInput):
        excel_bytes = unsubscribe_service.download_unsubscribe_error(error_input)

        response = Response(excel_bytes, media_type='application/vnd.ms-excel')
        response.headers['Content-Disposition'] = 'attachment; filename="upload_error_info.csv"'
        return response

import urllib.parse
@router.api_route("/dynames/v1/unSubscribe/downloadUploadTemplate",methods=["OPTIONS", "POST","GET"],tags=["UnSubscribe"])        
async def downloadUbSubscribeTemplate():
    excel_bytes = unsubscribe_service.download_unsubscribe_template()
    
    # 设置正确的响应头
    response = Response(
        content=excel_bytes,
        media_type='text/csv; charset=utf-8-sig'  # 明确指定字符集
    )
    response.headers['Content-Disposition'] = 'attachment; filename="UploadUnSubscribeTemplate.csv"'
    response.headers['Content-Type'] = 'text/csv; charset=utf-8-sig'
    
    return response

    
    