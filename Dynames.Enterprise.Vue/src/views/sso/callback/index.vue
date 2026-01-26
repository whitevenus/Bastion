<template>
</template>

<script>

import loginService from '@/interface/pages/Login/login';
import { registerDynamicRoutes } from "@/router";

export default {
  name: 'Home',

  created() {
    // 组件创建后立即清理本地缓存并尝试登录
    localStorage.clear();
    this.signIn();
  },

  methods: {
    async signIn() {
      console.log('🚀 ~ signIn ~ this.$route.query:', this.$route.query);

      try {
        // 与原逻辑保持一致：把 this 作为上下文传给 loginService
        const resp = await loginService.demoLogin(this, {
          params: this.$route.query,
        });

        console.log('🚀 ~ signIn ~ resp:', resp);

        var res = resp.data;
        if (res.code == "200") {
          console.log('🚀 ~ signIn ~ res:', res);
          this.initInfo(res.data);
        } else {
          this.$message.error(res.message, 3);
        }



      } catch (err) {
        // 接口异常时也跳 403
        console.error('demoLogin error:', err);
        this.$router.push({ path: '/403' });
      }
    },
    initInfo(data) {
      localStorage.setItem("userName", data.user_name);
      localStorage.setItem("userId", data.user_id);
      localStorage.setItem("tenantId", data.tenant_id);
      localStorage.setItem("token", data.token);
      localStorage.setItem("time_zone", data.time_zone);
      localStorage.setItem("userType", data.type); // Microsoft or Atom
      loginService
        .getUserMenu(this, {
          params: {
            tenantId: data.tenant_id,
            userId: data.user_id,
          },
        })
        .then((menuRes) => {
          const menu = menuRes.data;
          localStorage.setItem("menu", JSON.stringify(menu.data));
          // 注册动态路由
          if (menu.data && menu.data.length) {
            registerDynamicRoutes(menu.data);
            // 使用 $nextTick 确保路由注册完成后再跳转
            this.$nextTick(() => {
              this.$router.push("/strategy/mgmt/mgmtStrategy");
            });
          } else {
            this.$router.push("/empty");
          }
          this.$message.success("login success!", 1);
        });
    }
  },
};
</script>

<style scoped>
/* 按需添加样式 */
</style>
