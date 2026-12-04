# Апостольські мужі / Apostolic Fathers

Актуальний реліз — 2.0.1. Розробник: Василь Шлемко.

[Останній реліз / Latest release](https://github.com/famous37/apostolic-fathers-upckp-android/releases/latest) · [Відгуки / Feedback](https://github.com/famous37/apostolic-fathers-upckp-android/issues)

Бібліотека ранньохристиянських писань апостольських мужів українською та англійською мовами. Автономне читання, пошук, закладки, повноекранний режим, налаштування оформлення, копіювання й поширення цитат із зазначенням автора та твору.

**English:** A bilingual library of early Christian writings of the Apostolic Fathers, with offline reading, search, bookmarks, fullscreen mode, reading themes, and quotation sharing with attribution. Signed APK and Google Play AAB are available in the latest release.

Українські тексти: переклад викладачів та аспірантів Київської православної богословської академії під редакцією Святійшого Патріарха Філарета (атрибуція оригінального застосунку). 26 текстів. Право на поширення українського перекладу необхідно документально підтвердити. Англійський корпус: 14 творів, Lightfoot–Harmer, 1891, CCEL, public domain.

- Автономне читання, пошук, закладки, теми, повноекранний режим, українська й англійська мови.
- Копіювання та поширення з автором, назвою твору та главою за наявності.
- Android 7+, target SDK 36, applicationId ua.famous37.apostolicfathers, постійний підпис.
- APK GitHub: щоденна перевірка оновлень; AAB Google Play: без зовнішнього оновлювача та мережевих дозволів.

## Збірка
JDK 17, Gradle 8.11.1, Android SDK 36. Перед збіркою: python3 tools/import_english.py. APK: gradle :app:assembleRelease. Play AAB: gradle -PplayDistribution=true :app:bundleRelease. Підпис release через налаштовані GitHub secrets. CI перевіряє відбиток підпису та регресії читача. Фізичний Android і Google Play internal testing потрібні перед production rollout.

Політика конфіденційності / Privacy policy: https://famous37.github.io/kalendar-upckp-android/privacy-apostolic-fathers.html
