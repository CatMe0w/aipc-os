<script setup lang="ts">
import { withBase } from "vitepress";
import ArrowRight16 from "~icons/carbon/arrow-right?width=16px&height=16px";
import ArrowRight24 from "~icons/carbon/arrow-right?width=24px&height=24px";
import ArrowUpRight from "~icons/carbon/arrow-up-right?width=16px&height=16px";
import Download from "~icons/carbon/download?width=16px&height=16px";
import Power from "~icons/carbon/power?width=32px&height=32px";
import Renew from "~icons/carbon/renew?width=32px&height=32px";
import en from "./en.json";
import Terminal from "./Terminal.vue";
import zh from "./zh.json";

const { lang } = defineProps<{ lang: "zh" | "en" }>();
const copy = { zh, en }[lang];
const repo = "https://github.com/CatMe0w/aipc-os";

const guide = (page: string) => withBase(`${lang === "en" ? "/en" : ""}/guide/${page}`);
const cards = [
  { ...copy.guides.start, icon: Power, href: guide("get-started") },
  { ...copy.guides.update, icon: Renew, href: guide("updating") },
];
</script>

<template>
  <div class="home">
    <section class="band split hero">
      <div>
        <template v-if="copy.hero.slogan.length">
          <p class="logo">AIPC OS</p>
          <h1 class="slogan">
            <span v-for="line in copy.hero.slogan" :key="line">{{ line }}</span>
          </h1>
        </template>
        <h1 v-else class="logo logo--large">AIPC OS</h1>
        <p class="intro">
          <span v-for="line in copy.hero.intro" :key="line">{{ line }}</span>
        </p>
      </div>
      <Terminal />
    </section>

    <section id="guides" class="band band--gray guides">
      <h2>{{ copy.guides.title }}</h2>
      <div class="cards">
        <a v-for="card in cards" :key="card.href" class="card" :href="card.href">
          <component :is="card.icon" />
          <div>
            <h3>{{ card.title }}</h3>
            <p v-for="line in card.text" :key="line">{{ line }}</p>
          </div>
          <ArrowRight24 class="card__arrow" />
        </a>
      </div>
    </section>

    <div class="band">
      <section id="linux" class="split feature">
        <div>
          <h2>Linux 7.x</h2>
          <p>{{ copy.linux.intro }}</p>
          <!-- A line break beside an inline link would add a space to the sentence. -->
          <p>
            {{ copy.linux.text.before }}<a class="cds--link cds--link--inline cds--link--lg" href="https://aosc.io/afterglow">{{ copy.linux.text.link }}</a>{{ copy.linux.text.after }}
          </p>
          <a class="cds--btn cds--btn--tertiary" :href="guide('linux')">
            {{ copy.linux.guide }}
            <ArrowRight16 class="cds--btn__icon" />
          </a>
        </div>
        <img src="./media/boot.webp" width="1600" height="1200" :alt="copy.linux.alt" />
      </section>

      <section id="wince" class="split feature">
        <div>
          <h2>{{ copy.wince.title }}</h2>
          <p>{{ copy.wince.intro }}</p>
          <p>
            {{ copy.wince.credit.before }}<a class="cds--link cds--link--inline cds--link--lg" href="https://checkra.in/">checkra1n</a>{{ copy.wince.credit.after }}
          </p>
          <a class="cds--btn cds--btn--tertiary" :href="guide('wince')">
            {{ copy.wince.guide }}
            <ArrowRight16 class="cds--btn__icon" />
          </a>
        </div>
        <img src="./media/ce.webp" width="1600" height="1200" :alt="copy.wince.alt" />
      </section>

      <section id="doom" class="split feature">
        <div>
          <h2>{{ copy.doom.title }}</h2>
          <p>{{ copy.doom.answer }}</p>
          <p class="demo">{{ copy.doom.demo }}</p>
          <div class="links">
            <a class="cds--link cds--link--lg" href="https://www.bilibili.com/video/av116493102614450/" rel="noreferrer">
              {{ copy.doom.bilibili }}
              <ArrowUpRight class="cds--link__icon" />
            </a>
            <a class="cds--link cds--link--lg" href="https://www.youtube.com/watch?v=lBXvX2tNDmA">
              YouTube
              <ArrowUpRight class="cds--link__icon" />
            </a>
          </div>
          <div class="run">
            <a class="cds--btn cds--btn--tertiary" :href="guide('doom')">
              {{ copy.doom.guide }}
              <ArrowRight16 class="cds--btn__icon" />
            </a>
          </div>
        </div>
        <img src="./media/doom.webp" width="1600" height="1200" :alt="copy.doom.alt" />
      </section>
    </div>

    <div class="band band--gray">
      <section id="about" class="split story">
        <img src="./media/ad.webp" width="640" height="480" :alt="copy.about.alt" />
        <div>
          <h2>{{ copy.about.title }}</h2>
          <p v-for="paragraph in copy.about.text" :key="paragraph">{{ paragraph }}</p>
        </div>
      </section>

      <section id="talks" class="split story">
        <img src="./media/talk.webp" width="1280" height="720" :alt="copy.talks.alt" />
        <div>
          <h2>{{ copy.talks.title }}</h2>
          <p>
            <a class="cds--link cds--link--inline cds--link--lg" href="https://aosc.io/aoscc/2026">AOSCC 2026</a>{{ copy.talks.venue }}
          </p>
          <p>{{ copy.talks.text }}</p>
          <div class="links">
            <a class="cds--link cds--link--lg" href="https://www.bilibili.com/video/av117103357069253?t=871" rel="noreferrer">
              {{ copy.talks.watch }}
              <ArrowUpRight class="cds--link__icon" />
            </a>
            <a class="cds--link cds--link--lg" :href="`${repo}/blob/master/talks/AIPC_AOSCC_2026.${lang}.md`">
              {{ copy.talks.transcript }}
              <ArrowRight16 class="cds--link__icon" />
            </a>
            <a class="cds--link cds--link--lg" :href="`${repo}/raw/master/talks/AIPC_AOSCC_2026.pdf`">
              {{ copy.talks.slides }}
              <Download class="cds--link__icon" />
            </a>
          </div>
        </div>
      </section>
    </div>

    <footer class="band always-dark">
      <a href="https://catme0w.org/">with <span class="heart">&#9829;</span> from catme0w</a>
      <div class="links">
        <a :href="guide('get-started')">{{ copy.guides.title }}</a>
        <a :href="repo">GitHub</a>
      </div>
    </footer>
  </div>
</template>

<style scoped>
/* Layout */
.home {
  --inset: max(6vw, (100vw - 1320px) / 2);
  --gap: 3.2vw;
}

.band {
  padding-inline: var(--inset);
}

.band--gray {
  background: var(--cds-layer-01);
}

.split {
  display: grid;
  grid-template-columns: 1fr 1fr;
  align-items: center;
  gap: var(--gap);
}

.feature + .feature,
.story + .story {
  border-top: 1px solid var(--cds-border-subtle-01);
}

/* Text */
h1,
h2,
h3 {
  font-weight: 400;
}

p + p {
  margin-top: 1em;
}

img {
  width: 100%;
  height: auto;
}

.links {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 24px;
}

/* Hero */
.hero {
  padding-block: clamp(54px, 5.4vw, 90px);
}

.hero span {
  display: block;
}

.logo {
  color: var(--cds-text-secondary);
  font: 700 clamp(26px, 2.1vw, 32px) / 1 Doto, monospace;
  letter-spacing: -0.04em;
}

.logo--large {
  margin-bottom: 28px;
  color: var(--cds-text-primary);
  font-size: clamp(64px, 6.7vw, 108px);
  letter-spacing: -0.065em;
}

.logo--large + .intro {
  font-size: clamp(17px, 1.53vw, 24px);
}

.slogan {
  margin-block: 24px 20px;
  font-size: clamp(32px, 2.9vw, 46px);
  line-height: 1.25;
  letter-spacing: -0.025em;
}

.intro {
  color: var(--cds-text-secondary);
  font-size: clamp(17px, 1.4vw, 22px);
  line-height: 1.62;
}

/* Guides */
.guides {
  padding-block: 34px 42px;
}

.guides h2 {
  margin-bottom: 23px;
  font-size: 30px;
  line-height: 1.25;
}

.cards {
  display: grid;
  /* The line between the cards continues the left edge of the images. */
  grid-template-columns: calc(50% + var(--gap) / 2) 1fr;
  border-top: 1px solid var(--cds-border-strong-01);
}

.card {
  display: flex;
  flex-direction: column;
  gap: 13px;
  padding: 22px 24px 18px;
}

.card + .card {
  border-left: 1px solid var(--cds-border-subtle-01);
}

.card:hover {
  background: var(--cds-layer-hover-01);
}

.card > svg {
  flex: none;
  color: var(--cds-link-primary);
}

.card__arrow {
  margin: auto 0 0 auto;
}

.card h3 {
  margin-bottom: 10px;
  font-size: 23px;
  line-height: 1.25;
}

.card p {
  margin: 0;
  color: var(--cds-text-secondary);
  font-size: 15px;
  line-height: 1.5;
}

.feature h2,
.story h2 {
  margin-bottom: 24px;
  font-size: 36px;
  line-height: 1.25;
  letter-spacing: -0.025em;
}

/* Linux, Windows CE and DOOM */
.feature {
  padding-block: 58px;
}

.feature p {
  max-width: 30em;
  font-size: 17px;
  line-height: 1.75;
}

.feature .cds--btn {
  margin-top: 36px;
}

.feature .demo {
  margin-block: 32px 12px;
}

.run {
  width: 72%;
  margin-top: 32px;
  border-top: 1px solid var(--cds-border-subtle-01);
}

.feature .run .cds--btn {
  margin-top: 24px;
}

/* About and talks */
.story {
  padding-block: 64px;
}

.story p {
  line-height: 1.68;
}

.story .links {
  margin-top: 26px;
}

footer {
  display: flex;
  justify-content: space-between;
  padding-block: 32px;
  background: var(--cds-background);
  color: var(--cds-text-primary);
  font-size: 14px;
}

footer a:hover {
  text-decoration: underline;
}

.heart {
  color: #ff7eb6;
}

@media (max-width: 959px) {
  .split {
    grid-template-columns: minmax(0, 1fr);
    gap: 25px;
  }

  .hero {
    padding-block: 32px 30px;
  }

  .logo--large {
    margin-bottom: 18px;
    font-size: min(16vw, 80px);
  }

  .slogan {
    margin-block: 18px 14px;
    font-size: min(8.4vw, 36px);
  }

  .guides {
    padding-block: 20px 10px;
  }

  .guides h2 {
    margin-bottom: 15px;
    font-size: 23px;
  }

  .cards {
    grid-template-columns: 1fr;
  }

  .card {
    flex-direction: row;
    align-items: center;
    gap: 16px;
    padding: 16px 0;
  }

  .card + .card {
    border-top: 1px solid var(--cds-border-subtle-01);
    border-left: 0;
  }

  .card__arrow {
    margin-block: 0;
  }

  .card h3 {
    margin-bottom: 4px;
    font-size: 18px;
  }

  .feature,
  .story {
    padding-block: 35px;
  }

  .feature h2,
  .story h2 {
    margin-bottom: 17px;
    font-size: 30px;
  }

  .feature p,
  .story p {
    font-size: 15px;
  }

  .feature .cds--btn {
    margin-top: 24px;
  }

  .run {
    width: 100%;
  }

  .story img {
    grid-row: 2;
  }
}
</style>
