from fastapi import APIRouter, Depends, UploadFile, File
from fastapi.responses import StreamingResponse
from urllib.parse import quote

from models.response import RespData
from models.input.label_input import UpdateLabelInput, SearchLabelInput,CreateLabelInput,UpdateLabelTempInput
from fastapi import HTTPException
from fastapi import Request
from services.label_service import LabelService
from loguru import logger

router = APIRouter()
label_service = LabelService()
response = RespData()


@router.api_route("/dynames/v1/label/searchLabelValue", methods=["OPTIONS", "POST", "GET"], tags=["getLabelList"])
async def searchLabelValue(request: Request, code: str = None, name: str = None, curPage: int = 1, pageSize: int = 10):
    logger.info(f"get request:/dynames/v1/label/searchLabelValue")
    tenant_id = request.state.tenantId
    labels = label_service.search_label_value(tenant_id, code, name, curPage, pageSize)

    if not labels:
        raise HTTPException(status_code=404, detail="No matching labels found.")
    return labels


@router.api_route("/dynames/v1/label/updLabel", tags=["getLabelList"], methods=["OPTIONS", "POST"])
async def updLabel(request: Request, updLabel: UpdateLabelInput):
    logger.info(f"get request:/dynames/v1/label/updLabel")
    tenantId = request.state.tenantId
    userId = request.state.userId
    labelCode = updLabel.tag_id
    labelStatus = updLabel.status
    return label_service.update_label_status(labelCode, tenantId, labelStatus, userId)


@router.api_route("/dynames/v1/label/getLabelTreeOptions", tags=['getLabelList'], methods=["OPTIONS", "GET"])
async def getLabelTreeOptions(request: Request):
    logger.info(f"get request:/dynames/v1/label/getLabelTreeOptions")
    tenantId = request.state.tenantId
    label_tree_options = label_service.get_label_tree_options(tenantId)
    return label_tree_options


@router.api_route("/dynames/v1/label/getLabelListByLevel", tags=['getLabelList'], methods=["OPTIONS", "GET"])
async def getLabelListByLevel(request: Request, levelid: str, curPage: int = 1, pageSize: int = 10, ):
    logger.info(f"get request:/dynames/v1/label/getLabelListByLevel")
    tenantId = request.state.tenantId
    result = label_service.get_label_listByLevel(tenantId, levelid, curPage, pageSize)
    return result


@router.api_route("/dynames/v1/label/getLabelFilterOptions", tags=['getLabelList'], methods=["OPTIONS", "GET"])
async def getLabelListByLevel(request: Request):
    logger.info(f"get request:/dynames/v1/label/getLabelFilterOptions")
    tenantId = request.state.tenantId
    userId = request.state.userId
    result = label_service.getLabelFilterOptions(tenantId, userId)
    return result

@router.api_route('/dynames/v1/label/getLabelList',tags=['getLabelList'], methods=["OPTIONS", "GET"])
async def getLabelList(request: Request):
    logger.info(f"get request:/dynames/v1/label/getLabelList")
    tenantId = request.state.tenantId
    id = request.query_params.get('id')
    result = label_service.get_label_by_code(tenantId, id)
    return result


@router.api_route('/dynames/v1/label/CreateLabel',tags=['getLabelList'], methods=["OPTIONS", "POST"])
async def createLabelLevel(request:CreateLabelInput):
    logger.info(f"get request:/dynames/v1/label/CreateLabel")
    result = label_service.create_label(request)
    return result

@router.api_route('/dynames/v1/label/UpdateLabel',tags=['getLabelList'], methods=["OPTIONS", "POST"])
async def updateLabelLevel(request:UpdateLabelTempInput):
    logger.info(f"get request:/dynames/v1/label/UpdateLabel")
    result = label_service.update_label(request)
    return result

@router.api_route('/dynames/v1/label/GetLabelDimensionRecord',tags=['getLabelList'], methods=["OPTIONS", "GET"])
async def getLabelDimensionRecord(request: Request, curPage: int = 1, pageSize: int = 10):
    logger.info(f"get request:/dynames/v1/label/GetLabelDimensionRecord")
    tenantId = request.state.tenantId
    result = label_service.get_log_label_records(tenantId, curPage, pageSize)
    return result

@router.api_route('/dynames/v1/label/DownloadImportTemplate',tags=['getLabelList'], methods=["OPTIONS", "GET"])
async def downloadImportTemplate(request: Request):
    """
    下载标签批量导入的Excel模板
    
    模板包含示例数据和列说明，方便用户填写
    """
    logger.info(f"get request:/dynames/v1/label/DownloadImportTemplate")
    try:
        logger.info("开始生成模板文件...")
        file_stream, filename = label_service.download_import_template()
        logger.info(f"模板文件生成成功: {filename}")
        headers = {
            "Content-Disposition": f"attachment; filename*=utf-8''{quote(filename)}"
        }
        logger.info("返回文件流响应")
        return StreamingResponse(
            file_stream,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers=headers,
        )
    except Exception as e:
        logger.error(f"下载模板失败: {str(e)}", exc_info=True)
        return RespData().fail(errorCode='500', errorMessage=f'下载模板失败: {str(e)}')

@router.api_route('/dynames/v1/label/ImportLabels',tags=['getLabelList'], methods=["OPTIONS", "POST"])
async def importLabels(request: Request, file: UploadFile = File(...)):
    """
    批量导入标签
    
    支持 Excel (.xlsx, .xls) 和 CSV 文件格式
    
    文件格式要求:
    - 必需列: 
      * LabelDimCode (标签代码)
      * LabelDimName (标签名称)
      * LabelDimType (标签类型)
      * LabelDimParent (父级标签ID或名称，支持通过ID或名称查找)
    - 可选列: 
      * LabelDimNameEN (标签英文名称)
      * UseType (使用类型)
    
    标签类型支持: string, integer, float, date, datetime
    使用类型支持: list, value, date
    
    注意: LabelDimParent 可以是父级标签的ID（整数）或名称（字符串），系统会自动识别
    """
    logger.info(f"get request:/dynames/v1/label/ImportLabels, filename: {file.filename}")
    
    try:
        tenantId = request.state.tenantId
        userName = getattr(request.state, 'userName', '系统')
        
        # 读取文件内容
        file_content = await file.read()
        filename = file.filename
        
        # 调用导入服务
        result = label_service.import_labels_from_file(
            tenant_id=tenantId,
            user_name=userName,
            file_content=file_content,
            filename=filename
        )
        
        return result
        
    except Exception as e:
        logger.error(f"导入标签失败: {str(e)}")
        return RespData().fail(errorCode='500', errorMessage=f'导入失败: {str(e)}')
