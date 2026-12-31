# Changelog

## [1.2.0](https://github.com/ascalotoru/hispamula-indexer/compare/v1.1.2...v1.2.0) (2026-12-31)


### Features

* servir feed rss de novedades con fecha real ([05745c8](https://github.com/ascalotoru/hispamula-indexer/commit/05745c8d9c13906ad5981e07df02cb203bcc62ce))
* servir feed rss de novedades con fecha real ([0004b15](https://github.com/ascalotoru/hispamula-indexer/commit/0004b15ef5ae78b2825d552ace291f48e5888a0e))

## [1.1.2](https://github.com/ascalotoru/hispamula-indexer/compare/v1.1.1...v1.1.2) (2026-12-29)


### Bug Fixes

* normalizar etiquetas de calidad para Sonarr y Radarr ([db3cef0](https://github.com/ascalotoru/hispamula-indexer/commit/db3cef0c04bec5e48f0b5f01651b985931d006dd))

## [1.1.1](https://github.com/ascalotoru/hispamula-indexer/compare/v1.1.0...v1.1.1) (2026-11-22)


### Bug Fixes

* incluir el año en el nombre del magnet para el import de Radarr ([35f0244](https://github.com/ascalotoru/hispamula-indexer/commit/35f02449bbe9b21fd39ddd267f64e0720dfb6373))

## [1.1.0](https://github.com/ascalotoru/hispamula-indexer/compare/v1.0.4...v1.1.0) (2026-11-22)


### Features

* exponer estado de caché con /status ([39d3bbd](https://github.com/ascalotoru/hispamula-indexer/commit/39d3bbd5b0f45c6e3261d15743446da1f8215100))


### Bug Fixes

* añadir el año de la ficha al título de las películas ([11ba0ec](https://github.com/ascalotoru/hispamula-indexer/commit/11ba0ec875192f8a18b785a6df48bdbc3cf06497))
* fijar runner a ubuntu-24.04 por la falta de Python 3.12.9 en 26.04 ([4834c77](https://github.com/ascalotoru/hispamula-indexer/commit/4834c7717d325dc2927cb6d020d64323bea24b2c))

## [1.0.4](https://github.com/ascalotoru/hispamula-indexer/compare/v1.0.3...v1.0.4) (2026-10-12)


### Bug Fixes

* acotar el RSS sync para no agotar el timeout de los *arr ([764091d](https://github.com/ascalotoru/hispamula-indexer/commit/764091dd9431e5ce5fcedcafe020b17b75eab56a))

## [1.0.3](https://github.com/ascalotoru/hispamula-indexer/compare/v1.0.2...v1.0.3) (2026-10-12)


### Bug Fixes

* emitir magnet compatible con aMulerr en el feed ([700dc5d](https://github.com/ascalotoru/hispamula-indexer/commit/700dc5d90281a898868579b6b91220c43f44297f))

## [1.0.2](https://github.com/ascalotoru/hispamula-indexer/compare/v1.0.1...v1.0.2) (2026-10-12)


### Bug Fixes

* cachear búsquedas y fichas para evitar el timeout del RSS sync ([718155f](https://github.com/ascalotoru/hispamula-indexer/commit/718155fd601e3a712a946a4dc10d4532a8402ac4))
* ignorar el año final en la búsqueda ([755a2cd](https://github.com/ascalotoru/hispamula-indexer/commit/755a2cdd0982a90c16c2c9b9b470d5e9976c3592))

## [1.0.1](https://github.com/ascalotoru/hispamula-indexer/compare/v1.0.0...v1.0.1) (2026-10-12)


### Bug Fixes

* incluir enlaces de publicaciones legacy en el detalle ([d76ef39](https://github.com/ascalotoru/hispamula-indexer/commit/d76ef39cb63887d5396df0ba84da54971c1f441c))

## 1.0.0 (2026-10-11)


### Features

* enlazar cada resultado con su ficha en hispamula ([a6b954a](https://github.com/ascalotoru/hispamula-indexer/commit/a6b954aa6dd1d9364ed3de8292ab08c78e2ab6fd))
* exponer calidad en el feed Torznab (título, subcategorías Newznab y size) ([1d62bd2](https://github.com/ascalotoru/hispamula-indexer/commit/1d62bd2c149441f9cbb9fd7e3aaf8f9bfb8db14d))
* exponer versión real en el caps ([1725c78](https://github.com/ascalotoru/hispamula-indexer/commit/1725c78190bd77fc9f75a35ac2c9890313743943))
* hispamula torznab indexer (eMule links) ([e43c2de](https://github.com/ascalotoru/hispamula-indexer/commit/e43c2de2eabff3fa8a9030d50a8d06a524c09724))
* releases semánticos con GitHub Releases ([817e5a0](https://github.com/ascalotoru/hispamula-indexer/commit/817e5a0f7947b8f25f77b1df573355eff9c56a24))


### Bug Fixes

* accept /, /api and /api/api; drop lxml dependency ([ed969b9](https://github.com/ascalotoru/hispamula-indexer/commit/ed969b98526dd063895f3dbaae80dbf23802b224))
* activar el bump de versiones de release-please ([80c162f](https://github.com/ascalotoru/hispamula-indexer/commit/80c162f39dad1328feff507a628c305f47c3d7bc))
* add pubDate to torznab items ([69f97c6](https://github.com/ascalotoru/hispamula-indexer/commit/69f97c614b64440227470be031ebde41e3319c4f))
* corregir config de release-please ([5a6d404](https://github.com/ascalotoru/hispamula-indexer/commit/5a6d4042e3a5c962bee92139b2e95f460ba0cacc))
* corregir config de release-please (nombre y packages) ([bfa0842](https://github.com/ascalotoru/hispamula-indexer/commit/bfa08424ba8dd41d8c0d18eebbd52737e1fc5a50))
* detectar tipo Serie/Película por el párrafo Género (categorías 2000/5000) ([0cb9a41](https://github.com/ascalotoru/hispamula-indexer/commit/0cb9a41b3d4d4ee1131d84d923943086577011c6))
* usar anotación x-release-please-version para el bump ([6ab22ff](https://github.com/ascalotoru/hispamula-indexer/commit/6ab22ff47457f62dc1fdaba531ca89f408f50a99))
