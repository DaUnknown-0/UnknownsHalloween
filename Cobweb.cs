// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.

/*
 * Cobweb Trap: an Impostor ability. The WEB button spins a cobweb on the floor at your feet. The
 * first non-Impostor who walks into it gets stuck: for a few seconds they crawl at a fifth of their speed with the web
 * clinging to them, then the web is torn and gone. Everybody sees the webs (world objects on layer 11, so only inside
 * your sight), and everybody sees who got caught. A meeting sweeps all webs away.
 *
 *  - Options (Impostor tab): 2172 "Cobweb Trap" (header, default off), 2173 "Cobweb Cooldown" (20/30/45/60 s, 30),
 *    2174 "Cobweb Holds For" (2/3/4/5 s, 3), 2175 "Cobwebs Per Impostor" (1/2/3 at once, 2).
 *  - Network: UC channel 230, module 241 (HwMechanics) Sub 8 place [owner][slot][x float][y float] (the
 *    Impostor -> all) and Sub 9 caught [owner][slot][victim] (the caught player -> all: movement belongs to its owner,
 *    so the victim decides; the first message wins, a second catch of the same web is ignored).
 *  - Button: WEB takes the first free HUD slot (HwButtonSlots), lowerRowCenter unless the Impostor role uses it.
 *  - Movement: the victim's own client slows its body (PlayerPhysics.FixedUpdate postfix, like the zombies).
 *  - Self test: HW_P5_DIAG=cobweb (CobwebDiag.cs).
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

    internal static class Cobweb {
        internal const string LogPrefix = "[Halloween/Cobweb]";
        internal const byte SubPlace = 8, SubCaught = 9;

        // ---- options (2172-2175) ----
        public static CustomOption On, Cooldown, Hold, PerImpostor;
        private static readonly string[] CooldownLabels = { "20s", "30s", "45s", "60s" };
        private static readonly float[] CooldownValues = { 20f, 30f, 45f, 60f };
        private static readonly string[] HoldLabels = { "2s", "3s", "4s", "5s" };
        private static readonly float[] HoldValues = { 2f, 3f, 4f, 5f };
        private static readonly string[] PerLabels = { "1", "2", "3" };

        internal static void CreateOptions() {
            try {
                var t = Types.Impostor;
                On = CustomOption.Create(2172, t, "Cobweb Trap", false, null, true, null, "Cobweb Trap");
                Cooldown = CustomOption.Create(2173, t, "Cobweb Cooldown", CooldownLabels, On);
                Hold = CustomOption.Create(2174, t, "Cobweb Holds For", HoldLabels, On);
                PerImpostor = CustomOption.Create(2175, t, "Cobwebs Per Impostor", PerLabels, On);
                HwMechanics.DefaultTo(Cooldown, 1); HwMechanics.DefaultTo(Hold, 1); HwMechanics.DefaultTo(PerImpostor, 1);
            } catch (Exception e) { HalloweenPlugin.Logger?.LogError($"{LogPrefix} options failed: {e}"); }
        }

        internal static bool DiagForce, DiagImpostor;
        internal static bool Enabled() { if (DiagForce) return true; try { return On != null && On.getBool(); } catch { return false; } }
        internal static float CooldownSecs() => CooldownValues[Mathf.Clamp(Cooldown?.getSelection() ?? 1, 0, CooldownValues.Length - 1)];
        internal static float HoldSecs() => HoldValues[Mathf.Clamp(Hold?.getSelection() ?? 1, 0, HoldValues.Length - 1)];
        internal static int MaxWebs() => Mathf.Clamp((PerImpostor?.getSelection() ?? 1) + 1, 1, 3);

        internal static bool IsImpostor(PlayerControl p) {
            if (!p.Alive() || !p.Info().Alive()) return false;
            if (DiagImpostor && p.AmOwner) return true;
            try { return p.Info().Role.Alive() && p.Info().Role.IsImpostor; } catch { return false; }
        }

        // ---- webs ----
        internal const float Radius = 0.42f;          // how close the feet have to come
        private const float Size = 1.05f;             // world units across
        internal const float SlowFactor = 0.2f;

        internal sealed class Web {
            public byte Owner, Slot;
            public Vector2 Pos;
            public float At;
            public GameObject Go;
            public SpriteRenderer Sr;
        }
        internal static readonly List<Web> webs = new();

        private sealed class Stuck { public byte Player; public float Until, Start; public GameObject Go; public SpriteRenderer Sr; }
        private static readonly List<Stuck> stuck = new();
        internal static int Caught;                 // for the self test
        internal static string LastCatch = "";

        internal static bool LocalStuck() {
            var lp = PlayerControl.LocalPlayer;
            if (stuck.Count == 0 || !lp.Alive()) return false;
            byte me = lp.PlayerId;
            float now = Time.time;
            foreach (var s in stuck) if (s.Player == me && now < s.Until) return true;
            return false;
        }
        internal static bool IsStuck(byte id) => stuck.Any(s => s.Player == id && Time.time < s.Until);

        // ---- pictures (runtime drawings; a delivered cobweb/web_floor.png or web_button.png would take over) ----
        private static Sprite floorSprite, buttonSprite;
        internal static Sprite FloorSprite() => floorSprite ??= OmensFx.Load("cobweb", "web_floor.png", () => DrawWeb(256, new Color(0.93f, 0.94f, 0.97f, 0.9f), 2.4f, false));
        internal static Sprite ButtonSprite() {
            if (buttonSprite != null) return buttonSprite;
            try {
                var c = DrawWeb(256, new Color(0.95f, 0.95f, 1f, 1f), 5f, true);
                var tex = c.ToTexture("hw26_web_button");
                tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
                buttonSprite = Sprite.Create(tex, new Rect(0, 0, 256, 256), new Vector2(0.5f, 0.5f), 230f);
                buttonSprite.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
            } catch (Exception e) { HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} button picture failed: {e.Message}"); }
            return buttonSprite;
        }

        private static TreatFx.Canvas DrawWeb(int n, Color col, float w, bool button) {
            var c = new TreatFx.Canvas(n, n);
            float cx = n * 0.5f, cy = n * 0.5f, r = n * 0.46f;
            var rng = new System.Random(1031);
            if (button) {
                c.Disc(cx, cy, n * 0.49f, new Color(0.10f, 0.06f, 0.14f, 1f));
                c.Ring(cx, cy, n * 0.47f, n * 0.47f, 6f, new Color(1f, 0.46f, 0.09f, 1f));
                r = n * 0.40f;
            }
            const int spokes = 11;
            var ang = new float[spokes];
            var len = new float[spokes];
            for (int i = 0; i < spokes; i++) {
                ang[i] = (i + (float)(rng.NextDouble() - 0.5) * 0.35f) / spokes * Mathf.PI * 2f;
                len[i] = r * (0.86f + (float)rng.NextDouble() * 0.14f);
                c.Line(cx, cy, cx + Mathf.Cos(ang[i]) * len[i], cy + Mathf.Sin(ang[i]) * len[i], w, col);
            }
            // spiral rings: from spoke to spoke, sagging a little towards the middle
            for (int ring = 1; ring <= 6; ring++) {
                float k = ring / 6.6f;
                for (int i = 0; i < spokes; i++) {
                    int j = (i + 1) % spokes;
                    var a = new Vector2(Mathf.Cos(ang[i]), Mathf.Sin(ang[i])) * len[i] * k;
                    var b = new Vector2(Mathf.Cos(ang[j]), Mathf.Sin(ang[j])) * len[j] * k;
                    var mid = (a + b) * 0.5f * 0.93f;
                    c.Line(cx + a.x, cy + a.y, cx + mid.x, cy + mid.y, w * 0.8f, col);
                    c.Line(cx + mid.x, cy + mid.y, cx + b.x, cy + b.y, w * 0.8f, col);
                }
            }
            if (button) {
                // a small spider in the middle
                var body = new Color(0.08f, 0.05f, 0.1f, 1f);
                for (int i = 0; i < 4; i++) {
                    float a0 = 0.5f + i * 0.33f;
                    c.Line(cx, cy, cx + Mathf.Cos(a0) * 34f, cy + Mathf.Sin(a0) * 30f, 5f, body);
                    c.Line(cx, cy, cx - Mathf.Cos(a0) * 34f, cy + Mathf.Sin(a0) * 30f, 5f, body);
                    c.Line(cx, cy, cx + Mathf.Cos(a0) * 30f, cy - Mathf.Sin(a0) * 26f, 5f, body);
                    c.Line(cx, cy, cx - Mathf.Cos(a0) * 30f, cy - Mathf.Sin(a0) * 26f, 5f, body);
                }
                c.Ellipse(cx, cy - 8f, 20f, 24f, body);
                c.Disc(cx, cy + 18f, 13f, body);
                c.Disc(cx - 5f, cy + 21f, 3f, new Color(1f, 0.46f, 0.09f, 1f));
                c.Disc(cx + 5f, cy + 21f, 3f, new Color(1f, 0.46f, 0.09f, 1f));
            }
            return c;
        }

        // ---- place ----
        internal static int MyWebs(byte owner) => webs.Count(w => w.Owner == owner);

        internal static void LocalPlace() {
            var lp = PlayerControl.LocalPlayer;
            if (lp == null || !Enabled() || !IsImpostor(lp)) return;
            byte slot = NextSlot(lp.PlayerId);
            var pos = lp.GetTruePosition();
            ApplyPlace(lp.PlayerId, slot, pos);
            HwMechanics.Send(SubPlace, w => {
                w.Write(lp.PlayerId); w.Write(slot);
                w.Write(pos.x); w.Write(pos.y);   // floats: Hazel has no Write(short), a short went out as a 4-byte int (PD 13.12.)
            });
        }

        private static byte nextSlot;
        private static byte NextSlot(byte owner) { nextSlot = (byte)((nextSlot + 1) % 250); return nextSlot; }

        internal static void ApplyPlace(byte owner, byte slot, Vector2 pos) {
            try {
                // the oldest web of this Impostor goes when the limit is reached
                while (MyWebs(owner) >= MaxWebs()) {
                    var old = webs.First(w => w.Owner == owner);
                    Remove(old);
                }
                var web = new Web { Owner = owner, Slot = slot, Pos = pos, At = Time.time };
                web.Go = new GameObject($"Cobweb_{owner}_{slot}") { layer = 11 };
                // a floor decal: behind everybody who stands on it (z by a foot line a bit above the web)
                web.Go.transform.position = new Vector3(pos.x, pos.y, (pos.y + 0.6f) / 1000f + 0.001f);
                web.Sr = web.Go.AddComponent<SpriteRenderer>();
                web.Sr.sprite = FloorSprite();
                web.Go.transform.localScale = Vector3.one * 0.1f;
                webs.Add(web);
                HalloweenPlugin.Logger?.LogInfo(FormattableString.Invariant($"{LogPrefix} web {owner}/{slot} at {pos.x:F2},{pos.y:F2} ({webs.Count} on the map)"));
            } catch (Exception e) { HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} place failed: {e.Message}"); }
        }

        private static void Remove(Web w) {
            try { if (w.Go != null) UnityEngine.Object.Destroy(w.Go); } catch { }
            webs.Remove(w);
        }

        // ---- catch ----
        internal static void ApplyCaught(byte owner, byte slot, byte victim) {
            var web = webs.FirstOrDefault(w => w.Owner == owner && w.Slot == slot);
            if (web == null) return;                 // somebody else was first
            var pos = web.Pos;
            Remove(web);
            var p = Helpers.playerById(victim);
            var s = new Stuck { Player = victim, Start = Time.time, Until = Time.time + HoldSecs() };
            s.Go = new GameObject("CobwebStuck_" + victim) { layer = 11 };
            s.Sr = s.Go.AddComponent<SpriteRenderer>();
            s.Sr.sprite = FloorSprite();
            stuck.RemoveAll(o => { if (o.Player == victim) { try { UnityEngine.Object.Destroy(o.Go); } catch { } return true; } return false; });
            stuck.Add(s);
            Caught++;
            LastCatch = FormattableString.Invariant($"{(p != null ? p.Data.PlayerName : victim.ToString())} in web {owner}/{slot} at {pos.x:F2},{pos.y:F2} for {HoldSecs():F0} s");
            HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} caught: {LastCatch}");
        }

        private static void CheckLocalCatch() {
            var lp = PlayerControl.LocalPlayer;
            if (!lp.Alive() || !lp.Info().Alive() || lp.Info().IsDead || lp.inVent || IsImpostor(lp) || LocalStuck()) return;
            if (HwMechanics.InMeeting()) return;
            var feet = lp.TruePos();
            foreach (var w in webs) {
                if (Time.time - w.At < 0.6f) continue;          // still being spun
                if ((feet - w.Pos).sqrMagnitude > Radius * Radius) continue;
                byte owner = w.Owner, slot = w.Slot, me = lp.PlayerId;
                ApplyCaught(owner, slot, me);
                HwMechanics.Send(SubCaught, m => { m.Write(owner); m.Write(slot); m.Write(me); });
                return;
            }
        }

        internal static void HandleRpc(byte sub, MessageReader r) {
            if (sub == SubPlace) {
                byte owner = r.ReadByte(), slot = r.ReadByte();
                var pos = new Vector2(r.ReadSingle(), r.ReadSingle());
                if (float.IsNaN(pos.x) || float.IsNaN(pos.y) || float.IsInfinity(pos.x) || float.IsInfinity(pos.y)) return;
                if (!Enabled()) return;
                // only an Impostor's own web, where he stands (D11, 2026-12-26)
                var from = UnknownsCollection.UCRpc.Sender;
                if (from == null || from.PlayerId != owner || !IsImpostor(from) || !KillGate.Near(from, pos, 1f)) {
                    HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} web of {owner} from {from?.Data?.PlayerName ?? "?"} ignored.");
                    return;
                }
                ApplyPlace(owner, slot, pos);
            } else if (sub == SubCaught) {
                byte owner = r.ReadByte(), slot = r.ReadByte(), victim = r.ReadByte();
                if (UnknownsCollection.UCRpc.Sender?.PlayerId != victim) return;      // everybody reports only himself
                ApplyCaught(owner, slot, victim);
            }
        }

        // ---- per frame ----
        internal static void Tick() {
            if (webs.Count == 0 && stuck.Count == 0) return;
            if (HwMechanics.InMeeting()) { Reset(); return; }
            foreach (var w in webs) {
                if (!w.Go.Alive()) continue;
                float k = Mathf.Clamp01((Time.time - w.At) / 0.6f);           // spinning: grows in
                w.Go.SetScale(Vector3.one * Size * Mathf.SmoothStep(0.1f, 1f, k));
                w.Sr.SetTint(new Color(1f, 1f, 1f, 0.75f * k));
            }
            try { CheckLocalCatch(); } catch { }
            for (int i = stuck.Count - 1; i >= 0; i--) {
                var s = stuck[i];
                var p = Helpers.playerById(s.Player);
                if (!p.Alive() || Time.time >= s.Until || !s.Go.Alive()) {
                    try { if (s.Go.Alive()) UnityEngine.Object.Destroy(s.Go); } catch { }
                    stuck.RemoveAt(i);
                    continue;
                }
                // the web clings to the body and frays in the last second
                var at = p.TruePos() + new Vector2(0f, 0.35f);
                s.Go.SetPos(new Vector3(at.x, at.y, p.Pos().z - 0.005f));
                float left = s.Until - Time.time;
                s.Go.SetScale(Vector3.one * 0.85f * (1f + 0.04f * Mathf.Sin(Time.time * 9f)));
                s.Sr.SetTint(new Color(1f, 1f, 1f, 0.85f * Mathf.Clamp01(left / 0.8f)));
                s.Go.SetOn(p.Visible && !p.inVent);
            }
        }

        internal static void Reset() {
            foreach (var w in webs.ToList()) Remove(w);
            foreach (var s in stuck) try { if (s.Go != null) UnityEngine.Object.Destroy(s.Go); } catch { }
            stuck.Clear();
        }

        // ---- hooks ----
        private static bool booted;
        private static void Boot() {
            if (booted) return;
            booted = true;
            CreateOptions();
            UnknownsCollection.UCFx.RegisterTick(() => { try { Tick(); } catch { } try { P5Diag.Tick(); } catch { } });
            HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} registered (options 2172-2175, module 241 subs 8/9).");
        }

        private static TheOtherRoles.Objects.CustomButton webButton;

        [HarmonyPatch(typeof(HudManager), nameof(HudManager.Start))]
        static class HudStartPatch {
            static bool Prepare() { Boot(); return true; }
            [HarmonyPriority(Priority.Low)]
            public static void Postfix(HudManager __instance) {
                try {
                    webButton = new TheOtherRoles.Objects.CustomButton(
                        () => {
                            LocalPlace();
                            webButton.Timer = webButton.MaxTimer;
                        },
                        () => Enabled() && IsImpostor(PlayerControl.LocalPlayer) && PlayerControl.LocalPlayer.Data != null && !PlayerControl.LocalPlayer.Data.IsDead,
                        () => PlayerControl.LocalPlayer.CanMove && !PlayerControl.LocalPlayer.inVent,
                        () => { if (webButton != null) webButton.Timer = webButton.MaxTimer; },
                        ButtonSprite(),
                        TheOtherRoles.Objects.CustomButton.ButtonPositions.lowerRowCenter,
                        __instance, KeyCode.C, false, "WEB");
                    webButton.MaxTimer = CooldownSecs();
                    webButton.Timer = 10f;
                } catch (Exception e) {
                    HalloweenPlugin.Logger?.LogError($"{LogPrefix} button creation failed: {e}");
                }
            }
        }

        internal static TheOtherRoles.Objects.CustomButton Button => webButton;

        // Cooldown follows the option (the host may change it in the lobby), the slot follows the other buttons.
        [HarmonyPatch(typeof(HudManager), nameof(HudManager.Update))]
        static class CooldownPatch {
            public static void Postfix() {
                try {
                    if (webButton == null) return;
                    webButton.MaxTimer = CooldownSecs();
                    HwButtonSlots.Place(webButton);
                } catch { }
            }
        }

        // The caught player crawls: its own client moves it, so its own client slows it.
        [HarmonyPatch(typeof(PlayerPhysics), nameof(PlayerPhysics.FixedUpdate))]
        static class SpeedPatch {
            public static void Postfix(PlayerPhysics __instance) {
                try {
                    if (stuck.Count == 0 && !CobwebDiagWalk.Active) return;                    // the usual case first
                    if (!__instance.Alive() || !__instance.Mine() || !__instance.body.Alive()) return;
                    if (CobwebDiagWalk.Active) __instance.body.velocity = CobwebDiagWalk.Dir * __instance.TrueSpeed;
                    if (stuck.Count == 0 || !LocalStuck()) return;
                    __instance.body.velocity *= SlowFactor;
                } catch { }
            }
        }

        [HarmonyPatch(typeof(RPCProcedure), nameof(RPCProcedure.resetVariables))]
        static class ResetPatch {
            public static void Postfix() { try { Reset(); } catch { } }
        }
    }

    // Self test only: walks the local player in a fixed direction (set by CobwebDiag).
    internal static class CobwebDiagWalk {
        internal static bool Active;
        internal static Vector2 Dir;
    }
}
