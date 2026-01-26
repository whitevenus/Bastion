<template>
  <div v-loading="loading" class="authorize"></div>
</template>
<script>
import loginService from "@/interface/pages/Login/login";
import { registerDynamicRoutes } from "@/router";

export default {
  data() {
    return {
      loading: true,
    };
  },
  mounted() {
    this.singleSignOn();
  },
  methods: {
    singleSignOn() {
      console.log("singleSignOn");
      const idToken = localStorage.getItem("idToken");
      try {
        loginService
          .singleSignOn(this, {
            params: { idToken },
          })
          .then(
            function (resp) {
              var res = resp.data;
              console.log("res", res);
              if (res.code == "200") {
                this.initInfo(res.data);
              } else {
                this.$message.error(res.message);
                this.$router.push("/login");
              }
            }.bind(this)
          )
          .catch((reason) => {
            console.log('reason', reason);
            // this.$router.push("/login");
          });
      } catch (error) {
        console.log("error", error);
        // this.$router.push("/login");
      }
    },
    initInfo(data) {
      localStorage.setItem("userName", data.user_name);
      localStorage.setItem("userId", data.user_id);
      localStorage.setItem("tenantId", data.tenant_id);
      localStorage.setItem("token", data.token);
      localStorage.setItem("time_zone", data.time_zone);
      localStorage.setItem("userType", data.type);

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
              this.$router.push("/audience/userGroupList");
            });
          } else {
            this.$router.push("/unsubscription");
          }
          this.$message.success("login success!", 1);
        });
    },
  },
};
</script>
<style scoped>
.authorize {
  height: 100%;
  width: 100%;
  min-height: 660px;
  overflow: hidden;
  position: relative;
  z-index: -1;
}
</style>
