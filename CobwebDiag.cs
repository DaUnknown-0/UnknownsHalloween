// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.

// Self test of the Cobweb Trap (HW_P5_DIAG=cobweb), steps for P5Diag.

using System.Linq;
using UnityEngine;

namespace UnknownsHalloween {
    internal static partial class P5Diag {
        private static float FreeRun(Vector2 from, Vector2 dir, float max) {
            float best = max;
            try {
                foreach (var h in Physics2D.CircleCastAll(from, 0.3f, dir, max, Constants.ShipAndObjectsMask))
                    if (h.collider != null && !h.collider.isTrigger && h.distance > 0.01f && h.distance < best) best = h.distance;
            } catch { }
            return best;
        }

        static partial void FeatureSteps(PlayerControl lp, Vector2 home) {
            if (Mode != "cobweb") return;
            PlayerControl dummy = null;
            Vector2 dir = Vector2.right, start = home, webAt = home;
            Vector2 p0 = Vector2.zero; float t0 = 0f, free = 0f;
            int caughtBefore = 0;
            Add(0.2f, () => {
                Cobweb.DiagForce = true;
                dummy = Dummies(lp).FirstOrDefault();
                // the freest direction from the spawn (the Skeld cafeteria has tables)
                var dirs = new[] { Vector2.right, Vector2.left, Vector2.up, Vector2.down, new Vector2(0.71f, 0.71f), new Vector2(-0.71f, 0.71f), new Vector2(0.71f, -0.71f), new Vector2(-0.71f, -0.71f) };
                Vector2 bestStart = home; float bestLen = -1f;
                foreach (var probe in new[] { home, home + new Vector2(0f, -2f), home + new Vector2(0f, 2f), home + new Vector2(2f, 0f), home + new Vector2(-2f, 0f) })
                    foreach (var d in dirs) {
                        float len = FreeRun(probe, d, 5f);
                        if (len > bestLen) { bestLen = len; dir = d; bestStart = probe; }
                    }
                start = bestStart;
                Log(FormattableString(start, dir, bestLen, dummy));
                SnapFeet(lp, start);
                if (dummy != null) SnapFeet(dummy, start + new Vector2(-dir.y, dir.x) * 1.4f);
            });
            // 1) as a crewmate: no button
            Add(0.6f, () => Check(Cobweb.Button != null && !Cobweb.Button.HasButton(), "crewmate has no WEB button"));
            // 2) as an Impostor: the button, a click spins a web at the feet
            Add(0.2f, () => { Cobweb.DiagImpostor = true; });
            Add(0.6f, () => {
                Check(Cobweb.Button.HasButton() && Cobweb.Button.actionButton != null && Cobweb.Button.actionButton.gameObject.activeSelf, "impostor sees the WEB button");
                Cobweb.Button.Timer = -1f;
                Cobweb.Button.onClickEvent();
                Check(Cobweb.webs.Count == 1 && Cobweb.Button.Timer > 1f, $"click spins a web ({Cobweb.webs.Count} webs, cooldown {Cobweb.Button.Timer:F0} s)");
            });
            Add(1.0f, () => { Shot("cobweb_1_button_and_web"); Check(Cobweb.Caught == 0, "the Impostor on its own web is not caught"); });
            // 3) limit: three clicks with "2 per Impostor" keep two webs
            Add(0.3f, () => {
                for (int i = 0; i < 2; i++) { SnapFeet(lp, start + new Vector2(-dir.y, dir.x) * (-1f - i)); Cobweb.LocalPlace(); }
                Check(Cobweb.webs.Count == 2, $"limit 2 per Impostor ({Cobweb.webs.Count} webs)");
                Cobweb.Reset();
                Cobweb.DiagImpostor = false;
            });
            // 4) a web of the dummy (the remote path) in the way of the walking crewmate
            Add(0.3f, () => {
                SnapFeet(lp, start);
                webAt = start + dir * 2.2f;
                Cobweb.ApplyPlace(dummy != null ? dummy.PlayerId : (byte)9, 7, webAt);
                caughtBefore = Cobweb.Caught;
            });
            Add(1.0f, () => {
                CobwebDiagWalk.Dir = dir; CobwebDiagWalk.Active = true;
                p0 = lp.GetTruePosition(); t0 = Time.time;
            });
            Add(0.35f, () => { free = (lp.GetTruePosition() - p0).magnitude / (Time.time - t0); Log($"free speed {free:F2} u/s"); });
            Add(0.5f, () => {
                Check(Cobweb.Caught == caughtBefore + 1 && Cobweb.webs.Count == 0 && Cobweb.LocalStuck(), $"walking into the web catches ({Cobweb.LastCatch})");
                p0 = lp.GetTruePosition(); t0 = Time.time;
            });
            Add(0.5f, () => Shot("cobweb_2_stuck"));
            Add(0.5f, () => {
                float slow = (lp.GetTruePosition() - p0).magnitude / (Time.time - t0);
                Check(free > 1f && slow < free * 0.35f, $"stuck speed {slow:F2} u/s vs free {free:F2} u/s");
                CobwebDiagWalk.Active = false;
            });
            Add(Cobweb.HoldSecs() + 0.3f, () => {
                Check(!Cobweb.LocalStuck(), "free again after the hold time");
                CobwebDiagWalk.Dir = -dir; CobwebDiagWalk.Active = true;
                p0 = lp.GetTruePosition(); t0 = Time.time;
            });
            Add(0.4f, () => {
                float sp = (lp.GetTruePosition() - p0).magnitude / (Time.time - t0);
                CobwebDiagWalk.Active = false;
                Check(sp > free * 0.7f, $"full speed again ({sp:F2} u/s)");
            });
            // 5) option off: nothing to catch, no button
            Add(0.3f, () => {
                Cobweb.DiagForce = false;
                Cobweb.DiagImpostor = true;
                Cobweb.ApplyPlace(9, 8, lp.GetTruePosition() + dir * 0.1f);
            });
            Add(0.5f, () => {
                Check(!Cobweb.Button.HasButton(), "option off: no button");
                Cobweb.Reset();
                Cobweb.DiagImpostor = false;
            });
            // 6) the slot: a real Impostor (vanilla kill, sabotage, vent) with roles that have buttons of their own
            Add(0.3f, () => {
                Cobweb.DiagForce = true;
                RoleManager.Instance.SetRole(lp, AmongUs.GameOptions.RoleTypes.Impostor);
            });
            Add(1.5f, () => CheckSlot(Cobweb.Button, "a plain Impostor"));
            Add(0.2f, () => Shot("cobweb_3_slot_plain"));
            Add(0.3f, () => TheOtherRoles.Morphling.morphling = lp);                 // upperRowLeft
            Add(1.0f, () => CheckSlot(Cobweb.Button, "Morphling"));
            Add(0.2f, () => Shot("cobweb_4_slot_morphling"));
            Add(0.3f, () => {
                TheOtherRoles.Morphling.morphling = null;
                UnknownsCollection.Silencer.silencer = lp;                                          // lowerRowCenter
                UnknownsCollection.Silencer.active = true;
                UnknownsCollection.Silencer.marksLeftThisRound = 1;
            });
            Add(1.0f, () => CheckSlot(Cobweb.Button, "Silencer"));
            Add(0.2f, () => Shot("cobweb_5_slot_silencer"));
            Add(0.3f, () => {
                UnknownsCollection.Silencer.silencer = null;
                UnknownsCollection.Silencer.active = false;
                UnknownsCollection.Illusionist.illusionist = lp;                                    // lowerRowLeft + Center
                UnknownsCollection.Illusionist.active = true;
                var path = HarmonyLib.AccessTools.Field(typeof(UnknownsCollection.Illusionist), "recordBuffer")?.GetValue(null) as System.Collections.Generic.List<Vector2>;
                path?.Add(lp.GetTruePosition());
            });
            Add(1.0f, () => CheckSlot(Cobweb.Button, "Illusionist with a recording"));
            Add(0.2f, () => Shot("cobweb_6_slot_illusionist"));
            Add(0.3f, () => {
                UnknownsCollection.Illusionist.illusionist = null;
                UnknownsCollection.Illusionist.active = false;
            });
            Add(1.0f, () => {
                CheckSlot(Cobweb.Button, "a plain Impostor again");
                Check(Cobweb.Button.PositionOffset == TheOtherRoles.Objects.CustomButton.ButtonPositions.lowerRowCenter, "back on its usual slot");
                RoleManager.Instance.SetRole(lp, AmongUs.GameOptions.RoleTypes.Crewmate);
                Cobweb.DiagForce = false;
            });
        }

        private static string FormattableString(Vector2 start, Vector2 dir, float len, PlayerControl dummy) =>
            System.FormattableString.Invariant($"cobweb: start {start.x:F2},{start.y:F2}, dir {dir.x:F2},{dir.y:F2}, free {len:F1} u, dummy {(dummy != null ? dummy.Data.PlayerName : "none")}, hold {Cobweb.HoldSecs()} s");
    }
}
