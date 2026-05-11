# Source: Design Patterns in Python - Refactoring.Guru

https://refactoring.guru/design-patterns/python

---

<!DOCTYPE html>
<html lang="en" dir="ltr">
<head prefix="og: http://ogp.me/ns# fb: http://ogp.me/ns/fb# website: http://ogp.me/ns/website#">
    <meta charset="utf-8">
    <title>Design Patterns in Python</title>

    <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no">
    <meta name="theme-color" content="#A2E2FD" />

            <script>
window.defaultThemeColor = '#e74c3c';
(function() {
    try {
        var dismissed = JSON.parse(localStorage.getItem('dismissed-banners') || '[]');
        var css = '';
        for (var i = 0; i < dismissed.length; i++) {
            if (/^[\w-]+$/.test(dismissed[i])) {
                css += '#' + dismissed[i] + '{display:none!important}';
            }
        }
        if (css) {
            document.head.insertAdjacentHTML('beforeend', '<style>' + css + '</style>');
            var meta = document.querySelector('meta[name="theme-color"]');
            if (meta && window.defaultThemeColor !== undefined) {
                meta.setAttribute('content', window.defaultThemeColor);
            }
        }
    } catch(e) {}
})();
</script>


    






    
    <script>
    (function () {
        if (typeof URLSearchParams === 'undefined') {
            return;
        }
        var params = new URLSearchParams(window.location.search || '');
        var attribution = {
            utm_source: params.get('utm_source'),
            utm_medium: params.get('utm_medium'),
            utm_campaign: params.get('utm_campaign'),
            utm_term: params.get('utm_term'),
            utm_content: params.get('utm_content'),
            gclid: params.get('gclid'),
            fbclid: params.get('fbclid'),
            msclkid: params.get('msclkid'),
        };
        var hasAny = false;
        for (var key in attribution) {
            if (attribution[key]) {
                hasAny = true;
                break;
            }
        }
        if (!hasAny) {
            return;
        }
        attribution.landing_url = window.location.href;
        attribution.referrer = document.referrer;
        attribution.captured_at = new Date().toISOString();
        try {
            localStorage.setItem('last_attribution', JSON.stringify(attribution));
        } catch (e) {
        }
    })();
</script>

    
    <style>
        .buy-widget-excl-local-taxes {
            display: none;
        }
    </style>
    
    <link rel="preload" href="/fonts/PTSans/ptsans-regular_en.woff2?1" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="/fonts/PTSans/ptsans-bold_en.woff2?1" as="font" type="font/woff2" crossorigin>
        <link rel="preload" href="/fonts/fontello/fontawesome.woff2?15843843" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="/fonts/FiraCode/woff2/FiraCode-Regular_latin.woff2" as="font" type="font/woff2" crossorigin>
        <link rel="preconnect dns-prefetch" href="https://cdn.paddle.com">
    <link rel="preconnect dns-prefetch" href="https://www.googletagmanager.com">

    <link rel="alternate" href="https://refactoring.guru/design-patterns/python" hreflang="x-default"/>
    <link rel="alternate" href="https://refactoring.guru/es/design-patterns/python" hreflang="es"/>
    <link rel="alternate" href="https://refactoring.guru/fr/design-patterns/python" hreflang="fr"/>
    <link rel="alternate" href="https://refactoring.guru/ja/design-patterns/python" hreflang="ja"/>
    <link rel="alternate" href="https://refactoring.guru/ko/design-patterns/python" hreflang="ko"/>
    <link rel="alternate" href="https://refactoring.guru/pl/design-patterns/python" hreflang="pl"/>
    <link rel="alternate" href="https://refactoring.guru/pt-br/design-patterns/python" hreflang="pt-br"/>
    <link rel="alternate" href="https://refactoring.guru/ru/design-patterns/python" hreflang="ru"/>
    <link rel="alternate" href="https://refactoring.guru/uk/design-patterns/python" hreflang="uk"/>
    <link rel="alternate" href="https://refactoringguru.cn/de