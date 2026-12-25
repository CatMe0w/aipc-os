import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import type { DefaultTheme, MarkdownRenderer, PageData } from "vitepress";

type Lang = "zh" | "en";

export const root = resolve(import.meta.dirname, "../../docs/guide");

const groups = [
  {
    text: { zh: "首次启动", en: "Setup" },
    pages: ["get-started", "prepare-sd-card", "boot-haret", "boot-usb", "backup-nand", "autoboot", "next-steps"],
  },
  { text: { zh: "使用AIPC OS", en: "Using AIPC OS" }, pages: ["linux", "wince", "doom"] },
  { text: { zh: "更新与恢复", en: "Updating and restoring" }, pages: ["updating", "restore-wince"] },
  { text: { zh: "进阶使用", en: "Advanced" }, pages: ["custom-entries", "payloads"] },
];

const alerts: Record<string, string> = { NOTE: "说明", TIP: "提示", IMPORTANT: "重要", WARNING: "警告", CAUTION: "注意" };

const read = (lang: Lang, page: string) => readFileSync(resolve(root, lang, `${page}.md`), "utf8");

const title = (lang: Lang, page: string) => read(lang, page).match(/^# (.+)$/m)?.[1] ?? page;

// The content is an include, because VitePress reloads included files when they change.
export const routes = (lang: Lang) =>
  groups
    .flatMap((group) => group.pages)
    .map((page) => ({ params: { page }, content: `<!--@include: @/../docs/guide/${lang}/${page}.md-->` }));

export function sidebar(lang: Lang): DefaultTheme.SidebarMulti {
  const base = lang === "en" ? "/en/guide/" : "/guide/";
  return {
    [base]: groups.map((group) => ({
      text: group.text[lang],
      items: group.pages.map((page) => ({ text: title(lang, page), link: base + page })),
    })),
  };
}

// The first paragraph of a guide page, without Markdown syntax, is its description.
export function describeGuide({ relativePath, params }: PageData) {
  if (!params?.page) return;
  const source = read(relativePath.startsWith("en/") ? "en" : "zh", params.page);
  const paragraph = source.match(/^# .+\n+(.+)$/m)?.[1];
  return { description: paragraph?.replace(/\[(.+?)\]\(.+?\)|[`*_]/g, "$1") };
}

export function resolveImages(md: MarkdownRenderer) {
  const render = md.renderer.rules.image!;
  md.renderer.rules.image = (...args) => render(...args).replace('src="./../images/', 'src="@guide/images/');
}

// VitePress has one set of alert titles for all languages, so the Chinese pages get their own here.
export function translateAlerts(md: MarkdownRenderer) {
  md.core.ruler.after("normalize", "translate-alerts", (state) => {
    if (!state.env?.relativePath?.startsWith("guide/")) return;
    state.src = state.src.replace(/^> \[!(\w+)\]$/gm, (marker, type: string) => `${marker} ${alerts[type] ?? ""}`);
  });
}
