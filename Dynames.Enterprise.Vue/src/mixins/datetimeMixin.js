import { DateTime } from "luxon";

export default {
  methods: {
    convertToDefaultTimezone(dateTimeStr, time_zone = "UTC") {
      // console.log('dateTimeStr',dateTimeStr)
      if (dateTimeStr === "-") return "-";
      const storageTimezone = localStorage.getItem("time_zone");
      // get default timezone
      const defaultTimezone =
        storageTimezone && storageTimezone.includes("/")
          ? storageTimezone
          : time_zone;
          // console.log('defaultTimezone',defaultTimezone)
      // convert by luxon
      const dt = DateTime.fromFormat(dateTimeStr, "yyyy-MM-dd HH:mm:ss", {
        zone: "UTC",
      }).setZone(defaultTimezone);
      // console.log('dt',dt)
      return dt.toFormat("yyyy-MM-dd HH:mm:ss");
    },
  },
};
