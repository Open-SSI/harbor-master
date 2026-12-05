<script setup lang="ts">
withDefaults(defineProps<{ title?: string; subtitle?: string; eyebrow?: string }>(), {
  title: '让材料与化学评测\n进入同一个 Harbor',
  subtitle: '从 CHIPS-FF、MLIP Arena 到 AutoMat，设计可复现、可解释的 agent evaluation',
  eyebrow: 'HARBOR MASTER / OWNER DEMO',
})
</script>

<template>
  <section class="harbor-cover">
    <div class="cover-copy">
      <div class="cover-eyebrow">{{ eyebrow }}</div>
      <h1>{{ title }}</h1>
      <div class="cover-rule" />
      <p>{{ subtitle }}</p>
      <div class="cover-credit"><b>Yi Cao</b><span>Computational materials &amp; chemistry</span><em>December 2, 2026</em></div>
    </div>
    <div class="cover-art">
      <svg viewBox="0 0 520 720" role="img" aria-labelledby="harbor-cover-title harbor-cover-desc">
        <title id="harbor-cover-title">Scientific workflows entering a shared evaluation environment</title>
        <desc id="harbor-cover-desc">A conceptual harbor diagram connects CHIPS-FF, MLIP Arena and AutoMat to task, environment, artifacts and verifier contracts. It represents the presentation's design vision.</desc>
        <defs>
          <pattern id="cover-grid" width="44" height="44" patternUnits="userSpaceOnUse"><path d="M44 0H0V44" fill="none" stroke="#A9CEF1" stroke-width=".6" opacity=".45"/></pattern>
          <linearGradient id="cover-sea" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#F3F8FC"/><stop offset="1" stop-color="#DCEAF7"/></linearGradient>
        </defs>
        <rect width="520" height="720" fill="url(#cover-sea)"/>
        <rect width="520" height="720" fill="url(#cover-grid)"/>
        <path d="M0 503C95 471 173 529 259 504S428 478 520 501M0 545C108 515 176 568 270 543S429 518 520 545M0 588C101 560 185 610 283 585S442 564 520 589" fill="none" stroke="#A9CEF1" stroke-width="1.4"/>
        <text x="43" y="91" style="font-size:12px" letter-spacing="2" fill="#1F4E96">SHARED EVALUATION CONTRACT</text>
        <path d="M78 149H441V451H78" fill="#FFFFFF" stroke="#002D72" stroke-width="2"/>
        <rect x="78" y="149" width="363" height="54" fill="#002D72"/>
        <text x="105" y="183" style="font-size:22px" font-weight="600" fill="#FFFFFF">HARBOR</text>
        <circle cx="409" cy="176" r="5" fill="#68ACE5"/>
        <g fill="#002D72" font-size="18" font-weight="500">
          <text style="font-size:18px" x="111" y="248">Task</text><text style="font-size:18px" x="111" y="306">Environment</text><text style="font-size:18px" x="111" y="364">Artifacts</text><text style="font-size:18px" x="111" y="422">Verifier</text>
        </g>
        <g fill="#68ACE5"><rect x="91" y="234" width="5" height="17"/><rect x="91" y="292" width="5" height="17"/><rect x="91" y="350" width="5" height="17"/><rect x="91" y="408" width="5" height="17"/></g>
        <g stroke="#D5DFEB"><path d="M104 265H416M104 323H416M104 381H416"/></g>
        <g fill="none" stroke="#68ACE5" stroke-width="2"><path d="M278 241H407M278 299H407M278 357H407M278 415H407"/><path d="M392 233L407 241L392 249M392 291L407 299L392 307M392 349L407 357L392 365M392 407L407 415L392 423"/></g>
        <g transform="translate(42,520)">
          <path d="M0 64H382L353 92H27Z" fill="#002D72"/>
          <rect x="15" y="0" width="112" height="61" fill="#FFFFFF" stroke="#1F4E96" stroke-width="1.5"/>
          <rect x="132" y="0" width="112" height="61" fill="#DCEAF7" stroke="#1F4E96" stroke-width="1.5"/>
          <rect x="249" y="0" width="112" height="61" fill="#A9CEF1" stroke="#1F4E96" stroke-width="1.5"/>
          <g fill="#002D72" text-anchor="middle" font-size="14" font-weight="600"><text style="font-size:14px" x="71" y="35">CHIPS-FF</text><text style="font-size:14px" x="188" y="35">MLIP Arena</text><text style="font-size:14px" x="305" y="35">AutoMat</text></g>
          <path d="M30 110H357" stroke="#68ACE5" stroke-width="2"/>
        </g>
        <text x="43" y="678" style="font-size:12px" fill="#586B7F">Conceptual illustration of the owner vision</text>
      </svg>
    </div>
  </section>
</template>

<style scoped>
.harbor-cover{position:absolute;inset:0;background:#fff;overflow:hidden;display:grid;grid-template-columns:61% 39%;color:#17283C}.cover-copy{position:relative;padding:81px 46px 70px 66px;z-index:1}.cover-eyebrow{font-size:13px;letter-spacing:2px;font-weight:650;color:#1F4E96}.harbor-cover h1{font-size:48px!important;line-height:1.16!important;letter-spacing:-1.5px!important;margin:46px 0 0!important;max-width:665px;white-space:pre-line;color:#002D72!important;font-weight:700}.cover-rule{width:71px;height:4px;background:#68ACE5;margin:31px 0 24px}.harbor-cover .cover-copy>p{font-size:23px;line-height:1.5;color:#586B7F;max-width:600px}.cover-credit{position:absolute;bottom:60px;left:66px;display:flex;flex-direction:column;gap:7px;font-size:15px;color:#586B7F}.cover-credit b{font-size:18px;color:#002D72}.cover-credit em{font-size:13px;font-style:normal;margin-top:6px}.cover-art{height:720px;background:#F3F8FC}.cover-art svg{display:block;width:100%;height:100%;object-fit:cover}.cover-art svg text{font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}
</style>
