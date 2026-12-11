/**
 * GA4 analytics (Firebase). One place for every event name the app sends.
 *
 * Privacy rule: never send URLs, titles, descriptions, search text, folder
 * names or custom tags. Only counts, booleans and auto-detected tags.
 * Analytics must never break the app, so every call swallows its errors.
 */

import {
  getAnalytics,
  logEvent,
  logScreenView,
} from "@react-native-firebase/analytics";

type Params = Record<string, string | number | boolean>;

function track(name: string, params?: Params): void {
  try {
    // Typed void but returns a promise at runtime; catch it either way.
    Promise.resolve(logEvent(getAnalytics(), name, params) as unknown).catch(() => {});
  } catch {
    // No Firebase app configured (e.g. iOS without GoogleService-Info.plist)
  }
}

export type LinkScreen = "home" | "folder" | "edit";

export const analytics = {
  screenView(screenName: string) {
    try {
      logScreenView(getAnalytics(), {
        screen_name: screenName,
        screen_class: screenName,
      }).catch(() => {});
    } catch {}
  },

  /** A link arrived through the Android share sheet */
  linkShareReceived(hasImage: boolean) {
    track("link_share_received", { has_image: hasImage });
  },
  /** A link was stored. `reviewed` = saved from the edit-before-save sheet */
  linkSaved(p: { reviewed: boolean; autoTag: string | null; inFolder: boolean }) {
    track("link_saved", {
      reviewed: p.reviewed,
      auto_tag: p.autoTag ?? "none",
      in_folder: p.inFolder,
    });
  },
  linkOpened() {
    track("link_opened");
  },
  linkShared(screen: LinkScreen) {
    track("link_shared", { screen });
  },
  linkDeleted(screen: LinkScreen) {
    track("link_deleted", { screen });
  },
  linkDeleteUndone(screen: LinkScreen) {
    track("link_delete_undone", { screen });
  },
  linkEdited(inFolder: boolean) {
    track("link_edited", { in_folder: inFolder });
  },
  tagFilterApplied() {
    track("tag_filter_applied");
  },

  folderCreated() {
    track("folder_created");
  },
  folderRenamed() {
    track("folder_renamed");
  },
  folderDeleted() {
    track("folder_deleted");
  },
  foldersReordered(count: number) {
    track("folders_reordered", { folder_count: count });
  },

  settingChanged(setting: string, value: boolean) {
    track("setting_changed", { setting, value: String(value) });
  },
  feedbackOpened() {
    track("feedback_opened");
  },

  /** Handled failures. `context` is a fixed code, never an error message. */
  error(context: string) {
    track("app_error", { context });
  },
};
