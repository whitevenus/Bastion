import { hasPermission } from '@/utils/auth';

/**
 * 权限指令
 * 使用方式：v-permission="'user:create'" 或 v-permission="['user:create', 'user:edit']"
 */
export default {
  inserted(el, binding) {
    const { value } = binding;
    
    if (!value) {
      return;
    }
    
    let hasAuth = false;
    
    if (Array.isArray(value)) {
      // 如果是数组，检查是否有任意一个权限
      hasAuth = value.some(permission => hasPermission(permission));
    } else {
      // 如果是字符串，检查单个权限
      hasAuth = hasPermission(value);
    }
    
    // 如果没有权限，移除元素
    if (!hasAuth) {
      el.parentNode && el.parentNode.removeChild(el);
    }
  },
  
  update(el, binding) {
    const { value } = binding;
    
    if (!value) {
      return;
    }
    
    let hasAuth = false;
    
    if (Array.isArray(value)) {
      hasAuth = value.some(permission => hasPermission(permission));
    } else {
      hasAuth = hasPermission(value);
    }
    
    // 动态更新：如果元素已经被移除，需要重新插入
    // 这里简化处理：如果权限变化，重新渲染元素
    if (!hasAuth && el.parentNode) {
      el.parentNode.removeChild(el);
    }
  }
};

