// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.

/*
 * Self test of the ghost cold spots, only with the environment variable HW_P18_DIAG set
 * (the feature steps live in <Feature>Diag.cs as the partial FeatureSteps).
 * Enters freeplay on the Skeld by itself, runs the steps, takes pictures into BepInEx/P18Shots, logs
 * "[Halloween/P18] diag: OK ..." / "diag: FAIL ..." and ends with "diag: all done" (then quits).
 */

using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using BepInEx.Unity.IL2CPP.Utils.Collections;
using HarmonyLib;
using UnityEngine;

namespace UnknownsHalloween {
    internal static partial class P18Diag {
        internal static readonly string Mode = Environment.GetEnvironmentVariable("HW_P18_DIAG") ?? "";
        internal static bool On => Mode.Length > 0;

        private static List<(float wait, Action act)> steps;
        private static int step;
        private static float at = -1f, roundSeen = -1f;
        private static string dir;
        private static int fails;

        internal static void Log(string s) => HalloweenPlugin.Logger?.LogInfo($"[Halloween/P18] diag: {s}");
        internal static void Check(bool ok, string what) { if (!ok) fails++; Log((ok ? "OK " : "FAIL ") + what); }

        [HarmonyPatch(typeof(MainMenuManager), nameof(MainMenuManager.Start))]
        static class EnterFreeplayPatch {
            static bool fired;
            static void Postfix(MainMenuManager __instance) {
                if (!On || fired) return;
                fired = true;
                __instance.StartCoroutine(EnterFreeplay().WrapToIl2Cpp());
            }
        }

        private static System.Collections.IEnumerator EnterFreeplay() {
            Log("waiting for the login ...");
            float t0 = Time.time;
            while (true) {
                bool ok = false;
                try { ok = EOSManager.Instance != null && EOSManager.Instance.HasFinishedLoginFlow(); } catch { }
                if (ok) break;
                if (Time.time - t0 > 90f) { Log("FAIL login timeout"); yield break; }
                yield return null;
            }
            try {
                var popover = UnityEngine.Object.FindObjectOfType<FreeplayPopover>(true);
                for (var t = popover.transform; t != null; t = t.parent) if (!t.gameObject.activeSelf) t.gameObject.SetActive(true);
                popover.Show();
                popover.PlayMap(MapNames.Skeld);
                Log("freeplay on the Skeld started");
            } catch (Exception e) { Log($"FAIL freeplay: {e.Message}"); }
        }

        internal static void Tick() {
            if (!On) return;
            try {
                var lp = PlayerControl.LocalPlayer;
                bool round = ShipStatus.Instance != null && lp != null && HwMechanics.FreePlay();
                if (!round) return;
                if (steps == null) {
                    if (roundSeen < 0f) roundSeen = Time.time;
                    if (Time.time - roundSeen < 5f) return;
                    Build(lp);
                    step = 0;
                    at = Time.time + steps[0].wait;
                }
                while (step < steps.Count && Time.time >= at) {
                    try { steps[step].act(); } catch (Exception e) { fails++; Log($"FAIL step {step}: {e}"); }
                    step++;
                    if (step < steps.Count) at = Time.time + steps[step].wait;
                }
            } catch (Exception e) { Log($"tick failed: {e.Message}"); }
        }

        internal static void Shot(string name) {
            try { ScreenCapture.CaptureScreenshot(Path.Combine(dir, name + ".png")); Log($"shot {name}"); } catch (Exception e) { Log($"shot {name}: {e.Message}"); }
        }

        internal static void SnapFeet(PlayerControl p, Vector2 feet) =>
            p.NetTransform.SnapTo(feet + ((Vector2)p.transform.position - p.GetTruePosition()));

        internal static List<PlayerControl> Dummies(PlayerControl lp) =>
            PlayerControl.AllPlayerControls.ToArray().Where(p => p != null && p != lp && HwMechanics.IsAlive(p)).ToList();

        /// <summary>Checks that the button is visible and that no other visible button shares its slot.</summary>
        internal static void CheckSlot(TheOtherRoles.Objects.CustomButton mine, string with) {
            bool shown = mine?.actionButtonGameObject != null && mine.actionButtonGameObject.activeSelf;
            if (!shown) { Check(false, $"slot with {with}: button not visible"); return; }
            var off = mine.PositionOffset;
            var others = TheOtherRoles.Objects.CustomButton.buttons
                .Where(b => b != null && b != mine && !b.mirror && b.actionButtonGameObject != null && b.actionButtonGameObject.activeSelf).ToList();
            var names = others.Select(b => System.FormattableString.Invariant($"{b.buttonText}@{b.PositionOffset.x:F0},{b.PositionOffset.y:F0}"));
            var clash = others.Where(b => Mathf.Abs(b.PositionOffset.x - off.x) < 0.25f && Mathf.Abs(b.PositionOffset.y - off.y) < 0.25f).ToList();
            Check(clash.Count == 0, System.FormattableString.Invariant($"slot with {with}: at {off.x:F0},{off.y:F0}, others [{string.Join(" ", names)}], overlapping {clash.Count}"));
        }

        static partial void FeatureSteps(PlayerControl lp, Vector2 home);

        private static void Add(float w, Action a) => steps.Add((w, a));

        private static void Build(PlayerControl lp) {
            dir = Path.Combine(BepInEx.Paths.BepInExRootPath, "P18Shots");
            Directory.CreateDirectory(dir);
            steps = new List<(float, Action)>();
            Vector2 home = lp.GetTruePosition();
            Add(0f, () => Log($"start: mode {Mode}, map {ShipStatus.Instance.name}, players {PlayerControl.AllPlayerControls.Count}"));
            FeatureSteps(lp, home);
            Add(1.0f, () => { Log(fails == 0 ? "OK summary: no failures" : $"FAIL summary: {fails} failures"); Log("all done"); });
            Add(0.5f, () => Application.Quit());
        }
    }
}
