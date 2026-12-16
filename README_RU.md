<p align="center"><img src="docs/assets/banner.svg" alt="OP-2.2 Android" width="100%"></p>

# OP-2.2 Android

[English](README.md) · [Сборки](https://github.com/roxas458/OP-2.2-Android/actions) · [План развития](ROADMAP.md)

Неофициальная некоммерческая нативная адаптация ОП-2.2 для Android ARM64 на основе OGSR 2. Цель — запуск оригинальных игровых ресурсов без эмуляции Windows.

## Состояние

- В CI №8 успешно завершена линковка ARM64 libmain.so; 19 тестов пройдено.
- Проверка системной зависимости SDL2 пройдена в сборке №9.
- Упаковка игровой APK и состав нативных библиотек подтверждены в сборке №9; файл не опубликован. Запуск меню и совместимость с ОП-2.2 пока не проверены.
- Бинарные файлы движка не публикуются до завершения лицензионной проверки.

## Архитектура

OGSR 2 / X-Ray, Android NDK, SDL2, Vulkan, OpenAL Soft, LuaJIT и Luabind. Исходники зависимостей загружаются в локальный кэш по фиксированным ревизиям из [манифеста](upstream/sources.json). Полная самостоятельная интеграция OpenXRay, X-Ray Oxygen и GL4ES пока не заявляется.

## Сборка и тестирование

Требования: Linux, Android SDK 34, NDK 27.3.13750724, JDK 17, CMake 3.24+, Ninja, Git, Python 3, Gradle 8.7 и компилятор C/C++ для хоста. Настройте ANDROID_HOME.

```bash
python3 -m unittest discover -s tests -v
bash tools/build_engine.sh
bash tools/stage_runtime.sh
gradle :app:assembleExperimentalDebug
```

Диагностическая APK собирается отдельно командой `gradle :app:assembleDiagnosticDebug` и не содержит движок. В 0.2.3 добавлен импорт выбранных игровых данных без перезаписи и подготовка fsgame.ltx. Оригинальные игровые файлы не входят в репозиторий. Для экспериментального запуска нужны законно полученные ресурсы; подробности в [основной инструкции](README.md#original-game-data).

## Авторство и лицензии

Владелец и сопровождающий Android-адаптации — [roxas458](https://github.com/roxas458). Авторство исходных проектов сохраняется. MIT применяется только к оригинальным материалам, на которые у сопровождающего есть права; движок и сторонние компоненты сохраняют свои условия.

[Область лицензии](LICENSE_SCOPE.md) · [Сторонние авторы](THIRD_PARTY_NOTICES.md) · [Условия публикации сборок](docs/LICENSE_RELEASE_GATE.md)

## Получение APK через GitHub Actions

После выполнения условий [лицензионного аудита](docs/LICENSE_RELEASE_GATE.md) откройте Actions → Native ARM64 engine attempt → Run workflow, выберите main и включите upload_experimental_apk. При успешной сборке появится артефакт OP-2.2-Android-ARM64-experimental. Автоматические сборки по push по-прежнему сохраняют только диагностику. В публичном репозитории артефакт доступен другим авторизованным пользователям GitHub.
