<template>
  <span v-if="checkPermission">
    <slot></slot>
  </span>
</template>

<script>
import { hasPermission, hasAnyPermission, hasAllPermissions } from '@/utils/auth';

export default {
  name: 'Permission',
  props: {
    // 权限编码，可以是字符串或数组
    permission: {
      type: [String, Array],
      required: true
    },
    // 当permission为数组时，是否要求所有权限（默认false，即任意一个权限即可）
    requireAll: {
      type: Boolean,
      default: false
    }
  },
  computed: {
    checkPermission() {
      if (!this.permission) {
        return true;
      }
      
      if (Array.isArray(this.permission)) {
        // 如果是数组，根据requireAll决定是全部权限还是任意权限
        return this.requireAll
          ? hasAllPermissions(this.permission)
          : hasAnyPermission(this.permission);
      }
      
      // 如果是字符串，检查单个权限
      return hasPermission(this.permission);
    }
  }
};
</script>

