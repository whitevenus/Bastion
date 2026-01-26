/**
 * 动态路由工具函数
 * 根据后端返回的菜单数据动态注册路由
 */

/**
 * 组件路径映射 - 将组件路径字符串转换为动态 import
 * @param {string} componentPath - 组件路径（相对于 src/views/）
 * @returns {Function} - 返回动态 import 函数
 */
function loadComponent(componentPath) {
  if (!componentPath) {
    // 有子路由的父节点，使用 router-view 容器
    return { render: (h) => h("router-view") };
  }
  
  // 移除可能的 ./views/ 前缀和 views/ 前缀
  let cleanPath = componentPath.replace(/^\.\/views\//, '').replace(/^views\//, '');
  
  // 确保路径不以 / 开头
  cleanPath = cleanPath.replace(/^\//, '');
  
  // 动态加载组件
  return () => import(`@/views/${cleanPath}`);
}

/**
 * 将后端菜单数据转换为 Vue Router 路由配置
 * @param {Array} menuData - 后端返回的菜单数据
 * @returns {Array} - Vue Router 路由配置数组
 */
export function generateRoutes(menuData) {
  if (!menuData || !Array.isArray(menuData)) {
    return [];
  }

  const routes = menuData.map((item) => {
    // 跳过无效的菜单项
    if (!item || !item.path) {
      return null;
    }
    
    const meta = item.meta || {};
    const route = {
      path: item.path,
      // name 如果是 null，使用 path 作为 name（去除特殊字符）
      name: item.name || item.path.replace(/\//g, '_').replace(/^_/, '') || undefined,
      meta: {
        ...meta,
        // 确保权限相关字段存在
        requireAuth: meta.requireAuth !== false,
        authority: meta.authority || [],
        permissions: meta.permissions || [],
        roles: meta.roles || [],
      },
      // 根据是否有子路由决定组件
      component: item.children && item.children.length > 0 
        ? loadComponent(null) // 有子路由，使用 router-view
        : loadComponent(item.component), // 无子路由，加载具体组件
    };

    // 如果有重定向路径
    if (item.redirect) {
      route.redirect = item.redirect;
    }

    // 如果有子路由，递归处理
    if (item.children && item.children.length > 0) {
      route.children = generateRoutes(item.children);
    }

    // 如果设置了隐藏菜单
    if ((meta.isHide) || item.hideInMenu) {
      route.hideInMenu = true;
    }

    return route;
  }).filter(route => route !== null); // 过滤掉 null 值
  
  return routes;
}

/**
 * 动态注册路由
 * @param {Object} router - Vue Router 实例
 * @param {Array} menuData - 后端返回的菜单数据
 */
export function addDynamicRoutes(router, menuData) {
  const routes = generateRoutes(menuData);
  
  if (routes.length === 0) {
    return;
  }
  
  // Vue Router 3.x 使用 addRoutes 方法
  // 参考代码的做法：直接添加路由到根路由的 children
  // 找到根路由 '/' 的 children 数组
  const rootRoute = router.options.routes.find(route => route.path === '/');
  
  if (rootRoute) {
    // 确保 children 数组存在
    if (!rootRoute.children) {
      rootRoute.children = [];
    }
    
    // 检查是否已经添加过这些路由（避免重复添加）
    const existingPaths = rootRoute.children.map(r => r.path);
    const newRoutes = routes.filter(route => !existingPaths.includes(route.path));
    
    if (newRoutes.length > 0) {
      // 将新路由添加到根路由的 children 中
      rootRoute.children.push(...newRoutes);
      
      // 兼容 Vue Router 3.x 和 4.x
      if (typeof router.addRoute === 'function') {
        // Vue Router 4.x - 将路由添加到根路由下
        const rootRouteName = rootRoute.name || 'RootLayout';
        newRoutes.forEach(route => {
          router.addRoute(rootRouteName, route);
        });
      } else if (typeof router.addRoutes === 'function') {
        // Vue Router 3.x - 已修改 router.options.routes，路由将在下次匹配时生效
      }
    }
  } else {
    console.error("[路由] ❌ 未找到根路由 '/'");
  }
}

/**
 * 从 localStorage 获取菜单数据并注册路由
 * @param {Object} router - Vue Router 实例
 * @param {Array} menuData - 可选的菜单数据（如果不提供则从 localStorage 读取）
 * @returns {Array} - 返回菜单数据
 */
export function loadAndRegisterRoutes(router, menuData = null) {
  try {
    // 如果提供了菜单数据，直接使用；否则从 localStorage 读取
    if (!menuData) {
      const menuStr = localStorage.getItem("menu");
      if (!menuStr || menuStr === "undefined" || menuStr === "null") {
        return [];
      }
      menuData = JSON.parse(menuStr);
    }

    if (menuData && menuData.length > 0) {
      addDynamicRoutes(router, menuData);
      return menuData;
    }
    return [];
  } catch (error) {
    console.error("[路由] ❌ 加载菜单数据失败:", error);
    return [];
  }
}
