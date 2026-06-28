#!/usr/bin/osascript -l JavaScript

ObjC.import("stdlib");

const BTT = Application("BetterTouchTool");
BTT.includeStandardAdditions = true;

const triggerName = "Pixel API 余额";
const repoDir = $.getenv("AI_PIXEL_TOUCHBAR_DIR") || $.getenv("PWD");
const script = `cd "${repoDir}"\n/usr/bin/python3 ./ai_pixel_touchbar.py show`;

try {
  BTT.delete_triggers({
    trigger_id: 642,
    trigger_app_bundle_identifier: "BT.G",
  });
} catch (error) {
  // Older BTT versions may not expose delete_triggers through AppleScript.
}

const trigger = {
  BTTWidgetName: triggerName,
  BTTTriggerType: 642,
  BTTTriggerTypeDescription: "Shell Script / Task Widget",
  BTTTriggerClass: "BTTTriggerTypeTouchBar",
  BTTPredefinedActionType: 206,
  BTTPredefinedActionName: "Execute Shell Script / Task",
  BTTShellTaskActionScript: script,
  BTTShellTaskActionConfig: "/bin/zsh:::-c:::-:::",
  BTTShellScriptWidgetGestureConfig: "/bin/zsh:::-c:::-:::",
  BTTEnabled: 1,
  BTTEnabled2: 1,
  BTTOrder: 1,
  BTTTriggerConfig: {
    BTTTouchBarButtonColor: "39.000000, 39.000000, 42.000000, 255.000000",
    BTTTouchBarAlternateBackgroundColor: "64.000000, 64.000000, 68.000000, 255.000000",
    BTTTouchBarButtonFontSize: 12,
    BTTTouchBarButtonTextAlignment: 1,
    BTTTouchBarButtonWidth: 190,
    BTTTBWidgetWidth: 260,
    BTTTouchBarFreeSpaceAfterButton: 4,
    BTTTouchBarItemPadding: 8,
    BTTTouchBarItemPlacement: 1,
    BTTTouchBarOnlyShowIcon: false,
    BTTTouchBarAlwaysShowButton: true,
    BTTTouchBarShellScriptString: script,
    BTTTouchBarScriptUpdateInterval: 60,
  },
};

BTT.add_new_trigger(JSON.stringify(trigger));
"Installed BetterTouchTool Touch Bar widget: " + triggerName;
