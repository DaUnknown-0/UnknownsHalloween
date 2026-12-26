// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
// Based on The Other Roles (https://github.com/TheOtherRolesAU/TheOtherRoles), GPL-3.0.

/*
 * Haunted Killers (feedback 18.12.2026, draft confirmed 19.12.): a killer who comes back to the spot of a kill
 * from an earlier round is scared by the ghost of that victim. Only the killer sees and hears it.
 *
 *   - Every client remembers only the kills it made itself (PlayerControl.MurderPlayer with __instance = the local
 *     player): victim, spot, colour, and the number of meetings so far. No host bookkeeping, no RPC.
 *   - From the next round on (at least one meeting later) the ghost appears when the killer comes closer than
 *     Haunt Range to that spot: it rises from the floor, jumps at the screen with a scream and fades.
 *   - At most once per victim and game, at least 30 s between two scares, never in a meeting, an intro, a task
 *     window, a vent or the first 10 s of a round, and never while the killer is dead.
 *   - Looks only: no slowdown, no vision change, nobody else gets any information.
 *   - "Reduce Flashes and Shaking" (HalloweenPlugin.Calm): no shake and a dark flash instead of the red one.
 *
 * Options 2074-2076 (General, see ID-Registry.md), default off.
 */

using System;
using System.Collections.Generic;
using HarmonyLib;
using UnityEngine;
using TheOtherRoles;
using Types = TheOtherRoles.CustomOption.CustomOptionType;

namespace UnknownsHalloween {
    using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

    internal static class HwHauntedKiller {
        private const string Folder = "haunt";

        // ---- options (2074-2076) ----
        public static CustomOption On, Range, Sound;
        private static readonly string[] RangeLabels = { "1m", "1.5m", "2m", "2.5m", "3m" };
        private static readonly float[] RangeMeters = { 1f, 1.5f, 2f, 2.5f, 3f };

        internal static void CreateOptions() {
            try {
                var g = Types.General;
                On = CustomOption.Create(2074, g, "Haunted Killers", false, null, true, null, "Haunted Killers");
                Range = CustomOption.Create(2075, g, "Haunt Range", RangeLabels, On);
                Sound = CustomOption.Create(2076, g, "Haunt Sound", true, On);
                HwMechanics.DefaultTo(Range, 1);        // 1.5 m
            } catch (Exception e) { HalloweenPlugin.Logger?.LogError($"[HauntedKillers] options failed: {e}"); }
        }

        internal static bool DiagForce;
        internal static bool Enabled() { if (DiagForce) return true; try { return On != null && On.getBool(); } catch { return false; } }
        private static float RangeFor() => RangeMeters[Mathf.Clamp(Range?.getSelection() ?? 1, 0, RangeMeters.Length - 1)];
        private static bool SoundOn() { try { return Sound == null || Sound.getBool(); } catch { return true; } }

        // ---- remembered kills ----
        private sealed class Kill {
            public byte Victim;
            public Vector2 Spot;
            public Color Body;
            public int Meeting;
        }
        private static readonly List<Kill> kills = new();
        private static int meetings;
        private static float blockedUntil, nextScare;
        private const float Cooldown = 30f, RoundGrace = 10f;

        internal static int DiagScares;                               // self test: scares started
        internal static void DiagUnblock() { blockedUntil = 0f; nextScare = 0f; }

        [HarmonyPatch(typeof(PlayerControl), nameof(PlayerControl.MurderPlayer))]
        static class KillPatch {
            public static void Postfix(PlayerControl __instance, [HarmonyArgument(0)] PlayerControl target) {
                try {
                    if (!Enabled() || __instance == null || target == null || __instance == target) return;
                    var lp = PlayerControl.LocalPlayer;
                    if (lp == null || __instance.PlayerId != lp.PlayerId) return;
                    if (target.Data == null || !target.Data.IsDead) return;
                    Remember(target.PlayerId, target.GetTruePosition(), BodyColor(target));
                } catch (Exception e) { HwMechanics.Warn($"haunt kill: {e.Message}"); }
            }
        }

        private static Color BodyColor(PlayerControl p) {
            try {
                int cid = p.Data.DefaultOutfit.ColorId;
                if (cid >= 0 && cid < Palette.PlayerColors.Length) return Palette.PlayerColors[cid];
            } catch { }
            return new Color(0.75f, 1f, 0.85f);
        }

        internal static void Remember(byte victim, Vector2 spot, Color body) {
            kills.RemoveAll(k => k.Victim == victim);
            kills.Add(new Kill { Victim = victim, Spot = spot, Body = body, Meeting = meetings });
            HwMechanics.Log($"haunt: kill of {victim} remembered at {spot.x:F1},{spot.y:F1} (meeting {meetings}).");
        }

        internal static void OnMeeting() {
            meetings++;
            Stop();
        }

        internal static void Reset() {
            kills.Clear();
            meetings = 0;
            blockedUntil = nextScare = 0f;
            Stop();
        }

        // ---- trigger ----
        internal static void Tick() {
            if (scare != null) { Animate(); return; }
            if (kills.Count == 0 || !Enabled()) return;
            if (!HwMechanics.InRound() || HwMechanics.InMeeting() || IntroCutscene.Instance.Alive()) { blockedUntil = Time.time + RoundGrace; return; }
            if (Time.time < blockedUntil || Time.time < nextScare) return;
            var lp = PlayerControl.LocalPlayer;
            if (!HwMechanics.IsAlive(lp) || lp.inVent || Minigame.Instance.Alive() || !lp.CanMove) return;
            Vector2 at = lp.TruePos();
            float reach = RangeFor();
            for (int i = 0; i < kills.Count; i++) {
                var k = kills[i];
                if (k.Meeting >= meetings) continue;                 // same round as the kill
                if ((at - k.Spot).sqrMagnitude > reach * reach) continue;
                kills.RemoveAt(i);                                    // once per victim and game
                nextScare = Time.time + Cooldown;
                Start(k);
                return;
            }
        }

        // ---- the scare ----
        private sealed class Scare {
            public GameObject Go;
            public SpriteRenderer Sr;
            public Vector2 Spot;
            public Color Body;
            public float Started;
            public bool Jumped, Flashed;
        }
        private static Scare scare;
        private const float Rise = 0.35f, Jump = 0.55f, Fade = 0.5f;

        private static void Start(Kill k) {
            try {
                var sprite = GhostSprite();
                if (!sprite.Alive()) return;
                var go = new GameObject("Hw_HauntGhost");
                go.layer = PlayerControl.LocalPlayer.Alive() ? PlayerControl.LocalPlayer.gameObject.layer : 8;
                var sr = go.AddComponent<SpriteRenderer>();
                sr.SetSprite(sprite);
                sr.sortingOrder = 5000;
                StreamPrivate.Hide(go);                              // it would name the killer to the audience
                scare = new Scare { Go = go, Sr = sr, Spot = k.Spot, Body = Color.Lerp(k.Body, Color.white, 0.45f), Started = Time.time };
                DiagScares++;
                HwMechanics.Log($"haunt: ghost of {k.Victim} rises.");
                Animate();
            } catch (Exception e) { HwMechanics.Warn($"haunt start: {e.Message}"); Stop(); }
        }

        private static void Animate() {
            var s = scare;
            if (s == null || !s.Go.Alive()) { Stop(); return; }
            if (HwMechanics.InMeeting()) { Stop(); return; }
            float t = Time.time - s.Started;
            var cam = Camera.main;
            Vector2 center = cam.Alive() ? (Vector2)cam.Pos() : s.Spot;
            float screenH = cam.Alive() ? cam.orthographicSize * 2f : 6f;
            Vector2 pos; float scale, alpha;
            if (t < Rise) {
                float p = t / Rise;
                pos = s.Spot + new Vector2(0f, Mathf.Lerp(-0.35f, 0.15f, p));
                scale = 1f; alpha = 0.8f * p;
            } else if (t < Rise + Jump) {
                if (!s.Jumped) { s.Jumped = true; OnJump(); }
                float p = (t - Rise) / Jump;
                float e = p * p;
                pos = Vector2.Lerp(s.Spot + new Vector2(0f, 0.15f), center, e);
                scale = Mathf.Lerp(1f, screenH * 0.85f / GhostHeight, e);
                alpha = 0.9f;
            } else if (t < Rise + Jump + Fade) {
                if (!s.Flashed) { s.Flashed = true; OnPeak(); }
                float p = (t - Rise - Jump) / Fade;
                pos = center;
                scale = screenH * 0.85f / GhostHeight * (1f + 0.35f * p);
                alpha = 0.9f * (1f - p);
            } else { Stop(); return; }
            // a little sway, the ghost is not solid
            pos += new Vector2(Mathf.Sin(t * 9f) * 0.03f * scale, 0f);
            s.Go.SetPos(new Vector3(pos.x, pos.y, -40f));
            s.Go.SetScale(new Vector3(scale, scale, 1f));
            var c = s.Body; c.a = alpha;
            s.Sr.SetTint(c);
        }

        private static void OnJump() {
            if (!HalloweenPlugin.Calm) {
                try { if (HudManager.InstanceExists && HudManager.Instance.PlayerCam.Alive()) HudManager.Instance.PlayerCam.ShakeScreen(0.5f, 0.6f); } catch { }
            }
            if (SoundOn() && !StreamPrivate.MuteSound) TreatFx.Play(Wail(), 0.9f, 0f);
        }

        private static void OnPeak() {
            try { Helpers.showFlash(HalloweenPlugin.Calm ? new Color(0.05f, 0.05f, 0.08f, 0.6f) : new Color(0.9f, 0.1f, 0.15f, 0.55f), 0.45f); } catch { }
        }

        private static void Stop() {
            if (scare != null && scare.Go.Alive()) { try { UnityEngine.Object.Destroy(scare.Go); } catch { } }
            scare = null;
        }

        // ---- sound: a rising shriek over a ghostly hiss (synthesised, no asset) ----
        private static AudioClip wail;
        private static AudioClip Wail() {
            if (wail.Alive()) return wail;
            var noise = new System.Random(18);
            double ph = 0, ph2 = 0;
            float lp = 0f;
            wail = TreatFx.MakeClip("haunt_wail", 1.1f, (t, len) => {
                float u = t / len;
                float f = (u < 0.15f ? Mathf.Lerp(420f, 1900f, u / 0.15f) : Mathf.Lerp(1900f, 700f, (u - 0.15f) / 0.85f))
                          * (1f + 0.07f * Mathf.Sin(2f * Mathf.PI * 7f * t));
                ph += 2 * Math.PI * f / 44100;
                ph2 += 2 * Math.PI * f * 1.01 / 44100;
                lp += ((float)noise.NextDouble() * 2f - 1f - lp) * 0.18f;
                float env = Mathf.Clamp01(t / 0.03f) * Mathf.Clamp01((len - t) / 0.45f);
                return env * (0.38f * (float)Math.Sin(ph) + 0.22f * (float)Math.Sin(ph2) + 0.3f * lp);
            });
            return wail;
        }

        // ---- picture: a white ghost with a dark face, tinted with the victim's colour ----
        private const float GhostHeight = 1.1f;
        private static Sprite GhostSprite() => HwArt.Get(Folder, "haunt_ghost.png", GhostHeight * 0.8f, new Vector2(0.5f, 0.5f), DrawGhost);

        internal static TreatFx.Canvas DrawGhost() {
            var cv = new TreatFx.Canvas(160, 200);
            var body = HwArt.C(1f, 1f, 1f, 0.92f);
            var rim = HwArt.C(1f, 1f, 1f, 0.45f);
            // soft rim, then the body: round head and a sheet with a wavy hem
            cv.Ellipse(80f, 130f, 66f, 64f, rim);
            cv.Rect(14f, 40f, 146f, 130f, rim);
            cv.Ellipse(80f, 130f, 60f, 58f, body);
            cv.Rect(20f, 44f, 140f, 130f, body);
            for (int i = 0; i < 5; i++) {
                float x = 32f + i * 24f;
                cv.Disc(x, 44f, 12f, body);
            }
            // the face
            var ink = HwArt.C(0.06f, 0.06f, 0.09f, 1f);
            cv.Ellipse(58f, 132f, 11f, 16f, ink);
            cv.Ellipse(102f, 132f, 11f, 16f, ink);
            cv.Ellipse(80f, 92f, 15f, 21f, ink);
            return cv;
        }
    }
}
