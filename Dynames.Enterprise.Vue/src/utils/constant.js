import { DateTime } from "luxon";
export const contentChannel = {
  constant: [
    {
      value: "1",
      label: "提醒",
    },
    {
      value: "2",
      label: "邮件",
    },
    {
      value: "4",
      label: "塞券",
    },
    {
      value: "5",
      label: "企业微信1v1",
    },
    {
      value: "6",
      label: "订阅号消息",
    },
    //{
    //  value: "7",
    //  label: "媒体投放",
    //},
    {
      value: "8",
      label: "公众号消息",
    },
    //{
    //  value: "9",
    //  label: "员工短信",
    //}
  ],
  getContentChannel() {
    return this.constant;
  },
  getLabelByValue(value) {
    const item = this.constant.find((item) => item.value == value);
    return item ? item.label : "";
  },
  getValueByLabel(label) {
    const item = this.constant.find(
      (item) => item.label.toLowerCase() === label.toLowerCase()
    );
    return item ? item.value : "";
  },
  /**
   * 根据名单过滤内容
   * @param {Array} filterArr - 要过滤的名单数组，包含要排除(包含)的值
   * @param {string} filterType - 指定filterArr为包含还是排除，默认为"include"，可选值为"include"和"exclude"
   * @returns {Array} 返回过滤后的结果数组
   */
  filterContentChannel(filterArr, filterType = "include") {
    if (filterType === "exclude") {
      return this.constant.filter(
        (content) => !filterArr.includes(content.value)
      );
    }
    return this.constant.filter((content) => filterArr.includes(content.value));
  },
};

export const timeZoneConstant = {
  constant: [
    { offset: "GMT-12", tz: "Etc/GMT+12", city: "Baker Island" },
    { offset: "GMT-11", tz: "Pacific/Midway", city: "Midway Atoll" },
    { offset: "GMT-10", tz: "Pacific/Honolulu", city: "Honolulu" },
    { offset: "GMT-10", tz: "America/Adak", city: "Adak" },
    { offset: "GMT-9", tz: "America/Anchorage", city: "Anchorage" },
    { offset: "GMT-8", tz: "America/Los_Angeles", city: "Los Angeles" },
    { offset: "GMT-7", tz: "America/Denver", city: "Denver" },
    { offset: "GMT-6", tz: "America/Chicago", city: "Chicago" },
    { offset: "GMT-5", tz: "America/New_York", city: "New York" },
    { offset: "GMT-4", tz: "America/Toronto", city: "Toronto" },
    { offset: "GMT-3", tz: "America/Sao_Paulo", city: "São Paulo" },
    { offset: "GMT-2", tz: "Atlantic/South_Georgia", city: "South Georgia" },
    { offset: "GMT-1", tz: "Atlantic/Azores", city: "Azores" },
    { offset: "GMT", tz: "Europe/London", city: "London" },
    { offset: "GMT+1", tz: "Europe/Paris", city: "Paris" },
    { offset: "GMT+1", tz: "Europe/Madrid", city: "Madrid" },
    { offset: "GMT+2", tz: "Africa/Blantyre", city: "Blantyre" },
    { offset: "GMT+2", tz: "Europe/Berlin", city: "Berlin" },
    { offset: "GMT+2", tz: "Europe/Rome", city: "Rome" },
    { offset: "GMT+3", tz: "Europe/Moscow", city: "Moscow" },
    { offset: "GMT+3", tz: "Asia/Istanbul", city: "Istanbul" },
    { offset: "GMT+4", tz: "Asia/Dubai", city: "Dubai" },
    { offset: "GMT+5", tz: "Asia/Karachi", city: "Karachi" },
    { offset: "GMT+6", tz: "Asia/Dhaka", city: "Dhaka" },
    { offset: "GMT+7", tz: "Asia/Jakarta", city: "Jakarta" },
    { offset: "GMT+7", tz: "Asia/Bangkok", city: "Bangkok" },
    { offset: "GMT+8", tz: "Asia/Shanghai", city: "Beijing" },
    { offset: "GMT+8", tz: "Asia/Singapore", city: "Singapore" },
    { offset: "GMT+8", tz: "Asia/Hong_Kong", city: "Hong Kong" },
    { offset: "GMT+9", tz: "Asia/Tokyo", city: "Tokyo" },
    { offset: "GMT+9", tz: "Asia/Seoul", city: "Seoul" },
    { offset: "GMT+10", tz: "Australia/Sydney", city: "Sydney" },
    { offset: "GMT+10", tz: "Pacific/Port_Moresby", city: "Port Moresby" },
    { offset: "GMT+11", tz: "Pacific/Noumea", city: "Nouméa" },
    { offset: "GMT+12", tz: "Pacific/Auckland", city: "Auckland" },
    { offset: "GMT+12", tz: "Pacific/Fiji", city: "Suva" },
  ],
  getTimeZoneList() {
    return JSON.parse(JSON.stringify(this.constant))
      .map((item) => {
        const dt = DateTime.now().setZone(item.tz);
        const correctOffset = `${dt.offsetNameShort}`;
        return {
          ...item,
          offset: correctOffset,
        };
      })
      .sort((a, b) => {
        return (
          parseInt(a.offset.replace("GMT", "")) -
          parseInt(b.offset.replace("GMT", ""))
        );
      });
  },
  getTimeZoneByValue(value) {
    return this.getTimeZoneList().find((item) => item.tz === value);
  },
};

export const userTypeConstant = {
  MICROSOFT: "Microsoft",
  ATOM: "Atom",
};
