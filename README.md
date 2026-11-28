# Lampa

Приложение полностью бесплатное и использует публичные ссылки для просмотра информации о фильмах, новинках, популярных фильмов и т.д. Вся доступная информация используется исключительно в познавательных целях, приложение не использует свои собственные серверы для распространения информации.

Исходники лампы доступны тут: https://github.com/yumata/lampa-source

#### Устройства
* LG WebOS
* Samsung Tizen
* MSX
* Android
* MacOS
* Windows

## Установка для MSX

На данный момент ручная установка, вам необходим свой собственный хостинг или локальный веб-сервер. 

1. Тут же нажмите на зеленую кнопку (Code) и выберите (Download ZIP) загрузите файлы на хостинг или веб-сервер.
2. Откройте файл `msx/start.json` и замените содержиое `{domain}` на свой домен или IP
3. Откройте MSX и выполните установку

## Запуск в Docker'е

1. Соберите образ `docker build --build-arg domain={domain} -t lampa . `
2. Запустите контейнер `docker run -p 8080:80 -d --restart unless-stopped -it --name lampa lampa`

## Building Android TV and Samsung Tizen apps

Open **Actions → Build Android TV and Samsung Tizen apps → Run workflow**,
enter the base URL of your Lampac server, and choose to build both packages,
only the Android APK, or only the Samsung Tizen 6 WGT. For example:
`http://192.168.1.50:9118`. Each completed package is uploaded as a run artifact.

The Android APK is built from the companion
[VicePolice/lampac-nextgen-app](https://github.com/VicePolice/lampac-nextgen-app)
project. The workflow restores its pinned Crosswalk library and verifies its
SHA-256 checksum because that library is not committed to the companion
repository. The Tizen WGT bundles this repository's Lampa web client and loads
`<entered server URL>/lampainit.js` for server-specific initialization. The
server itself is not bundled and must remain reachable by the TV.

To sign a WGT for a physical Samsung TV, add these repository Actions secrets:

| Secret | Value |
|---|---|
| `TIZEN_AUTHOR_CERT_BASE64` | Base64-encoded author `.p12` certificate |
| `TIZEN_AUTHOR_CERT_PASSWORD` | Author certificate password |
| `TIZEN_DISTRIBUTOR_CERT_BASE64` | Base64-encoded Samsung TV distributor `.p12` certificate |
| `TIZEN_DISTRIBUTOR_CERT_PASSWORD` | Distributor certificate password |
| `TIZEN_DISTRIBUTOR_CA_BASE64` | Base64-encoded distributor CA `.cer` file |

Without these secrets, the workflow creates a CI signing profile using the
Tizen SDK's default distributor certificate; that WGT is intended for emulator
testing and may not install on a physical TV. Keep signing keys in GitHub
Actions secrets; do not commit them to the repository.
