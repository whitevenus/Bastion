const prodPlugins = [];
if (process.env.NODE_ENV === "production") {
  prodPlugins.push("transform-remove-console");
}
module.exports = {
  presets: ["@vue/app"],
  plugins: [
    ...prodPlugins,
    [
      "import",
      {
        libraryName: "Antd",
        libraryDirectory: "es",
        style: "css",
      },
    ],
  ],
};
