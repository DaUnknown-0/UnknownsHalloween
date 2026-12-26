// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.

/*
 * Ghost Cold Spots: a small, fair haunt for the dead. A ghost gets the CHILL button and leaves a
 * cold spot on the floor where it hovers: a pale frost swirl that forms within two seconds and melts after a while.
 * Every living player who walks through it shivers: frosty breath puffs from them for a few seconds (everybody near
 * enough sees it), and the shivering player's own screen frosts over at the edge. With "Breath + Slow" they are also a
 * little slower for a moment.
 *
 * Why it is fair: the spot tells nobody WHO placed it or what that ghost knows. It cannot be dropped on somebody's feet
 * (no living player within 1.5 m, no body within 3 m when placed) and it needs two seconds to form, so a ghost cannot
 * "point" at a killer or a corpse; it can only guess where people will walk. Crew and Impostor ghosts get the same
 * button, a few spots per round, and a meeting melts them all.
 *
 *  - Options (General): 2190 "Ghost Cold Spots" (header, default off), 2191 "Cold Spots Per Ghost" (1/2/3 per round,
 *    default 2), 2192 "Cold Spot Chill" (Breath Only / Breath + Slow, default Breath Only).
 *  - Network: UC channel 230, module 241 (HwMechanics) Sub 10 place [owner][slot][x float][y float] (the ghost
 *    -> all). Who shivers needs no message: every client sees every living player walk and checks the spots itself.
 *  - Self test: HW_P18_DIAG=coldspot (ColdSpotDiag.cs).
 */

using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using Hazel;
using TheOtherRoles;
using UnityEngine;
using Types = TheOtherRoles.CustomOption.CustomOptionType;

namespace UnknownsHalloween {
    using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

    internal static class ColdSpot {
        internal const string LogPrefix = "[Halloween/ColdSpot]";
        internal const byte SubPlace = 10;

        // ---- options (2190-2192) ----
        public static CustomOption On, PerRound, Chill;
        private static readonly string[] PerRoundLabels = { "1", "2", "3" };
        private static readonly string[] ChillLabels = { "Breath Only", "Breath + Slow" };

        internal static void CreateOptions() {
            try {
                var t = Types.General;
                On = CustomOption.Create(2190, t, "Ghost Cold Spots", false, null, true, null, "Ghost Cold Spots");
                PerRound = CustomOption.Create(2191, t, "Cold Spots Per Ghost", PerRoundLabels, On);
                Chill = CustomOption.Create(2192, t, "Cold Spot Chill", ChillLabels, On);
                HwMechanics.DefaultTo(PerRound, 1);
            } catch (Exception e) { HalloweenPlugin.Logger?.LogError($"{LogPrefix} options failed: {e}"); }
        }

        internal static bool DiagForce, DiagSlow;
        internal static bool Enabled() { if (DiagForce) return true; try { return On != null && On.getBool(); } catch { return false; } }
        internal static int PerRoundCount() => Mathf.Clamp((PerRound?.getSelection() ?? 1) + 1, 1, 3);
        internal static bool Slows() { if (DiagSlow) return true; try { return Chill != null && Chill.getSelection() == 1; } catch { return false; } }

        internal const float Cooldown = 20f;          // between two spots of one ghost
        internal const float FormTime = 2f;           // the spot is harmless while it forms
        internal const float Life = 16f;              // from placing to fully melted
        internal const float Radius = 0.55f;          // how close the feet have to come
        internal const float MinLiving = 1.5f;        // no living player this close when placing
        internal const float MinBody = 3f;            // no body this close when placing
        internal const float BreathTime = 4f;
        internal const float SlowTime = 2.5f, SlowFactor = 0.8f;
        private const float Size = 1.5f;              // world units across

        internal sealed class Spot {
            public byte Owner, Slot;
            public Vector2 Pos;
            public float At;
            public GameObject Go;
            public SpriteRenderer Sr;
            public readonly HashSet<byte> Chilled = new();
        }
        internal static readonly List<Spot> spots = new();
        internal static int placedThisRound;

        private sealed class Breath { public byte Player; public float Until, Next; }
        private static readonly List<Breath> breaths = new();
        private sealed class Puff { public GameObject Go; public SpriteRenderer Sr; public float At; public Vector3 From; public float Dir; }
        private static readonly List<Puff> puffs = new();

        internal static int Chills;                    // for the self test
        internal static string LastChill = "";
        internal static float localSlowUntil = -1f, frostUntil = -1f;

        internal static bool Breathing(byte id) => breaths.Any(b => b.Player == id && Time.time < b.Until);

        // ---- pictures (runtime drawings; a delivered coldspot/spot_floor.png or chill_button.png takes over) ----
        private static Sprite floorSprite, buttonSprite, frostSprite;
        internal static Sprite FloorSprite() => floorSprite ??= OmensFx.Load("coldspot", "spot_floor.png", () => DrawSpot(256, false));
        internal static Sprite ButtonSprite() {
            if (buttonSprite != null) return buttonSprite;
            try {
                var tex = DrawSpot(256, true).ToTexture("hw26_chill_button");
                tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
                buttonSprite = Sprite.Create(tex, new Rect(0, 0, 256, 256), new Vector2(0.5f, 0.5f), 230f);
                buttonSprite.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
            } catch (Exception e) { HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} button picture failed: {e.Message}"); }
            return buttonSprite;
        }

        private static TreatFx.Canvas DrawSpot(int n, bool button) {
            var c = new TreatFx.Canvas(n, n);
            float cx = n * 0.5f, cy = n * 0.5f;
            var ice = new Color(0.80f, 0.92f, 1f, 1f);
            if (button) {
                c.Disc(cx, cy, n * 0.49f, new Color(0.10f, 0.06f, 0.14f, 1f));
                c.Ring(cx, cy, n * 0.47f, n * 0.47f, 6f, new Color(1f, 0.46f, 0.09f, 1f));
            } else {
                // a soft cold haze under the frost
                for (int r = 10; r >= 1; r--) c.Disc(cx, cy, n * 0.046f * r, new Color(0.62f, 0.82f, 1f, 0.05f));
            }
            var rng = new System.Random(2190);
            float R = n * (button ? 0.36f : 0.44f);
            // a swirl of frost: three arms spiralling out
            for (int arm = 0; arm < 3; arm++) {
                float a0 = arm * Mathf.PI * 2f / 3f;
                Vector2 prev = new Vector2(cx, cy);
                for (int i = 1; i <= 26; i++) {
                    float k = i / 26f, a = a0 + k * 3.4f, r = R * k;
                    var p = new Vector2(cx + Mathf.Cos(a) * r, cy + Mathf.Sin(a) * r);
                    c.Line(prev.x, prev.y, p.x, p.y, (button ? 9f : 6f) * (1.1f - k * 0.7f), new Color(ice.r, ice.g, ice.b, button ? 1f : 0.85f));
                    prev = p;
                }
            }
            // ice crystals: six-armed stars on the rim
            int stars = button ? 1 : 7;
            for (int s = 0; s < stars; s++) {
                float a = (float)rng.NextDouble() * Mathf.PI * 2f, r = button ? 0f : R * (0.55f + (float)rng.NextDouble() * 0.4f);
                float sx = cx + Mathf.Cos(a) * r, sy = cy + Mathf.Sin(a) * r, L = button ? n * 0.2f : n * (0.04f + (float)rng.NextDouble() * 0.03f);
                for (int k = 0; k < 6; k++) {
                    float b = k * Mathf.PI / 3f;
                    c.Line(sx, sy, sx + Mathf.Cos(b) * L, sy + Mathf.Sin(b) * L, button ? 7f : 3f, Color.white);
                    if (button) {
                        float mx = sx + Mathf.Cos(b) * L * 0.6f, my = sy + Mathf.Sin(b) * L * 0.6f;
                        c.Line(mx, my, mx + Mathf.Cos(b + 0.7f) * L * 0.3f, my + Mathf.Sin(b + 0.7f) * L * 0.3f, 5f, Color.white);
                        c.Line(mx, my, mx + Mathf.Cos(b - 0.7f) * L * 0.3f, my + Mathf.Sin(b - 0.7f) * L * 0.3f, 5f, Color.white);
                    }
                }
            }
            return c;
        }

        // a small frosty breath cloud: pale blue lobes with a darker blue rim, so it reads on light and dark floors
        private static Sprite puffSprite;
        private static Sprite PuffSprite() {
            if (puffSprite != null) return puffSprite;
            try {
                const int n = 96;
                var c = new TreatFx.Canvas(n, n);
                var rim = new Color(0.36f, 0.55f, 0.78f, 0.9f);
                var fill = new Color(0.90f, 0.97f, 1f, 0.95f);
                float[][] lobes = { new[] { 36f, 44f, 20f }, new[] { 56f, 50f, 22f }, new[] { 50f, 34f, 18f }, new[] { 66f, 36f, 14f } };
                foreach (var l in lobes) c.Disc(l[0], l[1], l[2] + 3f, rim);
                foreach (var l in lobes) c.Disc(l[0], l[1], l[2], fill);
                var tex = c.ToTexture("hw26_cold_breath");
                tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
                puffSprite = Sprite.Create(tex, new Rect(0, 0, n, n), new Vector2(0.5f, 0.5f), n);     // 1 unit across
                puffSprite.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
            } catch { puffSprite = TreatFx.Glow(); }
            return puffSprite;
        }

        private static Sprite FrostSprite() {
            if (frostSprite != null) return frostSprite;
            const int w = 160, h = 90;
            var px = new UnityEngine.Color[w * h];
            var noise = new System.Random(2192);
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++) {
                    float dx = Mathf.Abs((x + 0.5f) / w * 2f - 1f), dy = Mathf.Abs((y + 0.5f) / h * 2f - 1f);
                    float edge = Mathf.Max(dx, dy);
                    float nn = (float)noise.NextDouble();
                    float a = Mathf.Clamp01((edge - 0.70f) / 0.30f + (nn - 0.5f) * 0.3f);
                    px[y * w + x] = new Color(0.86f, 0.95f, 1f, a * a);
                }
            var tex = new Texture2D(w, h, TextureFormat.RGBA32, false) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
            tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
            tex.SetPixels(px);
            tex.Apply(false, false);
            frostSprite = Sprite.Create(tex, new Rect(0, 0, w, h), new Vector2(0.5f, 0.5f), h);
            frostSprite.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
            return frostSprite;
        }

        // ---- who may place ----
        internal static bool IsGhost(PlayerControl p) => p != null && p.Data != null && p.Data.IsDead && !p.Data.Disconnected;

        private static float bodiesAt = -1f;
        private static readonly List<Vector2> bodyPos = new();
        private static void RefreshBodies() {
            if (Time.time - bodiesAt < 0.4f) return;
            bodiesAt = Time.time;
            bodyPos.Clear();
            try { foreach (var b in UnityEngine.Object.FindObjectsOfType<DeadBody>()) if (b != null) bodyPos.Add(b.TruePosition); } catch { }
        }

        /// <summary>Null when the ghost may place here, otherwise the reason (for the log and the self test).</summary>
        internal static string Blocked(Vector2 at) {
            if (HwMechanics.InMeeting()) return "meeting";
            if (placedThisRound >= PerRoundCount()) return "no spots left this round";
            foreach (var p in PlayerControl.AllPlayerControls) {
                if (!HwMechanics.IsAlive(p)) continue;
                if ((p.GetTruePosition() - at).sqrMagnitude < MinLiving * MinLiving) return "a living player is too close";
            }
            RefreshBodies();
            foreach (var b in bodyPos) if ((b - at).sqrMagnitude < MinBody * MinBody) return "a body is too close";
            return null;
        }

        // ---- place ----
        internal static void LocalPlace() {
            var lp = PlayerControl.LocalPlayer;
            if (lp == null || !Enabled() || !IsGhost(lp)) return;
            var pos = lp.GetTruePosition();
            var why = Blocked(pos);
            if (why != null) { HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} not here: {why}"); return; }
            placedThisRound++;
            byte slot = NextSlot();
            ApplyPlace(lp.PlayerId, slot, pos);
            HwMechanics.Send(SubPlace, w => {
                w.Write(lp.PlayerId); w.Write(slot);
                // floats: Hazel's MessageWriter has no Write(short), a (short) argument goes to Write(int) and writes
                // four bytes, which ReadInt16 on the other side splits into x and a zero y (PD3, 2026-12-13)
                w.Write(pos.x); w.Write(pos.y);
            });
        }

        private static byte nextSlot;
        private static byte NextSlot() { nextSlot = (byte)((nextSlot + 1) % 250); return nextSlot; }

        internal static void ApplyPlace(byte owner, byte slot, Vector2 pos) {
            try {
                if (spots.Any(s => s.Owner == owner && s.Slot == slot)) return;
                var s = new Spot { Owner = owner, Slot = slot, Pos = pos, At = Time.time };
                s.Go = new GameObject($"ColdSpot_{owner}_{slot}") { layer = 11 };
                // a floor decal: behind everybody who stands on it
                s.Go.transform.position = new Vector3(pos.x, pos.y, (pos.y + 0.6f) / 1000f + 0.001f);
                s.Sr = s.Go.AddComponent<SpriteRenderer>();
                s.Sr.sprite = FloorSprite();
                s.Go.transform.localScale = Vector3.one * 0.1f;
                spots.Add(s);
                HalloweenPlugin.Logger?.LogInfo(FormattableString.Invariant($"{LogPrefix} spot {owner}/{slot} at {pos.x:F2},{pos.y:F2} ({spots.Count} on the map)"));
            } catch (Exception e) { HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} place failed: {e.Message}"); }
        }

        private static void Remove(Spot s) {
            try { if (s.Go.Alive()) UnityEngine.Object.Destroy(s.Go); } catch { }
            spots.Remove(s);
        }

        internal static void HandleRpc(byte sub, MessageReader r) {
            if (sub != SubPlace) return;
            byte owner = r.ReadByte(), slot = r.ReadByte();
            var pos = new Vector2(r.ReadSingle(), r.ReadSingle());
            if (float.IsNaN(pos.x + pos.y) || float.IsInfinity(pos.x + pos.y)) return;
            if (!Enabled()) return;
            // only a ghost's own spot (D11, 2026-12-26); no distance check, ghosts move fast
            var from = UnknownsCollection.UCRpc.Sender;
            if (from == null || from.PlayerId != owner || !IsGhost(from)) {
                HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} spot of {owner} from {from?.Data?.PlayerName ?? "?"} ignored.");
                return;
            }
            ApplyPlace(owner, slot, pos);
        }

        // ---- chill (every client for every living player) ----
        private static void ChillPlayer(Spot s, PlayerControl p) {
            s.Chilled.Add(p.PlayerId);
            breaths.RemoveAll(b => b.Player == p.PlayerId);
            breaths.Add(new Breath { Player = p.PlayerId, Until = Time.time + BreathTime, Next = Time.time });
            Chills++;
            LastChill = FormattableString.Invariant($"{p.Info().PlayerName} in spot {s.Owner}/{s.Slot} at {s.Pos.x:F2},{s.Pos.y:F2}");
            HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} chilled: {LastChill}");
            if (p == PlayerControl.LocalPlayer) {
                frostUntil = Time.time + 1.6f;
                if (Slows()) localSlowUntil = Time.time + SlowTime;
                TreatFx.Play(Shiver(), 0.75f, 0f);
            }
        }

        // ---- per frame ----
        private static SpriteRenderer frostSr;
        internal static void Tick() {
            TickFrost();
            if (spots.Count == 0 && breaths.Count == 0 && puffs.Count == 0) return;
            if (HwMechanics.InMeeting()) { Reset(); return; }
            for (int i = spots.Count - 1; i >= 0; i--) {
                var s = spots[i];
                float age = Time.time - s.At;
                if (age >= Life || !s.Go.Alive()) { Remove(s); continue; }
                float grow = Mathf.Clamp01(age / FormTime), melt = Mathf.Clamp01((Life - age) / 2.5f);
                s.Go.SetScale(Vector3.one * Size * Mathf.SmoothStep(0.15f, 1f, grow));
                s.Go.SetLocalRot(Quaternion.Euler(0f, 0f, age * 9f));
                s.Sr.SetTint(new Color(1f, 1f, 1f, 0.7f * grow * melt));
                if (age < FormTime) continue;
                foreach (var p in Engine.Everyone) {
                    if (!HwMechanics.IsAlive(p) || p.inVent || s.Chilled.Contains(p.PlayerId)) continue;
                    if ((p.TruePos() - s.Pos).sqrMagnitude > Radius * Radius) continue;
                    ChillPlayer(s, p);
                }
            }
            // breath puffs from the shivering players
            for (int i = breaths.Count - 1; i >= 0; i--) {
                var b = breaths[i];
                var p = Helpers.playerById(b.Player);
                if (!p.Alive() || Time.time >= b.Until || !HwMechanics.IsAlive(p)) { breaths.RemoveAt(i); continue; }
                if (Time.time < b.Next) continue;
                b.Next = Time.time + 0.38f;
                if (!p.Visible || p.inVent) continue;
                SpawnPuff(p);
            }
            for (int i = puffs.Count - 1; i >= 0; i--) {
                var f = puffs[i];
                float k = (Time.time - f.At) / 1.1f;
                if (k >= 1f || !f.Go.Alive()) { try { if (f.Go.Alive()) UnityEngine.Object.Destroy(f.Go); } catch { } puffs.RemoveAt(i); continue; }
                f.Go.SetPos(f.From + new Vector3(f.Dir * 0.22f * k, 0.28f * k, 0f));
                f.Go.SetScale(Vector3.one * Mathf.Lerp(0.5f, 1.15f, k));
                f.Sr.SetTint(new Color(1f, 1f, 1f, 0.95f * (1f - k * k) * Mathf.Clamp01(k * 6f)));
            }
        }

        private static void SpawnPuff(PlayerControl p) {
            try {
                // from the visor side of the head, drifting away from the face
                bool left = false;
                try { left = p.cosmetics.FlipX; } catch { }
                float dir = left ? -1f : 1f;
                var at = p.transform.position + new Vector3(dir * 0.24f, 0.18f, -0.01f);
                var go = new GameObject("ColdBreath") { layer = 11 };
                var sr = go.AddComponent<SpriteRenderer>();
                sr.sprite = PuffSprite();
                go.transform.position = at;
                go.transform.localScale = Vector3.one * 0.5f;
                puffs.Add(new Puff { Go = go, Sr = sr, At = Time.time, From = at, Dir = dir });
            } catch { }
        }

        private static void TickFrost() {
            bool want = Time.time < frostUntil;
            if (!want) { if (frostSr.Alive()) frostSr.SetEnabled(false); return; }
            if (!frostSr.Alive()) frostSr = TreatFx.UiSr("ColdSpotFrost", FrostSprite(), 154);
            TreatFx.Cover(frostSr, -47f);
            float left = frostUntil - Time.time;
            frostSr.SetTint(new Color(1f, 1f, 1f, 0.8f * Mathf.Clamp01(left / 0.6f) * Mathf.Clamp01((1.6f - left) / 0.15f)));
            frostSr.SetEnabled(true);
        }

        private static AudioClip shiverClip;
        private static AudioClip Shiver() {
            if (shiverClip.Alive()) return shiverClip;
            var noise = new System.Random(2191);
            float lp = 0f;
            shiverClip = TreatFx.MakeClip("coldspot_shiver", 0.9f, (t, len) => {
                // a cold gust: soft, low-passed noise that swells and fades, with a faint glassy ring on top
                float n = (float)noise.NextDouble() * 2f - 1f;
                lp += (n - lp) * 0.08f;
                float env = Mathf.Sin(Mathf.PI * Mathf.Clamp01(t / len));
                float ring = Mathf.Sin(2f * Mathf.PI * 1760f * t) * Mathf.Exp(-t * 5f) * 0.12f;
                return (lp * 1.6f + ring) * env * 0.8f;
            });
            return shiverClip;
        }

        internal static void Reset() {
            foreach (var s in spots.ToList()) Remove(s);
            foreach (var f in puffs) try { if (f.Go != null) UnityEngine.Object.Destroy(f.Go); } catch { }
            puffs.Clear();
            breaths.Clear();
            localSlowUntil = -1f;
            frostUntil = -1f;
        }

        // ---- hooks ----
        private static bool booted;
        private static void Boot() {
            if (booted) return;
            booted = true;
            CreateOptions();
            UnknownsCollection.UCFx.RegisterTick(() => { try { Tick(); } catch (Exception e) { HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} tick: {e.Message}"); } try { P18Diag.Tick(); } catch { } });
            HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} registered (options 2190-2192, module 241 sub 10).");
        }

        private static TheOtherRoles.Objects.CustomButton chillButton;
        internal static TheOtherRoles.Objects.CustomButton Button => chillButton;

        [HarmonyPatch(typeof(HudManager), nameof(HudManager.Start))]
        static class HudStartPatch {
            static bool Prepare() { Boot(); return true; }
            [HarmonyPriority(Priority.Low)]
            public static void Postfix(HudManager __instance) {
                try {
                    chillButton = new TheOtherRoles.Objects.CustomButton(
                        () => {
                            int before = placedThisRound;
                            LocalPlace();
                            if (placedThisRound > before) chillButton.Timer = chillButton.MaxTimer;
                        },
                        () => Enabled() && IsGhost(PlayerControl.LocalPlayer),
                        () => {
                            var lp = PlayerControl.LocalPlayer;
                            return lp != null && Blocked(lp.GetTruePosition()) == null;
                        },
                        () => { if (chillButton != null) chillButton.Timer = 5f; },
                        ButtonSprite(),
                        TheOtherRoles.Objects.CustomButton.ButtonPositions.lowerRowCenter,
                        __instance, KeyCode.G, false, "CHILL");
                    chillButton.MaxTimer = Cooldown;
                    chillButton.Timer = 5f;
                } catch (Exception e) {
                    HalloweenPlugin.Logger?.LogError($"{LogPrefix} button creation failed: {e}");
                }
            }
        }

        // The button shows how many spots are left this round and stays clear of other ghost buttons.
        [HarmonyPatch(typeof(HudManager), nameof(HudManager.Update))]
        static class LabelPatch {
            public static void Postfix() {
                try {
                    if (chillButton == null) return;
                    int left = Mathf.Max(0, PerRoundCount() - placedThisRound);
                    chillButton.buttonText = $"CHILL ({left})";
                    HwButtonSlots.Place(chillButton);
                } catch { }
            }
        }

        // A shivering player with "Breath + Slow": its own client moves it, so its own client slows it.
        [HarmonyPatch(typeof(PlayerPhysics), nameof(PlayerPhysics.FixedUpdate))]
        static class SpeedPatch {
            public static void Postfix(PlayerPhysics __instance) {
                try {
                    if (!ColdSpotDiagWalk.Active && Time.time >= localSlowUntil) return;      // the usual case first
                    if (!__instance.Alive() || !__instance.body.Alive()) return;
                    var lp = PlayerControl.LocalPlayer;
                    if (!lp.Alive() || __instance.myPlayer != lp) return;
                    if (ColdSpotDiagWalk.Active) __instance.body.velocity = ColdSpotDiagWalk.Dir * __instance.TrueSpeed;
                    if (Time.time < localSlowUntil) __instance.body.velocity *= SlowFactor;
                } catch { }
            }
        }

        // A meeting melts every spot; the ghosts get their spots back for the next round.
        [HarmonyPatch(typeof(MeetingHud), nameof(MeetingHud.Start))]
        static class MeetingPatch {
            public static void Postfix() { try { Reset(); placedThisRound = 0; } catch { } }
        }

        [HarmonyPatch(typeof(RPCProcedure), nameof(RPCProcedure.resetVariables))]
        static class ResetPatch {
            public static void Postfix() { try { Reset(); placedThisRound = 0; } catch { } }
        }
    }

    // Self test only: walks the local player in a fixed direction (set by ColdSpotDiag).
    internal static class ColdSpotDiagWalk {
        internal static bool Active;
        internal static Vector2 Dir;
    }
}
