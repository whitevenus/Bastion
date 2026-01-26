<template>
  <a-select
    :mode="mode"
    :label-in-value="labelInValue"
    v-model="selectData"
    :placeholder="placeholder"
    :size="safeSize"
    :options="localOptions"
    :filter-option="filter"
    :dropdownStyle="{
      maxHeight: '300px',
      overflow: 'hidden',
      minHeight: !localOptions.length ? '100px' : '0px',
    }"
    show-search
    @change="handleChange"
  >
    <div
      slot="dropdownRender"
      slot-scope="{ menuNode, ...restProps }"
      style="max-height: 300px; overflow: hidden; min-height: 100px"
    >
      <recycle-scroller
        :items="localOptions"
        :item-size="32"
        key-field="coupon_id"
        style="max-height: 300px"
      >
        <template v-slot="{ item }">
          <div
            :key="item.coupon_id"
            class="ant-select-dropdown-menu-item"
            :style="isSelected(item) ? 'background:#e6f7ff;' : ''"
            @click="handleSelect(item)"
          >
            {{ item.coupon_name }} ({{ item.coupon_id }})
            <span v-if="isSelected(item)" style="float: right">✔</span>
          </div>
        </template>
      </recycle-scroller>
    </div>
  </a-select>
</template>

<script>
import "vue-virtual-scroller/dist/vue-virtual-scroller.css";
import { RecycleScroller } from "vue-virtual-scroller";
import { watch } from "less";
export default {
  components: {
    RecycleScroller,
  },
  props: {
    value: {
      type: [Array, String, Number, Object],
      default: () => [],
    },
    placeholder: { type: String, default: "" },
    size: { type: String, default: "default" },
    options: { type: Array, default: () => [] },
    labelInValue: {
      type: Boolean,
      default: false,
    },
    mode: {
      type: String,
      default: undefined, // 可为 'multiple'、'tags'、undefined
    },
  },
  data() {
    return {
      selectData: JSON.parse(JSON.stringify(this.value)),
    };
  },
  computed: {
    safeSize() {
      return ["small", "default", "large"].includes(this.size)
        ? this.size
        : "default";
    },
    localOptions() {
      // 这里可以做前端过滤
      return Array.from(
        new Set(
          this.options.map((item) => {
            return {
              value: item.coupon_id,
              key: item.coupon_id,
              label: `${item.coupon_name} (${item.coupon_id})`,
              ...item
            };
          })
        )
      );
    },
  },
  watch: {
    value: {
      handler(val) {
        console.log(val,'val111')
       this.selectData = val
      },
      deep: true,
      immediate: true
    },
  },
  methods: {
    handleSelect(item) {
      // 这里根据 mode 和 labelInValue 处理 value
      if (this.mode === "multiple") {
        let arr = Array.isArray(this.selectData) ? [...this.selectData] : [];
        const id = this.labelInValue
          ? { key: item.coupon_id, label: item.coupon_name }
          : item.coupon_id;
        const exists = arr.find((v) =>
          this.labelInValue ? v.key === item.coupon_id : v === item.coupon_id
        );
        if (exists) {
          arr = arr.filter((v) =>
            this.labelInValue ? v.key !== item.coupon_id : v !== item.coupon_id
          );
        } else {
          arr.push(id);
        }
        this.selectData = arr;
        this.handleChange(arr);
        console.log(this.selectData,"this.selectData")
      } else {
        const val = this.labelInValue
          ? { key: item.coupon_id, label: item.coupon_name }
          : item.coupon_id;
        this.handleChange(val);

        this.selectData = val;
      }
    },
    isSelected(item) {
      if (this.mode === "multiple") {
        if (this.labelInValue) {
          return (
            Array.isArray(this.selectData) &&
            this.selectData.some((v) => v.key === item.coupon_id)
          );
        }
        return (
          Array.isArray(this.selectData) &&
          this.selectData.includes(item.coupon_id)
        );
      } else {
        if (this.labelInValue) {
          return this.selectData && this.selectData.key === item.coupon_id;
        }
        return this.selectData === item.coupon_id;
      }
    },
    filter(input, option) {
      const text = (
        option.componentOptions.children[0].text || ""
      ).toLowerCase();
      return text.includes(input.toLowerCase());
    },
    handleChange(val) {

      this.$nextTick(() => {
        this.$emit("input", val);
      });
    },
  },
};
</script>
