# Source: Async Python is Secretly Deterministic - DBOS

https://www.dbos.dev/blog/async-python-is-secretly-deterministic

---

<!DOCTYPE html><!-- Last Published: Mon May 04 2026 07:13:43 GMT+0000 (Coordinated Universal Time) --><html data-wf-domain="www.dbos.dev" data-wf-page="672411cbf038560468c9e678" data-wf-site="672411cbf038560468c9e63b" lang="en" data-wf-collection="672411cbf038560468c9e691" data-wf-item-slug="async-python-is-secretly-deterministic"><head><meta charset="utf-8"/><link href="https://cdn.prod.website-files.com" rel="preconnect" crossorigin="anonymous"/><title>Async Python is Secretly Deterministic | DBOS</title><meta content="How Python async functions work, and how to produce async workflows that execute steps concurrently, but with a deterministic, durable execution order." name="description"/><meta content="Async Python is Secretly Deterministic | DBOS" property="og:title"/><meta content="How Python async functions work, and how to produce async workflows that execute steps concurrently, but with a deterministic, durable execution order." property="og:description"/><meta content="https://cdn.prod.website-files.com/672411cbf038560468c9e68f/69ccb158e1776359a25432dd_How-to-make-Async-Python-deterministic.png" property="og:image"/><meta content="Async Python is Secretly Deterministic | DBOS" property="twitter:title"/><meta content="How Python async functions work, and how to produce async workflows that execute steps concurrently, but with a deterministic, durable execution order." property="twitter:description"/><meta content="https://cdn.prod.website-files.com/672411cbf038560468c9e68f/69ccb158e1776359a25432dd_How-to-make-Async-Python-deterministic.png" property="twitter:image"/><meta property="og:type" content="website"/><meta content="summary_large_image" name="twitter:card"/><meta content="width=device-width, initial-scale=1" name="viewport"/><link href="https://cdn.prod.website-files.com/672411cbf038560468c9e63b/css/dbos-staging.webflow.shared.c92aa6d80.min.css" rel="stylesheet" type="text/css" integrity="sha384-ySqm2ANYyCZrSZbrW80CAXOYX9IBVmVuzyHkGNlJLpNQcbb6yCAxOquS4OYbf8AY" crossorigin="anonymous"/><link href="https://fonts.googleapis.com" rel="preconnect"/><link href="https://fonts.gstatic.com" rel="preconnect" crossorigin="anonymous"/><script src="https://ajax.googleapis.com/ajax/libs/webfont/1.6.26/webfont.js" type="text/javascript"></script><script type="text/javascript">WebFont.load({  google: {    families: ["Geist:300,400,500,600,700","Geist Mono:300,400,500,600,700"]  }});</script><script type="text/javascript">!function(o,c){var n=c.documentElement,t=" w-mod-";n.className+=t+"js",("ontouchstart"in o||o.DocumentTouch&&c instanceof DocumentTouch)&&(n.className+=t+"touch")}(window,document);</script><link href="https://cdn.prod.website-files.com/672411cbf038560468c9e63b/67346bd5b48f53483dab054d_dbos-32.png" rel="shortcut icon" type="image/x-icon"/><link href="https://cdn.prod.website-files.com/672411cbf038560468c9e63b/67346bd73374d61e8a40f563_dbos-256.png" rel="apple-touch-icon"/><link href="https://www.dbos.dev/blog/async-python-is-secretly-deterministic" rel="canonical"/><link href="rss.xml" rel="alternate" title="RSS Feed" type="application/rss+xml"/><!-- Start of Finsweet Cookie Consent
<script async src="https://cdn.jsdelivr.net/npm/@finsweet/cookie-consent@1/fs-cc.js" fs-cc-mode="opt-in"></script>
-->

<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-K6C28LXH');</script>
<!-- End Google Tag Manager -->

<style>
  html, body {
    overflow-x: hidden !important;
  }
  
  .tab-menu::-webkit-scrollbar {
    display: none;
    -webkit-overflow-scrolling: touch;
}
  
  pre {
    background: var(--color-palette--color-ink-300) !important;
    border-radius: 2px !important;
    font-size: var(--sizing--sizing