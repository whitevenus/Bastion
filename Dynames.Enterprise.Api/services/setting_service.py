import json
from lib.utils.aes_util import aesUtil
from lib.utils.date_util import DateUtils
from lib.utils.id_util import IDUtils
from models.entity.tenant.tenant_entity import TenantEntity
from models.entity.user_entity import UserEntity
from models.entity.role_entity import RoleEntity, RoleResourceRefEntity, RoleButtonRefEntity
from models.entity.button_entity import ButtonEntity
from models.entity.resource_entity import ResourceEntity
from models.response import RespData
from loguru import logger  
from lib.config import AES_KEY, VUE_AES_KEY
from models.view.setting_view import ResourceSelectView
from services.user_service import UserService


class SettingService(UserService):
    def __init__(self):
        super().__init__()

    def get_resource_by_id(self, tenant_id, role_id):
        """
        Retrieve a list of resources based on the provided tenant ID and role ID.

        This method queries the `RoleResourceRefEntity` and `ResourceEntity` tables using SQLAlchemy ORM,
        joining them based on the relationship between roles and resources. It filters the results
        to only include entries that match the specified tenant and role IDs. The resulting resource
        entities are then converted into a dictionary list for response.

        Parameters:
        - tenant_id: The tenant ID used to scope the query.
        - role_id: The role ID used to scope the query.

        Returns:
        - response_list: A list of dictionaries, each representing a resource entity.
        """
        logger.info(f"Getting resources")
        try:
            with self.conn.Session() as session:
                # Query RoleResourceRefEntity and ResourceEntity tables and join them based on the relationship
                rows = session.query(RoleResourceRefEntity, ResourceEntity).join(
                    ResourceEntity, RoleResourceRefEntity.ResourceId == ResourceEntity.ResourceId
                ).filter(
                    RoleResourceRefEntity.RoleId == role_id,
                    RoleResourceRefEntity.TenantId == tenant_id,
                    ResourceEntity.TenantId == tenant_id
                         ).all()
                logger.info(f"Retrieved {len(rows)} rows for tenantId: {tenant_id}, roleId: {role_id}")

                # Extract the ResourceEntity part from the query results
                rows = [row[1] for row in rows]
                logger.info(f"Extracted {len(rows)} ResourceEntity objects")

                # Convert the resource entities into a dictionary list
                response_list = self.get_output_dict(ResourceSelectView, rows)

                return RespData().success(data=response_list)
        except Exception as e:
            logger.error(f"Error occurred while fetching resources: {str(e)}")
            raise

    def get_button_list(self, tenant_id, role_id=None):
        logger.info("Getting button list")
        try:
            with self.conn.Session() as session:
                rows = session.query(RoleButtonRefEntity, ButtonEntity, ResourceEntity).join(
                    ButtonEntity, RoleButtonRefEntity.ButtonId == ButtonEntity.ButtonId).join(
                    ResourceEntity, ButtonEntity.ParentId == ResourceEntity.ResourceId).filter(
                    ResourceEntity.TenantId == tenant_id,
                    RoleButtonRefEntity.TenantId == tenant_id,
                    ResourceEntity.TenantId == tenant_id
                )
                # Add role_id filter if provided
                if role_id is not None:
                    rows = rows.filter(RoleButtonRefEntity.RoleId == role_id)

                # Initialize the button list and seen button IDs set
                button_list = []
                seen_button_ids = set()

                # Process each row to build the button list
                for row in rows:
                    child_button_id = row[1].ButtonId
                    if child_button_id not in seen_button_ids:
                        buttons = {
                            "resource_id": row[2].ResourceId, "parent_id": row[2].ParentId,
                            "resource_name": row[2].ResourceName, "child_button_id": child_button_id,
                            "child_button_name": row[1].ButtonName,
                        }
                        button_list.append(buttons)
                        seen_button_ids.add(child_button_id)
                logger.info(f"Constructed button list with {len(button_list)} entries")
                return button_list
        except Exception as e:
            logger.error(f"Error occurred while fetching button list: {str(e)}")
            raise

    def get_button_data(self, tenant_id, role_id=None, button_id_list=False):
        """
        Retrieve button data.

        This function fetches a list of buttons based on the tenant ID and role ID,
        and organizes this list into a hierarchical structure. If `button_id_list` is
        set to True, it also returns a list of button IDs.

        Parameters:
        - tenant_id (str): The tenant ID used to fetch the button list.
        - role_id (str, optional): The role ID used to fetch the button list for a specific role. Defaults to None.
        - button_id_list (bool, optional): Whether to return a list of button IDs. Defaults to False.

        Returns:
        - dict: A dictionary containing the organized button data. If `button_id_list` is True, it includes a list of
         button IDs.
        """
        logger.info(f"Getting button data")

        # Fetch the button list based on tenant and role IDs
        button_list = self.get_button_list(tenant_id, role_id)
        logger.info(f"Retrieved button list with {len(button_list)} entries")

        # Initialize a dictionary to store resource IDs and their corresponding button information
        second_level = {}

        # Iterate through the button list to build the hierarchical structure
        for row in button_list:
            # Create a dictionary for child button information
            third_level = {
                "key": str(row["child_button_id"]),
                "value": str(row["child_button_id"]),
                "title": row["child_button_name"]
            }

            # If the resource ID is not already in the second-level dictionary, add it with its child button
            if row["resource_id"] not in second_level:
                second_level[row["resource_id"]] = {
                    "key": str(row["resource_id"]),
                    "value": str(row["resource_id"]),
                    "title": row["resource_name"],
                    "children": [third_level]
                }
            else:
                # If the resource ID exists, append the child button to the existing children list
                second_level[row["resource_id"]]["children"].append(third_level)

        # Initialize the button data dictionary
        button_data = {
            "key": "0",
            "value": "0",
            "title": "Button Permissions",
            "children": []
        }
        logger.info(f"Initialized button_data")

        # Append all child button information from the second-level dictionary to the button data's children list
        for _, child in second_level.items():
            button_data["children"].append(child)

        # Encapsulate the button data into a key-value pair
        button_data = {"button_data": button_data}

        # If required, construct and add the list of button IDs to the return data
        if button_id_list:
            button_id_list = [row["child_button_id"] for row in button_list]
            button_data.update({"button_id_list": button_id_list})

        logger.info(f"Constructed button")
        return button_data

    def build_nested_dict(self, menu_items):
        """
        Builds a nested dictionary structure from a list of menu items.

        This function takes a list of menu items, where each item is a dictionary containing
        'ResourceId', 'ParentId', and 'Type' keys. The goal is to construct a nested dictionary that
        represents the hierarchical relationship between the menu items.

        Parameters:
        - menu_items (list): A list of dictionaries, each representing a menu item.

        Returns:
        - list: A list of root menu items, each potentially containing a 'children' key with its sub-items.
        """
        # Create a mapping of items by their Id for quick access
        item_map = {item['ResourceId']: item for item in menu_items}

        # Initialize a list to hold root nodes (items without a parent or of type 'leaf')
        root_nodes = []

        # Iterate over all menu items to build the nested structure
        for item in menu_items:
            # If the item's ParentId equals its own Id or it is of type 'leaf', treat it as a root node
            if item['ParentId'] == item["ResourceId"] or item['Type'] == 'leaf':
                root_nodes.append(item)
            else:
                # Find the parent item using the item_map
                parent_item = item_map.get(item['ParentId'])
                if parent_item:
                    # If the parent does not have a 'children' key, create it and initialize as an empty list
                    if 'children' not in parent_item:
                        parent_item['children'] = []
                    # Append the current item to the parent's 'children' list
                    parent_item['children'].append(item)
        # Return the nested structure for all root nodes
        user_menu = [self.build_nested_resource(node) for node in root_nodes]
        # sort user_menu by resource_id
        user_menu.sort(key=lambda x: x['resource_id'])
        return user_menu

    def build_nested_resource(self, node):
        """
        Constructs a nested dictionary structure from the given node information.

        This function takes a dictionary containing node information and constructs a corresponding nested structure,
        which includes the node's path, metadata (such as icon and resource name), and its children (if any).

        Parameters:
        - node (dict): A dictionary containing node information, including keys like 'Path', 'Icon', 'ResourceName',
                       and possibly 'children', which is a list of child nodes.

        Returns:
        - nested_dict (dict): The constructed nested dictionary structure.
        """
        # Initialize the nested dictionary with path and metadata
        # Safely parse Meta JSON, with fallback to empty dict if parsing fails
        meta_str = node.get("Meta")
        meta = {}
        if meta_str:
            try:
                parsed_meta = json.loads(meta_str)
                # Ensure parsed_meta is a dictionary
                if isinstance(parsed_meta, dict):
                    meta = parsed_meta
                else:
                    logger.warning(f"Meta JSON is not a dict for ResourceId {node.get('ResourceId')}: {type(parsed_meta)}")
                    meta = {}
            except (json.JSONDecodeError, TypeError, ValueError) as e:
                logger.warning(f"Failed to parse Meta JSON for ResourceId {node.get('ResourceId')}: {meta_str}, error: {e}")
                meta = {}
        
        # Ensure meta is a dict before accessing
        if not isinstance(meta, dict):
            meta = {}
        
        nested_dict = {
            "resource_id": node.get("ResourceId"),
            "path": node.get('Path', ''),
            "component": node.get('Component', ''),
            "name": node.get('Name', ''),
            "meta": {
                "icon": node.get("Icon"),
                "title_en": meta.get("title_en", ""),
                "title": meta.get("title", ""),
                "isHide": meta.get("isHide", False)
            }
        }

        # Check if the node contains children and attempt to build the nested structure for each child
        if 'children' in node and node['children']:
            # Recursively call build_nested_resource to build the nested structure for each child node
            children = [self.build_nested_resource(child) for child in node['children']]
            # If children are successfully built, add them to the parent node's nested dictionary
            if children:
                nested_dict["children"] = children

        # Return the fully constructed nested dictionary
        return nested_dict

    def get_user_menu(self, tenant_id, user_id):
        """
        Retrieve the menu for a specific user.

        This function fetches the menu items that a user has access to based on their role within a tenant.

        Parameters:
        tenant_id (str): The ID of the tenant.
        user_id (str): The ID of the user.

        Returns:
        dict: A success response containing the user's menu data.
        """
        logger.info(f"Getting user menu")

        # Query the database to get UserEntity, RoleResourceRefEntity, and ResourceEntity
        # by joining tables based on role and resource relationships, filtered by tenant_id and user_id
        try:
            with self.conn.Session() as session:
                rows = session.query(UserEntity, RoleResourceRefEntity, ResourceEntity).join(
                    RoleResourceRefEntity, UserEntity.RoleId == RoleResourceRefEntity.RoleId).join(
                    ResourceEntity, RoleResourceRefEntity.ResourceId == ResourceEntity.ResourceId).filter(
                    UserEntity.TenantId == tenant_id, UserEntity.UserId == user_id,
                    ResourceEntity.TenantId == tenant_id, RoleResourceRefEntity.TenantId == tenant_id
                ).all()
                logger.info(f"Retrieved {len(rows)} rows for user menu")

                # Extract the resource objects from the query results and convert them into a list of dictionaries
                # Use column names to avoid SQLAlchemy internal state fields
                resource_list = []
                for row in rows:
                    logger.info(f'row111,{row}')
                    resource_entity = row[2]
                    resource_dict = {c.name: getattr(resource_entity, c.name) for c in resource_entity.__table__.columns}
                    resource_list.append(resource_dict)
                
                logger.debug(f"Extracted {len(resource_list)} resources for user menu")

                # Build a nested dictionary representing the menu structure from the resource list
                menu_list = self.build_nested_dict(resource_list) if resource_list else []
                logger.debug(f"Constructed menu list with {len(menu_list)} root items")

                # Return a success response containing the menu list
                return RespData().success(data=menu_list)
        except Exception as e:
            logger.error(f"Error retrieving user menu: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return RespData().fail("500", errorMessage=f"Error retrieving user menu: {e}")

    def create_user(self, tenant_id, user_name, email, password, role_id, login_id):
        """
        Create a new user.

        This function decrypts and re-encrypts the provided password using AES encryption,
        then inserts the user information into the database.

        Parameters:
        tenant_id (str): The tenant ID.
        user_name (str): The username.
        email (str): The user's email address.
        password (str): The encrypted user password from the frontend.
        role_id (str): The user role ID.
        login_id (str): The ID of the user performing the creation.

        Returns:
        If the insertion fails, returns the error message as a string.
        """
        logger.info(f"Creating user")

        # check if user exists
        conditions = [UserEntity.TenantId == tenant_id, UserEntity.Email == email]
        existing_user = self.conn.count(UserEntity, conditions)
        if existing_user > 0:
            logger.error(f"User already exists")
            return RespData().fail(errorCode="500", errorMessage=str("User already exists"))

        else:
            # Initialize AES utility for password decryption and encryption
            aes_util = aesUtil(key=AES_KEY, vue_key=VUE_AES_KEY)

            # Decrypt the password received from the frontend
            decrypted_password = aes_util.decrypt_frontend(cipher_text=password)

            # Re-encrypt the decrypted password for secure storage in the database
            encrypted_password = aes_util.encrypt_backend(plain_text=decrypted_password)

            # Generate user id
            generator = IDUtils(datacenter_id=1)
            user_id = generator.generate()
            # 获取安全配置，设置密码过期时间
            from services.security_config_service import SecurityConfigService
            from datetime import datetime, timedelta
            
            password_expiration_days = 90  # 默认值
            try:
                security_config_service = SecurityConfigService()
                config_result = security_config_service.get_security_config()
                if config_result.get('code') in ["200", 200]:
                    config_data = config_result.get('data', {})
                    password_expiration_days = config_data.get('passwordExpirationDays', 90)
                else:
                    logger.warning("无法获取安全配置，使用默认密码过期天数")
            except Exception as e:
                logger.warning(f"获取安全配置失败，使用默认密码过期天数: {str(e)}")
            
            password_expired_at = datetime.now() + timedelta(days=password_expiration_days)
            
            # Create a user entity with the provided details
            user_entity = UserEntity(
                TenantId=tenant_id,
                UserId=user_id,
                UserName=user_name,
                Email=email,
                Password=encrypted_password,
                RoleId=role_id,
                CreatedUserId=login_id,
                UpdatedUserId=login_id,
                CreatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
                UpdatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
                Status="1",
                Type="Atom",
                TryCount=0,
                PasswordExpiredAt=password_expired_at,
                LockedUntil=None
            )
            logger.debug(f"Created user entity")

            try:
                # Attempt to insert the user entity into the database
                self.conn.insert(user_entity)
                logger.info(f"Successfully inserted user")
                return RespData().success(data=[])
            except Exception as e:
                # Return the error message if an exception occurs during insertion
                logger.error(f"Failed to insert user: {str(e)}")
                return RespData().fail(errorCode="500", errorMessage=str(e))

    def update_user(self, tenant_id, user_id, user_name, email, role_id, login_id):
        """
        Update an existing user.

        This function updates the user information in the database based on the provided parameters.

        Parameters:
        tenant_id (str): The tenant ID.
        user_id (str): The ID of the user to update.
        user_name (str): The new username.
        email (str): The new email address.
        role_id (str): The new user role ID.
        login_id (str): The ID of the user performing the update.

        Returns:
        RespData: A response object containing the result of the update operation.
        """
        logger.info(f"Updating user")

        condition = [UserEntity.TenantId == tenant_id, UserEntity.UserId == user_id]
        update_dict = {
            "UserName": user_name,
            "Email": email,
            "RoleId": role_id
        }
        resp = self.update_info(
            condition=condition,
            data_model=UserEntity,
            update_dict=update_dict,
            login_id=login_id
        )
        logger.info(f"User updated successfully")
        return resp

    def disable_user(self, tenant_id, user_id, status, login_id):
        """
        Disable or enable a user.

        This function updates the status of a user in the database based on the provided parameters.

        Parameters:
        tenant_id (str): The tenant ID.
        user_id (str): The ID of the user to update.
        status (str): The new status of the user (e.g., "0" for disabled, "1" for enabled).
        login_id (str): The ID of the user performing the update.

        Returns:
        RespData: A response object containing the result of the update operation.
        """
        logger.info(f"Disabling/enabling user")

        disable_dict = {"Status": status}
        condition = [UserEntity.TenantId == tenant_id, UserEntity.UserId == user_id]
        resp = self.update_info(
            condition=condition,
            data_model=UserEntity,
            update_dict=disable_dict,
            login_id=login_id
        )
        logger.info(f"User Disable/Enable successfully")
        return resp

    def create_role(self, tenant_id, role_name, role_desc, login_id, resource_list, button_list):
        """
        Create a new role and associate it with resources and buttons.

        This function is responsible for generating a new role entity, inserting it into the database,
        and associating it with the specified resources and buttons. It first creates a `RoleEntity` instance,
        inserts it into the database, and then calls the `create_resources` method twice to associate
        the resources and buttons.

        Parameters:
        - tenant_id: The tenant ID to which the role belongs.
        - role_name: The name of the role for identification.
        - role_desc: A description of the role providing detailed information.
        - login_id: The user ID of the person creating and updating the role.
        - resource_list: A list of resources that will be associated with the role.
        - button_list: A list of buttons that will be associated with the role.

        Returns:
        No direct return value, but it creates a new role entity in the database and associates it with
        the specified resources and buttons.
        """
        logger.info(f"Creating role")

        # Create a new role entity
        generator = IDUtils(datacenter_id=2)
        role_id = generator.generate()
        logger.info(f"Generated role_id: {role_id}")

        new_role = RoleEntity(
            TenantId=tenant_id,
            RoleId=role_id,
            RoleName=role_name,
            RoleDesc=role_desc,
            CreatedUserId=login_id,
            UpdatedUserId=login_id,
            CreatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
            UpdatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
            IsDelete="0"
        )
        try:
            # Insert the new role entity into the database
            new_role = self.conn.insert(new_role)
            logger.info(f"Successfully inserted role")

            # Associate the new role with resources
            self.create_resources(tenant_id, new_role.RoleId, resource_list, RoleResourceRefEntity, "resource")
            logger.info(f"Associated resources")

            # Associate the new role with buttons
            self.create_resources(tenant_id, new_role.RoleId, button_list, RoleButtonRefEntity, "button")
            logger.info(f"Associated buttons")

            return RespData().success(data=[])
        except Exception as e:
            logger.error(f"Failed to create role: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=str(e))

    def delete_role(self, tenant_id, role_id, login_id):
        """
        Delete role information and its associated resource and button references.

        This function marks the role as deleted based on the provided tenant ID and role ID.
        It also removes all resource and button references associated with the role.

        Parameters:
        - tenant_id (str): The tenant ID to identify the tenant the role belongs to.
        - role_id (str): The role ID to identify the role to be deleted.

        Returns:
        - RespData: A response object containing the result of the deletion operation.
        """
        logger.info(f"Deleting role")

        # Mark the role as deleted
        del_dict = {"IsDelete": "1"}
        condition = [RoleEntity.TenantId == tenant_id, RoleEntity.RoleId == role_id]
        try:
            logger.info("Check if the role is assigned to any user")
            role_assigned = self.conn.filter(
                UserEntity, filters=[UserEntity.TenantId == tenant_id, UserEntity.RoleId == role_id]
            )
            if len(role_assigned) > 0:
                logger.warning(f"Role with role_id: {role_id} is assigned to a user, cannot delete")
                return RespData().fail(errorCode="403", errorMessage="Unable to delete: The role is assigned to a user")

            self.update_info(
                condition=condition,
                data_model=RoleEntity,
                update_dict=del_dict,
                login_id=login_id
            )

            # Delete resource references associated with the role
            condition = [RoleResourceRefEntity.RoleId == role_id]
            delete_resource = self.conn.filter(model=RoleResourceRefEntity, filters=condition)
            for row in delete_resource:
                self.conn.delete(row)
                logger.info(f"Deleted resource associated with role")

            # Delete button references associated with the role
            condition = [RoleButtonRefEntity.RoleId == role_id]
            delete_button = self.conn.filter(model=RoleButtonRefEntity, filters=condition)
            for row in delete_button:
                self.conn.delete(row)
                logger.info(f"Deleted button associated with role")

            logger.info(f"Successfully deleted role and resources")
            return RespData().success(data=[])
        except Exception as e:
            logger.error(f"Failed to delete role with role_id: {role_id}: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=str(e))

    def generate_resource_list_diff(self, existing_resource, resource_list, resource_type):
        """
        Generate the difference between existing resources and a new resource list based on the resource type.

        This function compares the existing resources with a new list of resources to determine which resources
        need to be added or deleted.

        Parameters:
        - existing_resource: List of existing resource objects.
        - resource_list: List of new resource IDs.
        - resource_type: String indicating the type of resource ("resource" or other types).

        Returns:
        - adding_list: List of resource IDs that need to be added.
        - deletion_list: List of resource IDs that need to be deleted.
        """

        # Create a list of existing resource IDs based on the resource type
        if resource_type == "resource":
            existing_resource_list = [str(row.ResourceId) for row in existing_resource]
        else:
            existing_resource_list = [str(row.ButtonId) for row in existing_resource]

        # Identify resource IDs that are in the new list but not in the existing list (to be added)
        adding_list = [resource_id for resource_id in resource_list if resource_id not in existing_resource_list]

        # Identify resource IDs that are in the existing list but not in the new list (to be deleted)
        deletion_list = [resource_id for resource_id in existing_resource_list if resource_id not in resource_list]

        # Return the lists of resources to be added and deleted
        return adding_list, deletion_list

    def create_resources(self, tenant_id, role_id, resource_list, input_model, resource_type="resource"):
        """
        Create resource records based on the specified resource type.

        This function creates a new record in the database for each resource ID in the provided list.
        It determines which field to use as the resource identifier based on the resource type and
        constructs a data dictionary for each resource. Finally, it creates a new resource object
        using this data and inserts it into the database.

        Parameters:
        - tenant_id (int): The tenant ID to which the resources belong.
        - role_id (int): The role ID to which the resources belong.
        - resource_list (list): A list of resource IDs to be created.
        - input_model: The model class used to create resource objects.
        - resource_type (str): The type of resource, default is "resource". If "resource", the ID column is "ResourceId"
          otherwise, it is "ButtonId".

        Returns:
        None.
        """
        logger.info(f"Creating resources")

        # Determine the ID column based on the resource type
        if resource_type == "resource":
            id_col = "ResourceId"
        else:
            id_col = "ButtonId"

        # Iterate over the resource list and insert a new record for each resource
        for resource_id in resource_list:
            # Prepare the data dictionary for the resource
            data = {
                "TenantId": tenant_id,
                "RoleId": role_id, id_col: resource_id,
                "CreatedAt": DateUtils.new_to_yyyy_mm_ddhhmmss()
            }
            # Create a new resource object using the data dictionary
            new_resource = input_model(**data)
            # Insert the new resource object into the database
            self.conn.insert(new_resource)
            logger.info(f"Successfully inserted")

    def delete_resource(self, existing_resource, deletion_list, resource_type="resource"):
        """
        Deletes specified resources or buttons from the existing resources.

        This function iterates through each item in the existing resources, identifies resources or buttons
        that need to be deleted based on the resource type and deletion list, and deletes them from the database.

        Parameters:
        - existing_resource: A list of existing resources or buttons, represented as objects.
        - deletion_list: A list containing the IDs of the resources or buttons to be deleted.
        - resource_type: Specifies the type of resource to delete, default is "resource". If set to "button",
                         it will delete buttons instead.
        """
        logger.info(f"Deleting resources")

        for row in existing_resource:
            # Determine the attribute to use as the resource identifier based on the resource type
            if resource_type == "resource":
                resource_id = row.ResourceId
            else:
                resource_id = row.ButtonId

            # If the current resource ID is in the deletion list, delete the resource
            if str(resource_id) in deletion_list:
                self.conn.delete(row)
                logger.info(f"Successfully deleted resource")

    def update_resource(self, tenant_id, role_id, resource_list, input_model, resource_type):
        """
        Update resource information.

        This function compares the existing resources with the provided resource list to determine
        which resources need to be added and deleted. It then performs the necessary addition and
        deletion operations to ensure that the resource data is consistent with the input model and resource list.

        Parameters:
        - tenant_id: Tenant ID used to identify a specific tenant.
        - role_id: Role ID used to identify a specific role.
        - resource_list: List of resources that need to be updated in the system.
        - input_model: Input model containing the current resource information model in the system.
        - resource_type: Specifies the type of resources to operate on.

        Returns: None
        """
        logger.info(f"Updating resources")

        # Query existing resources based on tenant ID and role ID
        condition = [input_model.TenantId == tenant_id, input_model.RoleId == role_id]
        existing_resource = self.conn.filter(model=input_model, filters=condition)

        # Generate lists of resources to add and delete
        adding_list, deletion_list = self.generate_resource_list_diff(existing_resource, resource_list, resource_type)

        # Create new resources
        if adding_list:
            logger.info(f"Creating {len(adding_list)} new resources")
            self.create_resources(tenant_id, role_id, adding_list, input_model, resource_type)
            logger.info(f"Successfully created {len(adding_list)} new resources")
        else:
            logger.debug("No new resources to create")

        # Delete old resources
        if deletion_list:
            logger.info(f"Deleting {len(deletion_list)} old resources")
            self.delete_resource(existing_resource, deletion_list, resource_type)
            logger.info(f"Successfully deleted {len(deletion_list)} old resources")
        else:
            logger.debug("No old resources to delete")

    def update_role(self, tenant_id, role_id, role_name, role_desc, login_id, resource_list, button_list):
        """
        Update the role information and its associated resources and button permissions.

        Parameters:
        - tenant_id: The tenant ID to identify the tenant the role belongs to.
        - role_id: The role ID to identify the specific role to be updated.
        - role_name: The new name for the role.
        - role_desc: The new description for the role.
        - login_id: The ID of the user performing the update, used for logging purposes.
        - resource_list: List of resources associated with the role, used to update resource permissions.
        - button_list: List of buttons associated with the role, used to update button permissions.

        Returns:
        - On success, returns a success response object with no specific data.
        - On failure, returns a failure response object containing an error code and error message.
        """
        logger.info(f"Updating role")

        # Query the role entity based on tenant ID and role ID
        condition = [RoleEntity.TenantId == tenant_id, RoleEntity.RoleId == role_id]
        role = self.conn.filter(model=RoleEntity, filters=condition)[0]
        # Update the role's name, description, and last updated user ID
        role.RoleName = role_name
        role.RoleDesc = role_desc
        role.UpdatedUserId = login_id
        role.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()

        try:
            # Update the role entity information
            self.conn.update(role)
            logger.info(f"Successfully updated role with role_id: {role_id}")

            # Update the associated resources and button permissions for the role
            self.update_resource(tenant_id, role_id, resource_list, RoleResourceRefEntity, "resource")
            logger.info(f"Updated resources for role")

            self.update_resource(tenant_id, role_id, button_list, RoleButtonRefEntity, "button")
            logger.info(f"Updated buttons for role")

            # Return a success response
            return RespData().success(data=[])

        except Exception as e:
            # Catch any exceptions and return a failure response with error details
            logger.error(f"Failed to update role with role_id: {role_id}. Error: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=str(e))

    def update_timezone(self, tenant_id, timezone):
        """
        Update the timezone for a specific tenant.

        This function updates the timezone information for a tenant identified by the tenant_id.

        Parameters:
        - tenant_id (str): The unique identifier of the tenant whose timezone is to be updated.
        - timezone (str): The new timezone to be set for the tenant.

        Returns:
        - RespData: A response object indicating the result of the operation. If successful, it contains an empty list.
                    If an error occurs, it contains an error code and message.
        """
        logger.info(f'update_timezone in service {tenant_id} {timezone}')
        condition = [TenantEntity.TenantId == tenant_id]
        try:
            # Retrieve the tenant entity based on the tenant_id
            tenant = self.conn.get_unique(TenantEntity, condition)

            # Update the tenant's timezone and the last updated timestamp
            tenant.TimeZone = timezone
            tenant.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()

            # Save the updated tenant entity to the database
            self.conn.update(tenant)

            # Return a success response
            return RespData().success([])
        except Exception as e:
            # Log the error and return a failure response with the error details
            logger.error(f'update_timezone in service {tenant_id} {timezone} {str(e)}')
            return RespData().fail(errorCode="500", errorMessage=str(e))

    def update_password(self, tenant_id, user_id, old_password, new_password, email=None):
        """
        Update the user's password.

        This function validates the old password provided by the user and, if correct, updates it to the new password.
        The passwords are encrypted and decrypted using AES for secure transmission and storage.
        
        Also validates the new password against security policies and updates password expiration time.

        Parameters:
        - tenant_id (str): The ID of the tenant to which the user belongs.
        - user_id (str): The ID of the user whose password is to be updated (optional if email is provided).
        - old_password (str): The old password provided by the user for validation.
        - new_password (str): The new password provided by the user for updating.
        - email (str): The email of the user (optional, used when user_id is not available).

        Returns:
        - RespData: A response object indicating the success or failure of the operation.
        """
        from datetime import datetime, timedelta
        import re
        from services.security_config_service import SecurityConfigService
        
        # Initialize AES utility for password encryption and decryption
        aes_util = aesUtil(key=AES_KEY, vue_key=VUE_AES_KEY)

        # Define the condition to query the user
        # 优先使用 user_id，如果没有则使用 email
        if user_id:
            condition = [UserEntity.TenantId == tenant_id, UserEntity.UserId == user_id]
        elif email:
            condition = [UserEntity.TenantId == tenant_id, UserEntity.Email == email, UserEntity.Status == 1]
        else:
            return RespData().fail(errorCode="400", errorMessage="必须提供 user_id 或 email")
        
        try:
            # Retrieve the user entity based on the condition
            user = self.conn.get_unique(UserEntity, condition)
            
            if not user:
                return RespData().fail(errorCode="404", errorMessage="用户不存在")
            
            # 检查账户是否被锁定
            now = datetime.now()
            if user.LockedUntil and user.LockedUntil > now:
                remaining_minutes = int((user.LockedUntil - now).total_seconds() / 60)
                logger.warning(f"账户被锁定，无法修改密码，剩余时间: {remaining_minutes} 分钟")
                return RespData().fail(errorCode="400", errorMessage=f"账户已被锁定，无法修改密码，请在 {remaining_minutes} 分钟后重试")
            
            # 获取安全配置
            security_config_service = SecurityConfigService()
            config_result = security_config_service.get_security_config()
            logger.info(f"config_result: {config_result}")
            if config_result.get('code') not in ["200", 200]:
                logger.warning("无法获取安全配置，使用默认值")
                min_password_length = 8
                require_uppercase = True
                require_lowercase = True
                require_numbers = True
                require_special_chars = True
                password_expiration_days = 90
            else:
                config_data = config_result.get('data', {})
                min_password_length = config_data.get('minPasswordLength', 8)
                require_uppercase = config_data.get('requireUppercase', True)
                require_lowercase = config_data.get('requireLowercase', True)
                require_numbers = config_data.get('requireNumbers', True)
                require_special_chars = config_data.get('requireSpecialChars', True)
                password_expiration_days = config_data.get('passwordExpirationDays', 90)

            # Validate the old password by decrypting and comparing it with the stored password
            frontend_password = aes_util.decrypt_frontend(cipher_text=old_password)
            backend_password = aes_util.decrypt_backend(cipher_text=user.Password)
            if frontend_password != backend_password:
                return RespData().fail(errorCode="480", errorMessage="原密码不正确")

            # Decrypt the new password for validation
            decrypted_new_password = aes_util.decrypt_frontend(cipher_text=new_password)
            
            # 验证新密码是否符合安全策略
            password_errors = []
            
            # 检查最小长度
            if len(decrypted_new_password) < min_password_length:
                password_errors.append(f"密码长度至少需要 {min_password_length} 个字符")
            
            # 检查是否包含大写字母
            if require_uppercase and not re.search(r'[A-Z]', decrypted_new_password):
                password_errors.append("密码必须包含至少一个大写字母")
            
            # 检查是否包含小写字母
            if require_lowercase and not re.search(r'[a-z]', decrypted_new_password):
                password_errors.append("密码必须包含至少一个小写字母")
            
            # 检查是否包含数字
            if require_numbers and not re.search(r'[0-9]', decrypted_new_password):
                password_errors.append("密码必须包含至少一个数字")
            
            # 检查是否包含特殊字符
            if require_special_chars and not re.search(r'[!@#$%^&*(),.?":{}|<>]', decrypted_new_password):
                password_errors.append("密码必须包含至少一个特殊字符")
            
            # 如果密码不符合要求，返回错误
            if password_errors:
                error_message = "新密码不符合安全策略要求：\n" + "\n".join(password_errors)
                logger.warning(f"密码不符合安全策略: {error_message}")
                return RespData().fail(errorCode="480", errorMessage=error_message)
            
            # 检查新密码是否与旧密码相同
            if decrypted_new_password == frontend_password:
                return RespData().fail(errorCode="480", errorMessage="新密码不能与旧密码相同")

            # Encrypt the new password for storage
            encrypted_password = aes_util.encrypt_backend(plain_text=decrypted_new_password)

            # Update the user's password and related fields
            user.Password = encrypted_password
            user.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
            user.UpdatedUserId = user.UserId  # 使用查询到的用户的 UserId
            
            # 更新密码过期时间（根据安全配置重新计算）
            password_expired_at = now + timedelta(days=password_expiration_days)
            user.PasswordExpiredAt = password_expired_at
            logger.info(f"更新密码过期时间: {password_expired_at}")
            
            # 重置登录尝试次数和锁定状态（修改密码后清除锁定）
            user.TryCount = 0
            user.LockedUntil = None
            logger.info(f"重置登录尝试次数和锁定状态")
            
            self.conn.update(user)

            logger.info(f"密码修改成功: tenantId={tenant_id}, userId={user.UserId}, email={email or 'N/A'}")
            return RespData().success([])
        except Exception as e:
            logger.error(f'change password in service {tenant_id} user_id={user_id} email={email} {str(e)}')
            return RespData().fail(errorCode="500", errorMessage=str(e))

    def get_tenant_info(self, tenant_id, condition, page_num=1, page_size=1):
        """
        获取租户信息
        """
        try:
            rows = self.conn.filter_paged(TenantEntity, page_num, page_size, filters=condition)

            if not rows:
                return RespData().fail(errorCode=404, errorMessage="当前Tenant信息不存在")

            # 转换为字典格式
            tenant_data = rows[0]
            response_data = {
                "Id": tenant_data.Id,
                "TenantId": tenant_data.TenantId,
                "RegisterEmail": tenant_data.RegisterEmail,
                "CompanyName": tenant_data.CompanyName,
                "CompanyDesc": tenant_data.CompanyDesc,
                "CompanyLogo": tenant_data.CompanyLogo,
                "CompanyAddress": tenant_data.CompanyAddress,
                "CompanyWebsite": tenant_data.CompanyWebsite,
                "CkDb": tenant_data.CkDb,
                "Domain": tenant_data.Domain,
                "CreatedAt": tenant_data.CreatedAt.isoformat() if tenant_data.CreatedAt else None,
                "UpdatedAt": tenant_data.UpdatedAt.isoformat() if tenant_data.UpdatedAt else None,
                "Status": tenant_data.Status,
                "IsDelete": tenant_data.IsDelete,
                "TimeZone": tenant_data.TimeZone,
                "IsWechatAPISubscription": tenant_data.IsWechatAPISubscription,
                "IsWechatAPIOfficial": tenant_data.IsWechatAPIOfficial
            }

            resp = RespData().success(data=response_data)
            resp["totalCount"] = 1
            return resp

        except Exception as e:
            logger.error(f"获取租户信息失败: {e}")
            return RespData().fail(errorCode=500, errorMessage=f"获取Tenant信息失败: {str(e)}")

    def update_tenant_field(self, condition, field_name, field_value):
        """
        更新租户表指定字段的值
        """
        try:
            tenant = self.conn.get_unique(TenantEntity, condition)

            if not tenant:
                logger.warning("未找到对应的Tenant记录")
                return RespData().fail(errorCode=404, errorMessage="Tenant不存在")

            setattr(tenant, field_name, field_value)
            tenant.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
            self.conn.update(tenant)

            logger.info(f"成功更新字段 {field_name} 为 {field_value}")
            return RespData().success([])  # 直接返回 RespData

        except Exception as e:
            logger.error(f"更新字段失败: {e}")
            return RespData().fail(errorCode=500, errorMessage=f"更新失败: {str(e)}")
