import Icons from "unplugin-icons/vite";
import { defineConfig } from "vitepress";
import { describeGuide, resolveImages, root as guideRoot, sidebar, translateAlerts } from "./guide";

export default defineConfig({
  title: "AIPC OS",
  cleanUrls: true,
  sitemap: { hostname: "https://aipc-os.catme0w.org" },
  srcExclude: ["README.md"],
  locales: {
    root: {
      label: "简体中文",
      lang: "zh-CN",
      description: "早在AI PC出现之前，我们就有了AIPC。为上古鬼畜区的传说打造的自制固件，从Windows CE到Linux 7.x。",
      themeConfig: {
        nav: [
          { text: "首页", link: "/" },
          { text: "指南", link: "/guide/get-started", activeMatch: "^/guide/" },
        ],
        sidebar: sidebar("zh"),
        outline: { level: [2, 3], label: "本页目录" },
        sidebarMenuLabel: "目录",
        returnToTopLabel: "返回顶部",
        darkModeSwitchLabel: "主题",
        darkModeSwitchTitle: "切换到深色主题",
        lightModeSwitchTitle: "切换到浅色主题",
        langMenuLabel: "切换语言",
        skipToContentLabel: "跳到正文",
        notFound: { title: "页面不存在", quote: "请检查网址，或返回首页。", linkText: "返回首页", linkLabel: "返回首页" },
      },
    },
    en: {
      label: "English",
      lang: "en",
      description: "A custom firmware for the Zenithink ZT-N670, Disgo 3000, and more, from Windows CE to Linux 7.x.",
      themeConfig: {
        nav: [
          { text: "Home", link: "/en/" },
          { text: "Guides", link: "/en/guide/get-started", activeMatch: "^/en/guide/" },
        ],
        sidebar: sidebar("en"),
      },
    },
  },
  themeConfig: {
    outline: [2, 3],
    // The guide branches, so each page links to its own next step.
    docFooter: { prev: false, next: false },
    socialLinks: [{ icon: "github", link: "https://github.com/CatMe0w/aipc-os" }],
  },
  markdown: {
    // Caching always would somehow miss changes to the guide.
    cache: false,
    config(md) {
      translateAlerts(md);
      resolveImages(md);
    },
    anchor: {
      // Heading anchors must match GitHub, where the same files are also read.
      slugify: (s) =>
        s
          .trim()
          .toLowerCase()
          .replace(/[^\p{L}\p{M}\p{N}_\- ]/gu, "")
          .replace(/ /g, "-"),
    },
  },
  vite: {
    resolve: { alias: { "@guide": guideRoot } },
    server: { fs: { allow: [guideRoot] } },
    plugins: [Icons({ compiler: "vue3" })],
    css: { preprocessorOptions: { scss: { api: "modern-compiler", quietDeps: true } } },
  },
  transformPageData: describeGuide,
  // Fonts load with the page, so that text does not wait for the style sheet to request them.
  transformHead({ assets, pageData }) {
    const fonts = ["sans-latin-400-normal", "sans-latin-600-normal", "mono-latin-400-normal"];
    if (pageData.frontmatter.layout === "page") fonts.push("mono-latin-600-normal");
    return assets
      .filter((file) => file.endsWith(".woff2") && fonts.some((font) => file.includes(font)))
      .map((href) => ["link", { rel: "preload", href, as: "font", type: "font/woff2", crossorigin: "" }]);
  },
});
