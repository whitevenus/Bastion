from lib.db.pg_orm import postgres_utils
from lib.utils.date_util import DateUtils
from models.entity.user_entity import UserEntity
from models.entity.role_entity import RoleEntity
# from lib.db.sqlserver_orm import sqlserver_utils
from models.response import RespData
from loguru import logger


class UserService:
    def __init__(self):
        # self.conn = sqlserver_utils
        self.conn = postgres_utils

    def get_info_list(
            self,
            input_model,
            output_model,
            tenant_id,
            condition,
            page_num=1,
            page_size=99,
            get_created=False,
            get_role_name=False
    ):
        """
        Retrieve a list of information based on given conditions.

        This function queries the database for information based on the tenantId and an optional target table ID,
        formats the results, and returns them.

        Parameters:
        - input_model: Database model used to query data from the database.
        - output_model: Output model used to format the queried data.
        - tenant_id: Tenant ID used to filter the query.
        - target_id: Optional target ID, if provided, it will be added to the query conditions.
        - page_num: Page number for pagination, defaults to 1.
        - page_size: Number of items per page for pagination, defaults to 10.

        Returns:
        - A success response containing the list of formatted data.
        """

        # Perform a paged query using the specified conditions to retrieve rows
        rows = self.conn.filter_paged(input_model, page_num, page_size, filters=condition)
        try:
            # Initialize the response list to store formatted row data
            response_list = self.get_output_dict(
                output_model,
                rows,
                get_created=get_created,
                tenant_id=tenant_id,
                get_role_name=get_role_name
            )
            resp = RespData().success(data=response_list)
            resp["pageSize"] = page_size
            resp["pageNum"] = page_num
            resp["totalCount"] = len(response_list)

            return resp
        except Exception as e:
            logger.error(e)
            return RespData().fail(errorCode=500, errorMessage=str(e))

    def get_names(self, tenant_id, get_created, get_role_name):
        user_dict = {}
        role_dict = {}
        if get_created:
            condition = [UserEntity.TenantId == tenant_id]
            user_rows = self.conn.filter(UserEntity, filters=condition)
            user_dict = {str(row.UserId): row.UserName for row in user_rows}
        if get_role_name:
            condition = [RoleEntity.TenantId == tenant_id]
            role_rows = self.conn.filter(RoleEntity, filters=condition)
            role_dict = {str(row.RoleId): row.RoleName for row in role_rows}
        return user_dict, role_dict

    def get_output_dict(self, output_model, rows, get_created=False, tenant_id=None, get_role_name=False):
        response_list = []

        user_dict, role_dict = self.get_names(tenant_id, get_created, get_role_name)

        # Iterate over the retrieved rows
        for row in rows:
            # Format each row into the output model
            formatted_row = output_model.from_entity(row)
            if get_created:
                formatted_row.created_user_name = user_dict.get(str(row.CreatedUserId))
                formatted_row.updated_user_name = user_dict.get(str(row.UpdatedUserId))

            if get_role_name:
                formatted_row.role_name = role_dict.get(row.RoleId)
            if row.CreatedAt is None:
                formatted_row.created_at = ''
            if row.UpdatedAt is None:
                formatted_row.updated_at = ''

            # Attempt to validate the formatted row, raise an exception if validation fails
            try:
                output_model.model_validate(formatted_row)
            except Exception as e:
                raise e

            # Convert the validated row to a dictionary and append it to the response list
            response_list.append(formatted_row.model_dump())

        return response_list

    def update_info(self, condition, data_model, update_dict, login_id):
        """
        Update the information of a specific record for a given tenant and ID.

        This method queries a record from the database using the provided tenant ID and target ID,
        then updates the record with the data specified in update_dict. If any exception occurs during
        the query or update process, it returns the exception message.

        Parameters:
        - tenant_id (str): The tenant ID used to locate specific tenant data.
        - target_id (str): The ID of the target record, uniquely identifying a record along with tenant_id.
        - data_model (class): The data model class used for database queries, specifying the structure of the record.
        - update_dict (dict): A dictionary containing the fields and their new values to be updated.

        Returns:
        - str: If an exception occurs during the update process, returns the exception message
        """
        update_dict.update({"UpdatedAt": DateUtils.new_to_yyyy_mm_ddhhmmss(),
                            "UpdatedUserId": login_id})

        # Query the database based on the condition to get the record to be updated
        query_result = self.conn.get_unique(model=data_model, filters=condition)

        # Update the attributes of the query result using the key-value pairs from update_dict
        for key, value in update_dict.items():
            setattr(query_result, key, value)

        # Attempt to save the updated record back to the database
        try:
            self.conn.update(query_result)
            return RespData().success(data=[])
        except Exception as e:
            # If an exception occurs during the update, return the exception message
            return RespData().fail(errorCode="500", errorMessage=str(e))
