<template functional>
  <a-sub-menu :key="props.menuInfo.path" class="my-submenu-tag">
    <span slot="title">
      <a-icon
          v-if="props.menuInfo.meta.icon"
          :type="props.menuInfo.meta.icon"
          theme="filled"
      />

      <span>{{parent.getTitle(props.menuInfo)}}</span>
    </span>
    <template v-for="(item, index) in props.menuInfo.children">
      <a-menu-item
          v-if="!item.children"
          :key="item.path"
          style="border: none"
          @click="() =>
          parent.$router.push({ path: item.path, query: parent.$route.query})">
        <span v-if="parent.$i18n.locale">{{parent.getTitle(item) }}</span>
      </a-menu-item>
      <template v-else>
        <sub-menu :key="'sub-' + item.path + '-' + index" :menu-info="item" />
      </template>
    </template>
  </a-sub-menu>
</template>
<script>


export default {
  name:'SubMenu',
  props: {
    menuInfo: Object,
    showNext: Boolean,
  },
  beforeCreate() {
  },
  data() {
    return {
      language: localStorage.getItem('i18n')|| 'zh'
    }
  },
  methods: {
  }
};


</script>
