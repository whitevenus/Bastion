import Vue from "vue";
import Router from "vue-router";
import NProgress from "nprogress";
import "nprogress/nprogress.css";
import NotFound from "./views/404";
import Forbidden from "./views/403";
import unSubscription from "./views/unSubscription";
import Empty from "./views/empty";
import login from "./views/login/login";
import loginRedirect from "./views/login/LoginRedirect";
import { getCurrentAuthority, hasAnyPermission, hasRole, isLogin } from "./utils/auth";
import { loadAndRegisterRoutes } from "./utils/dynamicRoutes";
Vue.use(Router);

//解决重复点击菜单栏控制台报错
const originalPush = Router.prototype.push;
Router.prototype.push = function push(location) {
  return originalPush.call(this, location).catch((err) => err);
};
const originalReplace = Router.prototype.replace;
Router.prototype.replace = function replace(location) {
  return originalReplace.call(this, location).catch((err) => err);
};

let toPath = "/";
// 标记是否已注册动态路由
let dynamicRoutesRegistered = false;

const router = new Router({
  mode: "hash",
  base: process.env.BASE_URL,

  routes: [
    {
      path: "/",
      name: "RootLayout", // 添加 name，用于动态添加子路由
      meta: { authority: ["user", "admin"], requireAuth: true },
      component: () => import("./layouts/BasicLayout"),
      redirect: "/audience/userGroupList",
      children: [
        {
          path: "/empty",
          name: "empty",
          hideInMenu: true,
          component: Empty,
        },
        {
          path: "/noAuthority",
          name: "noAuthority",
          hideInMenu: true,
          component: () => import("./views/login/NoAuthority"),
        },
        {
          path: "/unsubscription",
          name: "unsubscription",
          hideInMenu: true,
          component: unSubscription,
        },
        // 动态路由将在这里注册
      ],
    },
    {
      // path: "/bdslogin",
      path: "/login",
      name: "login",
      hideInMenu: true,
      component: login,
      // component: () =>
      //     import(/* webpackChunkName: "dashboard" */ "./views/User/SignIn")
    },
    {
      // path: "/bdslogin",
      path: "/login_redirect",
      name: "login_redirect",
      hideInMenu: true,
      component: loginRedirect,
      // component: () =>
      //     import(/* webpackChunkName: "dashboard" */ "./views/User/SignIn")
    },
    {
      // path: "/bdslogin",
      path: "/sso/callback",
      name: "sso",
      hideInMenu: true,
      component: () => import("./views/sso/callback/index.vue"),
      // component: () =>
      //     import(/* webpackChunkName: "dashboard" */ "./views/User/SignIn")
    },
    {
      path: "/403",
      name: "403",
      hideInMenu: true,
      component: Forbidden,
    },
    {
      path: "*",
      name: "404",
      hideInMenu: true,
      component: NotFound,
    },
  ],
});

router.beforeEach((to, from, next) => {
  if (to.path !== from.path) {
    NProgress.start();
  }

  // 无需登录的页面
  if (
    to.path === "/login" ||
    to.path === "/login_redirect" ||
    to.path === "/unsubscription" ||
    to.path === "/sso/callback"
  ) {
    next();
    NProgress.done();
    return;
  }

  // 检查登录状态
  const userName = localStorage.getItem("userName");
  if (
    !userName ||
    userName === "" ||
    userName === "null" ||
    !isLogin()
  ) {
    next("/login");
    NProgress.done();
    return;
  }

  // 如果动态路由还未注册，尝试注册
  if (!dynamicRoutesRegistered) {
    const menuData = loadAndRegisterRoutes(router);

    if (menuData && menuData.length > 0) {
      dynamicRoutesRegistered = true;
      // 重新跳转到目标路由，确保路由已注册
      next({ path: to.path, query: to.query, params: to.params, replace: true });
      return;
    } else {
      // 如果没有菜单数据，跳转到未订阅页面
      console.error("[路由] ❌ 没有菜单数据，跳转到未订阅页面");
      next("/unsubscription");
      NProgress.done();
      return;
    }
  }

  // 检查路由是否存在
  const matched = router.getMatchedComponents(to.path);

  // 获取匹配的路由记录，用于获取完整的 meta 信息
  const matchedRoutes = router.resolve(to.path).route.matched;

  // 如果路由不存在，可能是动态路由未正确注册
  if (matched.length === 0 && to.path !== "/" && !to.path.startsWith("/403") && !to.path.startsWith("/404")) {
    // 重置标志，重新加载
    dynamicRoutesRegistered = false;
    const menuData = loadAndRegisterRoutes(router);
    if (menuData && menuData.length > 0) {
      dynamicRoutesRegistered = true;
      next({ path: to.path, query: to.query, params: to.params, replace: true });
      return;
    } else {
      // 如果重新加载后路由还是不存在，跳转到404
      console.warn("[路由] ⚠️ 路由不存在:", to.path);
      next("/404");
      NProgress.done();
      return;
    }
  }

  // 获取目标路由的完整 meta（从匹配的路由记录中）
  // 只取最后一个匹配的路由（实际的路由，不是父路由）
  const targetRoute = matchedRoutes[matchedRoutes.length - 1];
  const targetMeta = targetRoute ? targetRoute.meta : {};

  // 如果匹配的路由只有根路由，说明目标路由不存在
  if (matchedRoutes.length === 1 && matchedRoutes[0].path === "/") {
    console.warn("[路由] ⚠️ 路由不存在，只匹配到根路由:", to.path);
    next("/404");
    NProgress.done();
    return;
  }

  // 使用从匹配路由记录中获取的 meta（更准确）
  const routeMeta = targetMeta || to.meta || {};

  // 权限检查
  if (routeMeta.permissions && routeMeta.permissions.length > 0) {
    if (!hasAnyPermission(routeMeta.permissions)) {
      next("/403"); // 无权限页面
      NProgress.done();
      return;
    }
  }

  // 角色检查
  if (routeMeta.roles && routeMeta.roles.length > 0) {
    if (!hasRole(routeMeta.roles)) {
      next("/403"); // 无权限页面
      NProgress.done();
      return;
    }
  }

  // 原有的authority检查（向后兼容）
  if (routeMeta.authority && routeMeta.authority.length > 0) {
    const currentRoles = getCurrentAuthority();
    if (!routeMeta.authority.some(role => currentRoles.includes(role))) {
      next("/403");
      NProgress.done();
      return;
    }
  }

  // 正常跳转
  if (to.path === "/") {
    next(toPath);
  } else {
    next();
  }

  NProgress.done();
});

router.afterEach(() => {
  NProgress.done();
});

async function dataListener(data) {
  toPath = data.path;
  await router.replace(data.path);
}

//在子应用中通过 window.__MICRO_APP_ENVIRONMENT__ 判断是否在微前端环境中。
if (window.__MICRO_APP_ENVIRONMENT__) {
  // 监听基座下发的数据变化
  window.microApp.addDataListener(dataListener, true);
}

// 导出函数用于外部注册动态路由
export function registerDynamicRoutes(menuData) {
  if (menuData && menuData.length > 0) {
    if (!dynamicRoutesRegistered) {
      loadAndRegisterRoutes(router, menuData);
      dynamicRoutesRegistered = true;
    }
  }
}

// 重置动态路由注册状态（用于登出后重新登录）
export function resetDynamicRoutes() {
  dynamicRoutesRegistered = false;
}

export default router;
