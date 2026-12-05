# Апостольські мужі / Apostolic Fathers

Актуальний реліз «Апостольських мужів» — **2.0.2 Stable (release workflow)**. Розробник: Василь Шлемко.

**[Читати у браузері / Read online](https://famous37.github.io/apostolic-fathers-upckp-android/)** · [Android APK / Releases](https://github.com/famous37/apostolic-fathers-upckp-android/releases/tag/v2.0.2) · [Реліз 2.0.2 / Release 2.0.2](https://github.com/famous37/apostolic-fathers-upckp-android/releases/tag/v2.0.2) · [Відгуки / Feedback](https://github.com/famous37/apostolic-fathers-upckp-android/issues)

Бібліотека ранньохристиянських писань апостольських мужів українською та англійською мовами. Автономне читання, пошук, закладки, повноекранний режим, налаштування оформлення, копіювання й поширення цитат із зазначенням автора та твору.

**English:** A bilingual library of early Christian writings of the Apostolic Fathers, with offline reading, search, bookmarks, fullscreen mode, reading themes, and quotation sharing with attribution. Signed APK and Google Play AAB are available in the latest release.

Українські тексти: переклад викладачів та аспірантів Київської православної богословської академії під редакцією Святійшого Патріарха Філарета (атрибуція оригінального застосунку). 26 текстів. Право на поширення українського перекладу необхідно документально підтвердити. Англійський корпус: 14 творів, Lightfoot–Harmer, 1891, CCEL, public domain.

- Автономне читання, пошук, закладки, теми, повноекранний режим, українська й англійська мови.
- Копіювання та поширення з автором, назвою твору та главою за наявності.
- Android 7+, target SDK 36, applicationId ua.famous37.apostolicfathers, постійний підпис.
- APK GitHub: щоденна перевірка оновлень; AAB Google Play: без зовнішнього оновлювача та мережевих дозволів.

## ΙΧΘΥΣ — символ риби / The fish symbol

**Ἰησοῦς Χριστὸς Θεοῦ Υἱὸς Σωτήρ** — Ісус Христос, Син Божий, Спаситель / Jesus Christ, Son of God, Saviour.

Іконка є сучасною стилізацією давньохристиянського символу. У розділі «Про застосунок» наведено його христологічне та хрещальне значення, біблійні паралелі й свідчення ранньохристиянських авторів. / The icon is a modern stylisation of the early Christian fish symbol. The About section explains its Christological and baptismal meaning and historical witnesses.

- [Климент Олександрійський / Clement of Alexandria, Paedagogus III.11](https://www.newadvent.org/fathers/02093.htm)
- [Тертуліан / Tertullian, De baptismo 1 (Latin / English)](https://www.tertullian.org/articles/evans_bapt/evans_bapt_text_trans.htm)
- [Августин / Augustine, De civitate Dei XVIII.23](https://www.newadvent.org/fathers/120118.htm)

## Браузерна версія / Web edition

[Відкрити бібліотеку / Open library](https://famous37.github.io/apostolic-fathers-upckp-android/)

Адаптивний читач із повними українським та англійським корпусами підписаного APK 2.0.2, пошуком, локальними закладками, налаштуваннями, повноекранним читанням та офлайн-кешем після першого повного завантаження. Можна встановити як PWA. Без реклами та реєстрації.

Responsive reader with the same 26 Ukrainian texts and 14 English works as the published APK, local bookmarks and preferences, search, fullscreen reading and offline caching. Installable as a PWA.

[Політика вебверсії / Web privacy policy](https://famous37.github.io/apostolic-fathers-upckp-android/privacy.html)

Вебзбірка перевіряє SHA-256 опублікованого APK та цілісність корпусу; вебверсія використовує ресурси підписаного релізу. / Web build verifies the published APK SHA-256 and corpus integrity; the web edition uses the signed release assets.

## Збірка
JDK 17, Gradle 8.11.1, Android SDK 36. Перед збіркою: python3 tools/import_english.py. APK: gradle :app:assembleRelease. Play AAB: gradle -PplayDistribution=true :app:bundleRelease. Підпис release через налаштовані GitHub secrets. CI перевіряє відбиток підпису та регресії читача. Фізичний Android і Google Play internal testing потрібні перед production rollout.

Політика конфіденційності / Privacy policy: https://famous37.github.io/kalendar-upckp-android/privacy-apostolic-fathers.html
