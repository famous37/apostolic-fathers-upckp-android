# Апостольські мужі / Apostolic Fathers

Версія 2.0.1. Розробник: Василь Шлемко.

Українські тексти: переклад викладачів та аспірантів Київської православної богословської академії під редакцією Святійшого Патріарха Філарета (атрибуція оригінального застосунку). 26 текстів. Право на поширення українського перекладу необхідно документально підтвердити. Англійський корпус: 14 творів, Lightfoot–Harmer, 1891, CCEL, public domain.

- Автономне читання, пошук, закладки, теми, повноекранний режим, українська й англійська мови.
- Копіювання та поширення з автором, назвою твору та главою за наявності.
- Android 7+, target SDK 36, applicationId ua.famous37.apostolicfathers, постійний підпис.
- APK GitHub: щоденна перевірка оновлень; AAB Google Play: без зовнішнього оновлювача та мережевих дозволів.

## Збірка
JDK 17, Gradle 8.11.1, Android SDK 36. Перед збіркою: python3 tools/import_english.py. APK: gradle :app:assembleRelease. Play AAB: gradle -PplayDistribution=true :app:bundleRelease. Підпис release через налаштовані GitHub secrets. CI перевіряє відбиток підпису та регресії читача. Фізичний Android і Google Play internal testing потрібні перед production rollout.

Політика конфіденційності / Privacy policy: https://famous37.github.io/kalendar-upckp-android/privacy-apostolic-fathers.html
