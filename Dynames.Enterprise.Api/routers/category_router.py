from services.category_service import CategoryService
from fastapi import APIRouter,Request
from services.coupon_service import CouponService
from fastapi import Form
from loguru import logger  
categoryService = CategoryService()
router = APIRouter()

@router.api_route( "/dynames/v1/strategy/getCategoryDict", methods=["OPTIONS", "GET"], tags=["Strategy"])
async def getCategoryDictRouter(request: Request):
    logger.info(f"get request:/dynames/v1/strategy/getCategoryDict, params: {request.query_params}")
    return categoryService.get_category_list()

@router.api_route("/dynames/v1/strategy/postCategory",methods=["OPTIONS","POST"],tags=["Strategy"])
async def postCategoryRouter(
    LevelName: str = Form(...),
    TenantId: int = Form(...),
    ParentId: int = Form(None),
    Level: int = Form(1)    
):
    logger.info(f"post request:/dynames/v1/strategy/postCategory, LevelName={LevelName}, TenantId={TenantId}, ParentId={ParentId}, Level={Level}")
    return categoryService.post_category(LevelName, TenantId, ParentId, Level)

@router.api_route("/dynames/v1/strategy/getCategoryTree", methods=["OPTIONS", "GET"], tags=["Strategy"])
async def getCategoryTreeRouter(request: Request):
    logger.info(f"get request:/dynames/v1/strategy/getCategoryTree, params: {request.query_params}")
    return categoryService.get_category_tree()

@router.api_route("/dynames/v1/strategy/getCategoryListByParent", methods=["OPTIONS", "POST"], tags=["Strategy"])
async def getCategoryListByParentRouter(
     parent_id: str = Form(...),
    page: int = Form(1),
    page_size: int = Form(10),
):
    if parent_id is not None:
        try:
            parent_id = int(parent_id)
        except Exception:
            parent_id = None
    logger.info(f"get request:/dynames/v1/strategy/getCategoryListByParent, parent_id={parent_id}, page={page}, page_size={page_size}")
    return categoryService.get_category_list_by_parent(parent_id, page, page_size)


@router.api_route("/dynames/v1/strategy/updateCategoryListByTenant", methods=["OPTIONS", "POST"], tags=["Strategy"])
async def updateCategoryListByTenantRouter(
      category_id: int = Form(...),
        LevelName: str = Form(...),
        Tenant: str = Form(...),
        ParentId: int = Form(...),
        level: int = Form(...)    
):
    logger.info(f"put request:/dynames/v1/strategy/updateCategoryListByTenant, category_id={category_id}, LevelName={LevelName}, TenantId={Tenant}, ParentId={ParentId}, level={level}")
    return categoryService.update_category(category_id, LevelName, Tenant, ParentId, level)

@router.api_route("/dynames/v1/strategy/delCategoryById/{id}", methods=["OPTIONS", "DELETE"], tags=["Strategy"])
async def delCategoryByIdRouter(id: int):
    logger.info(f"delete request:/dynames/v1/strategy/delCategoryById, id={id}")
    return categoryService.delete_category(id)


