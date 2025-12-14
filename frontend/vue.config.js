const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    port: 827,
    host: '0.0.0.0',  // 允许所有IP访问
    // host: 'localhost',
    hot: true,
    open: false
  }
})