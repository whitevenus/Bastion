import { createI18n } from 'vue-i18n'
import zhCn from './locales/zh-cn.json'
import en from './locales/en.json'

const i18n = createI18n({
  legacy: false, // 使用 Composition API 模式
  locale: 'zh-cn',
  fallbackLocale: 'en',
  globalInjection: true, // 支持模板中使用 $t
  messages: {
    'zh-cn': zhCn,
    'en': en
  }
})

export default i18n

