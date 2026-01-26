from fastapi import APIRouter,Request
from fastapi.responses import StreamingResponse
from urllib.parse import quote
from loguru import logger  
from services.audience_service import audienceService
from models.response import RespData

from models.input.audience_input import PreviewSegmentInput,UploadSegmentInput,UpdateSegmentInput,DelSegmentInput,DisableSegmentInput,SegmentInput


router = APIRouter()
audience_service = audienceService()


@router.api_route("/dynames/v1/segment/getSegmentPackageList",  methods=["OPTIONS", "GET", "POST"],tags=["Audience"])
async def getSegmentListRouter(request:Request,curPage:int,pageSize:int,group_type=None,group_name=None,create_by=None,orderBy=None):
    tenantId = request.state.tenantId
    logger.info(f"get request:/dynames/v1/segment/getSegmentPackageList")
    resp = audience_service.get_user_segment_list(tenantId,curPage,pageSize,segment_type=group_type,segment_name=group_name,create_user=create_by,order_by=orderBy)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/getSegmentPackageById",  methods=["OPTIONS",  "GET"],tags=["Audience"])
async def getSegementByIdRouter(request:Request,segmentId:int):
    tenantId = request.state.tenantId
    logger.info(f"get request:/dynames/v1/segment/getSegmentPackageById")
    resp = audience_service.get_segment_rule_by_id(tenantId,segmentId)
    logger.info(f'resp in router {resp}')
    return resp


@router.api_route("/dynames/v1/segment/delSegmentPackage",  methods=["OPTIONS",  "POST"],tags=["Audience"])
async def delSegementRouter(request:Request,segmentDel:DelSegmentInput):
    tenantId = request.state.tenantId
    userId = request.state.userId
    logger.info(f"get request:/dynames/v1/segment/getSegmentPackageById")
    resp = audience_service.del_segment(tenantId,userId,segmentDel.segmentId)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/getSegmentPackageCount",  methods=["OPTIONS","GET", "POST"],tags=["Audience"])
async def getSegmentCountRouter(request:Request,previewInput:PreviewSegmentInput):
    tenantId = request.state.tenantId
    logger.info(f"get request:/dynames/v1/segment/getSegmentPackageById")
    resp = audience_service.preview_count(previewInput,tenantId)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/checkPeople",  methods=["OPTIONS", "GET","POST"],tags=["Audience"])
async def checkPeopleRouter(request:Request,segmentId:int):
    tenantId = request.state.tenantId
    logger.info(f"get request:/dynames/v1/segment/checkPeople")
    resp = audience_service.check_segment_usedcnt(tenantId,segmentId)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/uploadSegmentPackage",  methods=["OPTIONS",  "Post"],tags=["Audience"])
async def uploadSegmentRouter(request:Request,upload_input: UploadSegmentInput):
    tenantId = request.state.tenantId
    UserId = request.state.userId
    logger.info(f"get request:/dynames/v1/segment/uploadSegmentPackage")
    resp = audience_service.upload_segment(tenantId,UserId,upload_input)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/updSegmentPackage",  methods=["OPTIONS",  "POST"],tags=["Audience"])
async def updSegmentRouter(request:Request,update_segment_input:UpdateSegmentInput):
    tenantId = request.state.tenantId
    UserId = request.state.userId
    logger.info(f"get request:/dynames/v1/segment/updSegmentPackage")
    resp = audience_service.update_or_create_segment(tenantId,UserId,update_segment_input)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/createSegmentPackage",  methods=["OPTIONS",  "POST"],tags=["Audience"])
async def createSegmentRouter(request:Request,update_segment_input:UpdateSegmentInput):
    tenantId = request.state.tenantId
    UserId = request.state.userId
    logger.info(f"get request:/dynames/v1/segment/createSegmentPackage")
    logger.info(f'update_segment_input in router {update_segment_input}')
    resp = audience_service.update_or_create_segment(tenantId,UserId,update_segment_input)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/getSegmentPackageOptionList",  methods=["OPTIONS",  "GET"],tags=["Audience"])
async def getSegementOptionListRouter(request:Request):
    logger.info(f"get request:/dynames/v1/segment/getSegmentPackageOptionList")
    tenantId = request.state.tenantId
    resp = audience_service.get_user_segment_option_list(tenantId)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/disableSegmentPackage",  methods=["OPTIONS",  "POST"],tags=["Audience"])
async def disableSegmentRouter(request:Request,segment_disable_input:DisableSegmentInput):
    tenantId = request.state.tenantId
    UserId = request.state.userId
    logger.info(f"get request:/dynames/v1/segment/disableSegmentPackage")
    resp = audience_service.disable_segment(tenantId,UserId,segment_disable_input)
    logger.info(f'resp in router {resp}')
    return resp
@router.api_route("/dynames/v1/segment/sync3party",  methods=["OPTIONS",  "GET"],tags=["Audience"])
async def disableSegmentRouter(request:Request,segment_id:str):
    tenantId = request.state.tenantId
    UserId = request.state.userId
    logger.info(f"get request:/dynames/v1/segment/disableSegmentPackage")
    resp = audience_service.sync_3_party(tenantId,UserId,segment_id)
    logger.info(f'resp in router {resp}')
    return resp




@router.api_route("/dynames/v1/segment/searchTagVal",  methods=["OPTIONS",  "GET"],tags=["Audience"])
async def searchTagValSegmentRouter(request:Request, dim_code:str,  keyword:str):
    tenantId = request.state.tenantId
    logger.info(f"get request:/dynames/v1/segment/searchTagVal")
    resp = audience_service.search_tag_val(tenantId,dim_code,keyword)
    logger.info(f'resp in router {resp}')
    return resp

@router.api_route("/dynames/v1/segment/getDimTagValue",  methods=["OPTIONS",  "GET"],tags=["Audience"])
async def searchTagValSegmentRouter(request:Request, dim_code:str):
    tenantId = request.state.tenantId
    resp = audience_service.get_dim_tag_value(tenantId,dim_code)
    logger.info(f"get request:/dynames/v1/segment/getDimTagValue")
    return resp

@router.api_route("/dynames/v1/segment/CopySegment",  methods=["OPTIONS",  "POST"],tags=["Audience"])
async def copySegmentRouter(request:Request,item:SegmentInput):
    print('dddddddddddddddd')
    segment_id = item.segment_id
    segment_name = item.segment_name
    logger.info(f"get request:/dynames/v1/segment/CopySegment")
    logger.info(f'item in router {item}')
    resp = audience_service.CopySegment(segment_id, segment_name)
    logger.info(f'resp in router {resp}')
    return resp
   

@router.api_route("/dynames/v1/segment/exportSegments", methods=["OPTIONS", "GET"], tags=["Audience"])
async def exportSegmentsRouter(request:Request, status: int | None = None):
    tenantId = request.state.tenantId
    file_stream, filename = audience_service.export_segments(tenantId, status)
    headers = {
        "Content-Disposition": f"attachment; filename*=utf-8''{quote(filename)}"
    }
    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )




