/**
 * 获取当前用户角色列表
 * @returns {Array} 角色列表
 */
export function getCurrentAuthority() {
  try {
    const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}');
    return userInfo.roles || [];
  } catch (e) {
    return [];
  }
}

/**
 * 获取当前用户权限列表
 * @returns {Array} 权限列表
 */
export function getCurrentPermissions() {
  try {
    const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}');
    return userInfo.permissions || [];
  } catch (e) {
    return [];
  }
}

/**
 * 根据角色获取权限列表（如果后端返回了权限，直接使用；否则需要调用API获取）
 * @param {Array} roles 角色列表
 * @returns {Array} 权限列表
 */
function getPermissionsByRoles(roles) {
  // 如果后端已经在userInfo中返回了权限，直接使用
  const permissions = getCurrentPermissions();
  if (permissions && permissions.length > 0) {
    return permissions;
  }
  
  // 否则，从localStorage获取角色对应的权限
  // 注意：这里需要后端在登录时返回用户的所有权限，存储到userInfo中
  // 或者前端维护一个角色-权限映射表
  return [];
}

/**
 * 检查用户是否有指定权限
 * @param {String} permission 权限编码，如 'user:create'
 * @returns {Boolean} 是否有权限
 */
export function hasPermission(permission) {
  if (!permission) return true;
  
  const roles = getCurrentAuthority();
  const permissions = getPermissionsByRoles(roles);
  
  // 如果权限列表为空，向后兼容：检查是否为admin角色
  if (permissions.length === 0) {
    return roles.includes('admin');
  }
  
  return permissions.includes(permission);
}

/**
 * 检查用户是否有任意一个权限
 * @param {Array} permissionList 权限编码列表
 * @returns {Boolean} 是否有任意一个权限
 */
export function hasAnyPermission(permissionList) {
  if (!permissionList || permissionList.length === 0) return true;
  return permissionList.some(p => hasPermission(p));
}

/**
 * 检查用户是否有所有权限
 * @param {Array} permissionList 权限编码列表
 * @returns {Boolean} 是否有所有权限
 */
export function hasAllPermissions(permissionList) {
  if (!permissionList || permissionList.length === 0) return true;
  return permissionList.every(p => hasPermission(p));
}

/**
 * 检查用户是否有指定角色
 * @param {String|Array} roles 角色名称或角色列表
 * @returns {Boolean} 是否有角色
 */
export function hasRole(roles) {
  const currentRoles = getCurrentAuthority();
  if (Array.isArray(roles)) {
    return roles.some(role => currentRoles.includes(role));
  }
  return currentRoles.includes(roles);
}

/**
 * 检查权限（向后兼容）
 * @param {Array} authority 权限列表
 * @returns {Boolean}
 */
export function check(authority) {
  const current = getCurrentAuthority();
  return current.some(item => authority.includes(item));
}

/**
 * 检查是否已登录
 * @returns {Boolean}
 */
export function isLogin() {
  // 向后兼容：检查userName是否存在
  const userName = localStorage.getItem("userName");
  if (userName && userName !== "" && userName !== "null") {
    return true;
  }
  
  // 如果userName不存在，检查角色列表
  const current = getCurrentAuthority();
  return current && current.length > 0 && current[0] !== "guest";
}

/**
 * 字符串转日期（向后兼容）
 * @param {String} str 日期字符串
 * @returns {Date}
 */
export function string2Date(str) {
  return new Date(str);
}
