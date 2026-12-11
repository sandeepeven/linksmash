# Android CI/CD

`.github/workflows/android.yml` runs these lanes. Fastlane is pinned in `Gemfile.lock`; always run it with `bundle exec`.

| When | What runs |
|---|---|
| Pull request to `main`, push to `main` | Typecheck, then `fastlane android verify`: a release APK signed with the debug key. Catches JS bundling and native build breaks. The APK is attached to the run. |
| Push a tag `vX.Y.Z`, or run the workflow by hand | Typecheck, then `fastlane android internal`: a signed AAB uploaded to the Play Console **internal** track. The AAB is attached to the run. |

## Releasing

1. Bump `version` in `app.config.js` (for example `1.2.0`) and merge to `main`.
2. Tag the merge commit and push: `git tag v1.2.0 && git push origin v1.2.0`.
3. The lane checks the tag matches `app.config.js`, sets `versionCode` to one more than the highest on any Play track, builds, signs and uploads.
4. Promote the release from internal to production in Play Console.

## One-time setup: GitHub secrets

Settings > Secrets and variables > Actions > New repository secret:

| Secret | Value |
|---|---|
| `UPLOAD_KEYSTORE_BASE64` | `base64 -i upload.jks \| pbcopy`: the upload keystore Play knows (download it from EAS with `eas credentials` if EAS made it) |
| `UPLOAD_KEYSTORE_PASSWORD` | Keystore password |
| `UPLOAD_KEY_ALIAS` | Key alias |
| `UPLOAD_KEY_PASSWORD` | Key password |
| `PLAY_STORE_JSON_KEY_BASE64` | `base64 -i play-service-account.json \| pbcopy`: a Google Cloud service account key, invited in Play Console > Users and permissions with release rights for this app |
| `EXPO_PUBLIC_LINKPREVIEW_API_KEY` | Optional. Without it the LinkPreview fallback is skipped. |

Until the app's first release is published in Play Console, add a repository **variable** `PLAY_RELEASE_STATUS` = `draft`.

## Running locally

```bash
bundle install
bundle exec fastlane android verify

UPLOAD_KEYSTORE_PATH=~/Documents/keys/linkwell-keys/upload.jks UPLOAD_KEYSTORE_PASSWORD=... \
UPLOAD_KEY_ALIAS=... UPLOAD_KEY_PASSWORD=... \
bundle exec fastlane android internal
```

Locally the Play service account key is read from `~/Documents/keys/linkwell-keys/play-service-account.json`, outside the repo. Set `PLAY_STORE_JSON_KEY_PATH` to use a different file.

Keystores and service-account keys never go in the repo (`*.jks` and `fastlane/*.json` are ignored).
