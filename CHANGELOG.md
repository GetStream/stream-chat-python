# Changelog

All notable changes to this project will be documented in this file. See [standard-version](https://github.com/conventional-changelog/standard-version) for commit guidelines.

### [4.34.2](https://github.com/GetStream/stream-chat-python/compare/v4.34.1...v4.34.2) (2026-12-27)


### Bug Fixes

* encode path segments in request urls ([#255](https://github.com/GetStream/stream-chat-python/issues/255)) ([9b16aae](https://github.com/GetStream/stream-chat-python/commit/9b16aae217b4f52d5146d37c19d079409591bba6))
* refuse an empty user id when creating a user token ([#256](https://github.com/GetStream/stream-chat-python/issues/256)) ([2352807](https://github.com/GetStream/stream-chat-python/commit/2352807f7bb469ad59a78ef9742899d338509a63))

### [4.34.1](https://github.com/GetStream/stream-chat-python/compare/v4.34.0...v4.34.1) (2026-11-16)


### Bug Fixes

* limit decompressed webhook payloads to 10 MiB ([#246](https://github.com/GetStream/stream-chat-python/issues/246)) ([7ba4932](https://github.com/GetStream/stream-chat-python/commit/7ba49326a41d8137e015d9c2a1fa88c2e03141f0))

## [4.34.0](https://github.com/GetStream/stream-chat-python/compare/v4.33.0...v4.34.0) (2026-10-29)


### Features

* add scheduled messages (CHA-5933) ([#242](https://github.com/GetStream/stream-chat-python/issues/242)) ([c2f4500](https://github.com/GetStream/stream-chat-python/commit/c2f45001ee11e05e4b96bcded8e9755c774d973e))


### Bug Fixes

* read rate limit headers case-insensitively ([#243](https://github.com/GetStream/stream-chat-python/issues/243)) ([24c93b2](https://github.com/GetStream/stream-chat-python/commit/24c93b2da80d9261047c8bf8bb19b46d34db612f))

## [4.33.0](https://github.com/GetStream/stream-chat-python/compare/v4.32.0...v4.33.0) (2026-09-10)


### Features

* add skip_truncate to channel delete ([#236](https://github.com/GetStream/stream-chat-python/issues/236)) ([610523b](https://github.com/GetStream/stream-chat-python/commit/610523bf78a09c94b2fd3fc045d667ff58eefff3))


### Bug Fixes

* **ci:** grant contents write to the release job ([#237](https://github.com/GetStream/stream-chat-python/issues/237)) ([4c7834d](https://github.com/GetStream/stream-chat-python/commit/4c7834d2e22dc7f5302ca9b2af5326c9175a07c7))

## [4.32.0](https://github.com/GetStream/stream-chat-python/compare/v4.31.0...v4.32.0) (2026-05-15)


### Features

* **webhooks:** verify_and_parse_* API for compressed payloads (CHA-3071) ([#230](https://github.com/GetStream/stream-chat-python/issues/230)) ([2872cb4](https://github.com/GetStream/stream-chat-python/commit/2872cb4ae2d302d3cc223913641f5e5604018e59))

## [4.31.0](https://github.com/GetStream/stream-chat-python/compare/v4.30.1...v4.31.0) (2026-02-27)


### Features

* remove filterTags from channel batch update API ([#224](https://github.com/GetStream/stream-chat-python/issues/224)) ([e2c5c23](https://github.com/GetStream/stream-chat-python/commit/e2c5c2359471ba85d365eb6b2cb8cdc6dce94467))

### [4.30.1](https://github.com/GetStream/stream-chat-python/compare/v4.30.0...v4.30.1) (2026-02-16)


### Features

* add query_team_usage_stats API for multi-tenant metrics ([#221](https://github.com/GetStream/stream-chat-python/issues/221)) ([edd67a0](https://github.com/GetStream/stream-chat-python/commit/edd67a0396bd5f546e5d3d0c368398103a039066))

## [4.30.0](https://github.com/GetStream/stream-chat-python/compare/v4.29.0...v4.30.0) (2026-02-04)


### Features

* [CHA-1699] add Future Channel Bans support ([#217](https://github.com/GetStream/stream-chat-python/issues/217)) ([2ee3f97](https://github.com/GetStream/stream-chat-python/commit/2ee3f97abc35139225b171e0352c60e7d903e8f6))

## [4.29.0](https://github.com/GetStream/stream-chat-python/compare/v4.27.0...v4.29.0) (2026-01-19)


### Features

* add batch updates support ([#216](https://github.com/GetStream/stream-chat-python/issues/216)) ([cdd180c](https://github.com/GetStream/stream-chat-python/commit/cdd180c918d24884a86f1407207b72b94386a931))
* add message_timestamp option to MarkUnread ([#211](https://github.com/GetStream/stream-chat-python/issues/211)) ([1e239cd](https://github.com/GetStream/stream-chat-python/commit/1e239cd0688027442e169c968e63ef21e1a3c018))

## [4.28.0](https://github.com/GetStream/stream-chat-python/compare/v4.27.0...v4.28.0) (2025-11-13)


### Features

* add message_timestamp option to MarkUnread ([#211](https://github.com/GetStream/stream-chat-python/issues/211)) ([1e239cd](https://github.com/GetStream/stream-chat-python/commit/1e239cd0688027442e169c968e63ef21e1a3c018))

## [4.27.0](https://github.com/GetStream/stream-chat-python/compare/v4.26.0...v4.27.0) (2025-11-12)


### Features

* add filter tags to channels ([#210](https://github.com/GetStream/stream-chat-python/issues/210)) ([85d7a38](https://github.com/GetStream/stream-chat-python/commit/85d7a38fb99067259a1944956aa0c5eed285f909))
* add hide_history_before option for adding members ([#208](https://github.com/GetStream/stream-chat-python/issues/208)) ([0c96e70](https://github.com/GetStream/stream-chat-python/commit/0c96e703c7365b6abad4710a684e0e9aaada8790))
* Added Delete for me support on behalf of a user ([#204](https://github.com/GetStream/stream-chat-python/issues/204)) ([c911a8b](https://github.com/GetStream/stream-chat-python/commit/c911a8b3126b74ff2104edb4be373a9c8465d179))
* support members_template property for campaigns ([#209](https://github.com/GetStream/stream-chat-python/issues/209)) ([21997ee](https://github.com/GetStream/stream-chat-python/commit/21997ee97c64f496e71f28de5c9aeb225856254f))


### Bug Fixes

* failing webhook and blocklist tests ([#207](https://github.com/GetStream/stream-chat-python/issues/207)) ([bd46569](https://github.com/GetStream/stream-chat-python/commit/bd46569c2d59572b2ca3198a876b5f8b7debd8cb))

## [4.26.0](https://github.com/GetStream/stream-chat-python/compare/v4.25.0...v4.26.0) (2025-07-08)

## [4.25.0](https://github.com/GetStream/stream-chat-python/compare/v4.24.0...v4.25.0) (2025-06-18)


### Bug Fixes

* add block user methods ([#199](https://github.com/GetStream/stream-chat-python/issues/199)) ([6364604](https://github.com/GetStream/stream-chat-python/commit/6364604e6ce17491e66c7b2e68b197e5de0ec25c))
* make sure we don't have left over users and channels ([#197](https://github.com/GetStream/stream-chat-python/issues/197)) ([564e947](https://github.com/GetStream/stream-chat-python/commit/564e94741a7069e26670c57bb3183e41db1c955e))

## [4.24.0](https://github.com/GetStream/stream-chat-python/compare/v4.23.0...v4.24.0) (2025-04-07)

## [4.23.0](https://github.com/GetStream/stream-chat-python/compare/v4.22.0...v4.23.0) (2025-03-11)

## [4.22.0](https://github.com/GetStream/stream-chat-python/compare/v4.21.0...v4.22.0) (2025-02-18)

## [4.21.0](https://github.com/GetStream/stream-chat-python/compare/v4.20.0...v4.21.0) (2025-02-11)

## [4.20.0](https://github.com/GetStream/stream-chat-python/compare/v4.19.0...v4.20.0) (2024-12-07)

## [4.19.0](https://github.com/GetStream/stream-chat-python/compare/v4.18.0...v4.19.0) (2024-09-05)

## [4.18.0](https://github.com/GetStream/stream-chat-python/compare/v4.17.0...v4.18.0) (2024-07-03)


### Features

* Add support for mark_unread msg or thread ([#172](https://github.com/GetStream/stream-chat-python/issues/172)) ([1981ab7](https://github.com/GetStream/stream-chat-python/commit/1981ab7e75dcbf5d13ef105dfae50d46a8e39d70))

## [4.17.0](https://github.com/GetStream/stream-chat-python/compare/v4.16.0...v4.17.0) (2024-05-29)


### Features

* add support for undeleting messages ([#162](https://github.com/GetStream/stream-chat-python/issues/162)) ([c1da19d](https://github.com/GetStream/stream-chat-python/commit/c1da19d3915c455f9c0cf37434ffbeac4e9a09b0))

## [4.16.0](https://github.com/GetStream/stream-chat-python/compare/v4.15.0...v4.16.0) (2024-05-17)


### Features

* new API endpoint query_message_history ([#168](https://github.com/GetStream/stream-chat-python/issues/168)) ([f3f4c9f](https://github.com/GetStream/stream-chat-python/commit/f3f4c9fe1ad94fd11065bf742664fb69339df757))

## [4.15.0](https://github.com/GetStream/stream-chat-python/compare/v4.14.0...v4.15.0) (2024-03-19)


### Features

* support all_users & all_sender_channels for segment ([#164](https://github.com/GetStream/stream-chat-python/issues/164)) ([7d57dcc](https://github.com/GetStream/stream-chat-python/commit/7d57dcc6e603863140588f5e02927a13e4c0f595))

## [4.14.0](https://github.com/GetStream/stream-chat-python/compare/v4.13.0...v4.14.0) (2024-03-08)


### Features

* add support for show_deleted_message in getMessage ([#161](https://github.com/GetStream/stream-chat-python/issues/161)) ([e42aa94](https://github.com/GetStream/stream-chat-python/commit/e42aa94fe8aac489a33f288479c08e5f31d7e6d8))

## [4.13.0](https://github.com/GetStream/stream-chat-python/compare/v4.12.1...v4.13.0) (2024-03-01)

### [4.12.1](https://github.com/GetStream/stream-chat-python/compare/v4.12.0...v4.12.1) (2024-02-27)

## [4.12.0](https://github.com/GetStream/stream-chat-python/compare/v4.11.0...v4.12.0) (2024-02-23)

## [4.11.0](https://github.com/GetStream/stream-chat-python/compare/v4.10.0...v4.11.0) (2023-11-23)


### Features

* Add type field support on create_blocklist() ([#149](https://github.com/GetStream/stream-chat-python/issues/149)) ([786a50c](https://github.com/GetStream/stream-chat-python/commit/786a50cf1b4d56071a11a5d3bf91fe5e0b8fba75))

## [4.10.0](https://github.com/GetStream/stream-chat-python/compare/v4.9.0...v4.10.0) (2023-10-26)


### Features

* sns ([#147](https://github.com/GetStream/stream-chat-python/issues/147)) ([616206e](https://github.com/GetStream/stream-chat-python/commit/616206ec62ab96a3d2e4f6468ce17888ccd3fbb9))

## [4.9.0](https://github.com/GetStream/stream-chat-python/compare/v4.8.0...v4.9.0) (2023-07-20)


### Features

* pending messages ([#143](https://github.com/GetStream/stream-chat-python/issues/143)) ([c9445d3](https://github.com/GetStream/stream-chat-python/commit/c9445d32c7c6759b49c02632078783052e1cc7b6))

## [4.8.0](https://github.com/GetStream/stream-chat-python/compare/v4.7.0...v4.8.0) (2023-05-03)


### Features

* add multi user mute/unmute ([#140](https://github.com/GetStream/stream-chat-python/issues/140)) ([2a9ebd7](https://github.com/GetStream/stream-chat-python/commit/2a9ebd7d9d7b20445e1040467737b37b67900e2b))

## [4.7.0](https://github.com/GetStream/stream-chat-python/compare/v4.6.0...v4.7.0) (2023-03-29)


### Features

* enable creation of channels with query options ([#137](https://github.com/GetStream/stream-chat-python/issues/137)) ([e33ae40](https://github.com/GetStream/stream-chat-python/commit/e33ae40d2680ad0a16ed84cdc582031d18e23c6f))

## [4.6.0](https://github.com/GetStream/stream-chat-python/compare/v4.5.0...v4.6.0) (2022-11-08)


### Features

* add restore_users ([#134](https://github.com/GetStream/stream-chat-python/issues/134)) ([0d57324](https://github.com/GetStream/stream-chat-python/commit/0d573241b6d4942c60def4fb076f33a662ad4ae5))

## [4.5.0](https://github.com/GetStream/stream-chat-python/compare/v4.4.2...v4.5.0) (2022-09-07)


### Features

* add gdpr flag for campaign deletion ([#132](https://github.com/GetStream/stream-chat-python/issues/132)) ([5dc0c2e](https://github.com/GetStream/stream-chat-python/commit/5dc0c2e4bda97a5ee8f67c28eca89244bfeb5333))

### [4.4.2](https://github.com/GetStream/stream-chat-python/compare/v4.4.1...v4.4.2) (2022-08-22)

### [4.4.1](https://github.com/GetStream/stream-chat-python/compare/v4.4.0...v4.4.1) (2022-08-17)

## [4.4.0](https://github.com/GetStream/stream-chat-python/compare/v4.3.0...v4.4.0) (2022-08-17)


### Features

* add new campaign endpoints ([#123](https://github.com/GetStream/stream-chat-python/issues/123)) ([a63992f](https://github.com/GetStream/stream-chat-python/commit/a63992faf1cd1ca530cc1b290e2afd28f451a06e))


### Bug Fixes

* handle broken rate limit as best effort ([#126](https://github.com/GetStream/stream-chat-python/issues/126)) ([683529d](https://github.com/GetStream/stream-chat-python/commit/683529d6684454434580c8d6768e7dd541bfa86c))

## [4.3.0](https://github.com/GetStream/stream-chat-python/compare/v4.2.2...v4.3.0) (2022-05-30)


### Features

* **import:** add import endpoints ([#121](https://github.com/GetStream/stream-chat-python/issues/121)) ([44d1a6a](https://github.com/GetStream/stream-chat-python/commit/44d1a6a9b3bd9c29cbbcc8ac3500598de01f1897))

### [4.2.2](https://github.com/GetStream/stream-chat-python/compare/v4.2.1...v4.2.2) (2022-05-10)


### Features

* **verify_webhook:** bytes as signature header ([#119](https://github.com/GetStream/stream-chat-python/issues/119)) ([1658d0b](https://github.com/GetStream/stream-chat-python/commit/1658d0b2374a7edc2b9c006f4af3171e3ee85965))

### [4.2.1](https://github.com/GetStream/stream-chat-python/compare/v4.2.0...v4.2.1) (2022-04-21)

### Features

* add documentation to public methods ([#111](https://github.com/GetStream/stream-chat-python/issues/111)) ([758faa4](https://github.com/GetStream/stream-chat-python/commit/758faa475cd801c3fdecc1759b30b72629fc7786))

## [4.2.0](https://github.com/GetStream/stream-chat-python/compare/v4.1.0...v4.2.0) (2022-04-08)


### Features

* add custom event endpoint ([#103](https://github.com/GetStream/stream-chat-python/issues/103)) ([b619130](https://github.com/GetStream/stream-chat-python/commit/b61913091409f4aba2f8fa2b0f2fe97ed6da9ab0))
* add device fields ([#107](https://github.com/GetStream/stream-chat-python/issues/107)) ([3b582f5](https://github.com/GetStream/stream-chat-python/commit/3b582f51e5b9f81e618f0a6a5e81356bebc9bb3f))
* add options to export channel ([#100](https://github.com/GetStream/stream-chat-python/issues/100)) ([82f07ff](https://github.com/GetStream/stream-chat-python/commit/82f07ff5364dd1a5ee8be1b5f983cf156dcc84f3))
* add provider management ([#106](https://github.com/GetStream/stream-chat-python/issues/106)) ([9710a90](https://github.com/GetStream/stream-chat-python/commit/9710a9099d6c3d2e73a347aada07aabf4f4515d4))
* set keepalive timeout to 59s ([#101](https://github.com/GetStream/stream-chat-python/issues/101)) ([e7707ea](https://github.com/GetStream/stream-chat-python/commit/e7707ea9d500e3eb48dac38f08b2c8c33db456d3))
* swappable http client ([#102](https://github.com/GetStream/stream-chat-python/issues/102)) ([1343f43](https://github.com/GetStream/stream-chat-python/commit/1343f43caf82e415fccc6f82e8db1f42a0ca969b))
* **upser_user:** deprecated update_user in favor of upsert_user ([#109](https://github.com/GetStream/stream-chat-python/issues/109)) ([0b2a8aa](https://github.com/GetStream/stream-chat-python/commit/0b2a8aa627f386da8bcaa6a2b11e8ebe91f36f22))


### Bug Fixes

* report_id is is a uuid ([#105](https://github.com/GetStream/stream-chat-python/issues/105)) ([c4a5e24](https://github.com/GetStream/stream-chat-python/commit/c4a5e24fc658a9cebcf17ed9e3200b10f6caf94b))

## [4.1.0](https://github.com/GetStream/stream-chat-python/compare/v4.0.0...v4.1.0) (2022-01-20)


### Features

* add full feature parity ([#98](https://github.com/GetStream/stream-chat-python/issues/98)) ([02ea360](https://github.com/GetStream/stream-chat-python/commit/02ea3602df45ec6ff0a34f27cc3b2ecdb8c33faa))

## [4.0.0](https://github.com/GetStream/stream-chat-python/compare/v3.17.0...v4.0.0) (2022-01-18)


### Features

* Add ratelimit info to response object, Plus remove Python 3.6 support ([c472c0b](https://github.com/GetStream/stream-chat-python/commit/c472c0b7c43d7741a092d29920a1d31a413e9dc0))
> The returned response objects are instances of `StreamResponse` class. It inherits from `dict`, so it's fully backward compatible. Additionally, it provides other benefits such as rate limit information (`resp.rate_limit()`), response headers (`resp.headers()`) or status code (`resp.status_code()`).

## [3.17.0](https://github.com/GetStream/stream-chat-python/compare/v3.16.0...v3.17.0) (2022-01-06)

- Add options support into channel truncate
- Add options support into add members
- Add type hints
- Add internal flag report query and review endpoint support
- Improve tests and docs

## Nov 15, 2021 - 3.16.0

- Add support for assign_roles feature

## Nov 12, 2021 - 3.15.0

- Add update message partial support
- Add pin message and unpin message helpers

## Nov 1, 2021 - 3.14.0

- Add support for async endpoints
  - get_task
  - delete_users
  - delete_channels
- Add support for permissions v2
- Add convenience helpers for shadow ban
- Use json helper for unmarshal response in async
- Add support for Python 3.10

## Sep 14, 2021 - 3.13.1

- Tweak connection pool configuration for idle timeouts

## Sep 7, 2021 - 3.13.0

- Add optional message into member updates

## Aug 31, 2021 - 3.12.2

- Use post instead of get requests in query channels

## Aug 24, 2021 - 3.12.1

- Add namespace for ease of use and consistency in campaign update endpoints.

## Aug 23, 2021 - 3.12.0

- Add support for channel exports.

## Aug 20, 2021 - 3.11.2

- Set base url to edge, there is no need to set a region anymore.
- Fix file uploads from a local file.

## Aug 19, 2021 - 3.11.1

- Fix base path for listing campaigns

## Jul 5, 2021 - 3.11.0

- Update existing permission related API (/roles and /permissions endpoints)

## Jul 2, 2021 - 3.10.0

- Add support for campaign API (early alpha, can change)

## Jul 1, 2021 - 3.9.0

- Add support for search improvements (i.e. next, prev, sorting, more filters)

## May 26, 2021 - 3.8.0

- Add query_message_flags endpoint support
- Add token revoke support
- Run CI sequentially for different Python versions
- Drop codecov

## March 10, 2021 - 3.7.0

- Add get_rate_limits endpoint support

## March 10, 2021 - 3.6.0

- Add custom permission/role lifecycle endpoints

## February 26, 2021 - 3.5.0

- Support additional claims for jwt token generation

## February 22, 2021 - 3.4.0

- Add channel mute/unmute for a user

## February 22, 2021 - 3.3.0

- Add options to send message
  - for example to silence push notification on this message: `channel.send_message({"text": "hi"}, user_id, skip_push=True)`

## February 9, 2021 - 3.2.1

- Drop brotli dependency in async, causes install issues in Darwin
  - upstream needs updates

## February 8, 2021 - 3.2.0

- Add channel partial update

## January 22, 2021 - 3.1.1

- Bump pyjwt to 2.x

## January 5, 2021 - 3.1.0

- Add check SQS helper

## December 17, 2020 - 3.0.1

- Use f strings internally
- Use github actions and CI requirements to setup

## December 9, 2020 - 3.0.0

- Add async version of the client
- Make double invite accept/reject noop

## November 12, 2020 - 2.0.0

- Drop Python 3.5 and add 3.9

## November 12, 2020 - 1.7.1

- Normalize sort parameter in query endpoints

## October 20, 2020 - 1.7.0

- Added support for blocklists

## September 24, 2020 - 1.6.0

- Support for creating custom commands

## September 10, 2020 - 1.5.0

- Support for query members
- Prefer literals over constructors to simplify code

## July 23, 2020 - 1.4.0

- Support timeout while muting a user

## June 23, 2020 - 1.3.1

- Set a generic user agent for file/image get to prevent bot detection

## Apr 28, 2020 - 1.3.0

- Drop six dependency
  - `verify_webhook` is affected and expects bytes for body parameter
- Add 3.8 support

## Apr 17, 2020 - 1.2.2

- Fix version number

## Apr 17, 2020 - 1.2.1

- Allow to override client.base_url

## Mar 29, 2020 - 1.2.0

- Add support for invites

## Mar 29, 2020 - 1.1.1

- Fix client.create_token: returns a string now

## Mar 3, 2020 - 1.1.

- Add support for client.get_message

## Nov 7, 2019 - 1.0.2

- Bump crypto requirements

## Oct 21th, 2019 - 1.0.1

- Fixed app update method parameter passing

## Oct 19th, 2019 - 1.0.0

- Added support for user partial update endpoint
