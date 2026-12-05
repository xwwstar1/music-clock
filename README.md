# 洛桑冥想时钟 · Meditation Music Clock

一个为冥想练习设计的大字时钟：巨大的时间显示、舒缓的内置音乐、定时播放与本地音乐支持。打开页面（或 App）放在面前，就可以安心入静。

**在线体验：** https://music.zyhstar.kdns.fr

## ✨ 功能

- **超大时钟** — 数字尽量撑满屏幕，远处也能看清；App 版会自动适配屏幕，一屏显示全部控件
- **内置冥想音乐** — 一首 21 分钟的舒缓曲目（`bgm.mp3`，需自行放入，见下方说明）
- **本地音乐** — 点「选择本地音乐」挑选自己设备里的 mp3 / wav / m4a / ogg / flac
- **定时播放** — 设定某个时刻（如明早 07:00）或 N 分钟后自动开始播放
- **播放时长** — 15 / 30 / 45 / 60 / 90 / 120 分钟可选，到时自动停止；也可不限时
- **循环播放、音量控制** — 设置会自动记住，下次打开还是你的偏好
- **安卓 App** — 打开即横屏、全屏、屏幕常亮，手机平板都能装

## 🚀 使用方式

### 网页版

把 `index.html` 和一首你喜欢的音乐（命名为 `bgm.mp3`）放在同一个文件夹，双击打开即可；也可以像本站一样部署到 Cloudflare Pages 等任意静态托管。

> 注：本仓库未包含 `bgm.mp3`（体积较大且涉及音频版权）。没有它时「内置冥想音乐」按钮不可用，但本地音乐等其他功能不受影响。

### 安卓版

下载仓库里的 `meditation-clock.apk` 直接安装（安卓 7.0 以上；如提示「未知应用」，在设置里允许一次即可）。无需联网，打开就是横屏大时钟。

## 📁 项目结构

```
.
├── index.html            # 网页版（单文件，含全部样式与脚本）
├── _headers              # Cloudflare Pages 的响应头配置
├── meditation-clock.apk  # 安卓安装包（成品）
├── android/
│   ├── MainActivity.java # 安卓外壳：全屏 WebView + 本地文件选择桥接
│   ├── AndroidManifest.xml
│   ├── build-apk.sh      # 不依赖 Gradle 的手工构建脚本
│   └── ic_launcher.png   # App 图标
├── LICENSE
└── README.md
```

## 🔧 安卓版是怎么构建的

没有用 Android Studio / Gradle，而是用 JDK 17 + Android SDK 的基础工具手工完成全流程：

1. `aapt2 compile / link` 编译资源、打包 assets（网页与音乐）
2. `javac` 编译 Java 代码，`d8` 转为 dex
3. `zipalign` 对齐，`apksigner` 签名验证

具体命令见 `android/build-apk.sh`。App 本质是一个全屏 WebView 外壳，加载打包在 assets 里的网页版，并通过 `onShowFileChooser` 把网页的「选择本地音乐」桥接到安卓系统的文件选择器；同时设置了屏幕常亮与横屏锁定。

## 📝 开发手记

这个项目从一个桌面版小工具演变而来：先把功能搬进单文件网页（大时钟 + 全部控件可见），部署到 Cloudflare Pages 并绑定域名；再把网页打包成安卓 App，根据真机反馈逐版调整 — 竖屏/横屏适配、移除多余说明文字、时钟自动缩放至一屏完整显示。

## License

[MIT](LICENSE)
